"""Static Python review signals. No imports or execution of inspected code."""

import ast
from hashlib import sha256
from itertools import pairwise


_CONSUMERS = {"all", "any", "dict", "frozenset", "list", "max", "min", "next",
              "set", "sorted", "sum", "tuple"}
_SKIPS = {"skip", "skipIf", "skipUnless", "skipif", "skipTest", "xfail", "SkipTest"}
_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
_COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _name(node):
    return getattr(node, "id", getattr(node, "attr", ""))


def _always_true(node):
    if isinstance(node, ast.BoolOp):
        return (any if isinstance(node.op, ast.Or) else all)(map(_always_true, node.values))
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        left, right = node.left, node.comparators[0]
        if isinstance(left, ast.Constant) and isinstance(right, ast.Constant):
            if isinstance(node.ops[0], ast.Eq):
                return left.value == right.value
            if isinstance(node.ops[0], ast.NotEq):
                return left.value != right.value
    try:
        return bool(ast.literal_eval(node))
    except (ValueError, TypeError):
        return False


def _assertion(call):
    name = _name(call.func)
    if name in {"raises", "warns", "fail"}:
        return isinstance(call.func, ast.Attribute) and _name(call.func.value) in {"pytest", "self"}
    if not name.startswith("assert") or len(name) <= 6:
        return False
    if name == "assertTrue" and call.args:
        return not _always_true(call.args[0])
    if name in {"assertEqual", "assertIs"} and len(call.args) >= 2:
        left, right = call.args[:2]
        if isinstance(left, ast.Constant) and isinstance(right, ast.Constant):
            return left.value != right.value
    return name[6].isupper() or name[6] == "_"


def _bound_names(target):
    return {n.id for n in ast.walk(target) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}


def _reusable(annotation):
    # Only concrete built-in containers in the original contract rule out one-shot iterators.
    if isinstance(annotation, ast.Subscript):
        annotation = annotation.value
    return isinstance(annotation, ast.Name) and annotation.id in {
        "list", "tuple", "dict", "set", "frozenset", "str", "bytes", "range",
    }


def _iterations(node, reads, scope="", params=frozenset(), repeated=False):
    if isinstance(node, _SCOPES):
        scope = f"{scope}.{node.name}" if scope else node.name
        params = set()
        if not isinstance(node, ast.ClassDef):
            args = node.args
            params.update(a.arg for a in args.posonlyargs + args.args + args.kwonlyargs
                          if not _reusable(a.annotation))
        for stmt in node.body:
            _iterations(stmt, reads, scope, params)
        return
    if isinstance(node, ast.Lambda):
        return
    if isinstance(node, (ast.For, ast.AsyncFor, ast.While, *_COMPS)):
        # The outer iterable is evaluated once. Inner iterables and filters repeat.
        if isinstance(node, _COMPS):
            for gen in node.generators:
                _iterations(gen.iter, reads, scope, params, repeated)
                repeated = True
                params = params - _bound_names(gen.target)
                for condition in gen.ifs:
                    _iterations(condition, reads, scope, params, True)
            body = [node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt]
        else:
            for stmt in node.orelse:
                _iterations(stmt, reads, scope, params, repeated)
            if isinstance(node, ast.While):
                _iterations(node.test, reads, scope, params, True)
            else:
                _iterations(node.iter, reads, scope, params, repeated)
                params = params - _bound_names(node.target)
            body = node.body
        for stmt in body:
            _iterations(stmt, reads, scope, params, True)
        return
    if (repeated and isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id in _CONSUMERS and node.args and isinstance(node.args[0], ast.Name)
            and node.args[0].id in params
            and not (node.func.id in {"min", "max"} and len(node.args) > 1)):
        reads.setdefault(f"{scope}({node.args[0].id})", []).append(node.lineno)
    for child in ast.iter_child_nodes(node):
        _iterations(child, reads, scope, params, repeated)


def _strict_metrics(node, result):
    for field in ("body", "orelse", "finalbody"):
        body = getattr(node, field, None)
        if isinstance(body, list):
            for first, second in pairwise(body):
                if isinstance(first, (ast.Return, ast.Raise, ast.Break, ast.Continue)):
                    digest = sha256(ast.dump(second).encode()).hexdigest()
                    result.setdefault("unreachable", []).append([second.lineno, digest])
                    break
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        receiver = node.func.value
        if isinstance(receiver, ast.Name) and (receiver.id, node.func.attr) in {
            ("pytest", "skip"), ("pytest", "xfail"), ("self", "skipTest"),
        }:
            result["explicit_skips"] = result.get("explicit_skips", 0) + 1
    if isinstance(node, _SCOPES):
        for decorator in node.decorator_list:
            target = decorator.func if isinstance(decorator, ast.Call) else decorator
            if isinstance(target, ast.Attribute) and ast.unparse(target) in {"pytest.mark.skip", "unittest.skip"}:
                result["explicit_skips"] = result.get("explicit_skips", 0) + 1


def _direct_statements(body):
    for stmt in body:
        if isinstance(stmt, (ast.Return, ast.Raise)):
            break
        yield stmt.value if isinstance(stmt, ast.Expr) else stmt


def _helper_metrics(tree, result):
    # Only direct calls from a test or module body can explain a moved assertion.
    imports, helpers, calls = {}, [], []
    bodies = [tree.body]
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                imports[alias.asname or alias.name] = [node.level, node.module, alias.name]
        elif isinstance(node, ast.ClassDef):
            bodies.extend(fn.body for fn in node.body if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
                          and fn.name.startswith("test"))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("test"):
                bodies.append(node.body)
            elif isinstance(node, ast.FunctionDef):
                if any((isinstance(stmt, ast.Assert) and not _always_true(stmt.test))
                       or (isinstance(stmt, ast.Call) and _assertion(stmt))
                       for stmt in _direct_statements(node.body)):
                    helpers.append(node.name)
    for body in bodies:
        for stmt in _direct_statements(body):
            if isinstance(stmt, ast.Call) and isinstance(stmt.func, ast.Name):
                name = stmt.func.id
                if name in helpers or name in imports:
                    calls.append(imports.get(name, [0, "", name]))
    if helpers:
        result["helpers"] = helpers
    if calls:
        result["helper_calls"] = calls


def analyze(content: str, *, strict=False) -> dict:
    result = {"assertions": 0, "skips": 0, "iterations": {}}
    try:
        tree = ast.parse(content)
        if strict:
            _helper_metrics(tree, result)
        _iterations(tree, result["iterations"])
        for node in ast.walk(tree):
            if strict:
                _strict_metrics(node, result)
            if isinstance(node, ast.Assert):
                result["assertions"] += not _always_true(node.test)
            elif isinstance(node, ast.Call):
                result["assertions"] += _assertion(node)
                result["skips"] += _name(node.func) in _SKIPS
            elif isinstance(node, _SCOPES):
                result["skips"] += sum(_name(d) in _SKIPS for d in node.decorator_list)
    except (SyntaxError, ValueError, RecursionError):
        return {"assertions": 0, "skips": 0, "iterations": {}, "syntax_error": True}
    return result


def compare(before: dict, after: dict) -> list[str]:
    if before.get("syntax_error") or after.get("syntax_error"):
        return []
    risks = []
    for label, lines in before.get("iterations", {}).items():
        count = len(after.get("iterations", {}).get(label, []))
        if count < len(lines):
            positions = "、".join(map(str, sorted(lines)))
            risks.append(f"原第 {positions} 行 {label} 循环内消费点从 {len(lines)} 减至 {count}，"
                         "核查一次性迭代器的状态变化和异常时机")
    return risks
