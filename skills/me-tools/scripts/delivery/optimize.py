"""Measure a supplied worktree scope. Similarity is evidence for review, never permission to delete."""

from collections import Counter
import hashlib
from pathlib import Path
import re

from . import documents, python_metrics


DOC = {".md", ".mdx", ".markdown", ".txt", ".rst", ".adoc"}
TEST = re.compile(r"(?:^|[/_.-])(?:__tests__|tests?|specs?)(?:$|[/_.-])|Tests?\.")
ASSERT = re.compile(r"\b(?:assert\w*|expect|require|Fatalf?|Errorf?)\b")
SKIP = re.compile(r"\b(?:skip\w*|xfail|ignore|disabled)\b", re.I)
BRANCH = re.compile(r"\b(?:if|elif|for|while|case|catch|except|match)\b|&&|\|\|")


def _read(root, name):
    relative = Path(name)
    if relative.anchor or ".." in relative.parts:
        raise ValueError("outside scope")
    path = root
    for part in relative.parts:
        path /= part
        if path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction()):
            raise ValueError("linked path")
    if not path.is_file():
        raise ValueError("not a regular file")
    return path.read_bytes()


class Finding(str):
    """Keep the paths relevant to each reported finding."""
    def __new__(cls, message, *paths):
        item = super().__new__(cls, message)
        item.paths = paths
        return item


def _duplicates(lines, name, seen, result):
    size = 3
    previous = None
    for index, (number, _) in enumerate(lines):
        if index + size > len(lines):
            continue
        block = "\n".join(value for _, value in lines[index:index + size]).encode()
        if len(block) < 60:
            continue
        key = hashlib.sha256(block).digest()
        first = seen.setdefault(key, (name, index, number))
        other, start, location = first
        if other == name and index - start < size:
            continue
        if previous != (other, start - 1, index - 1):
            result["signatures"]["source"].append(key.hex())
            result["duplicates"]["source"].append([f"{other}:{location}", f"{name}:{number}"])
        previous = (other, start, index)


def is_document(path):
    return path.suffix.lower() in DOC or path.name.lower() == "readme"


def scan(root: Path, files: list[str], *, docs_only=False, strict=False, read=None) -> dict:
    counts = {kind: {"files": 0, "lines": 0} for kind in ("source", "doc", "test")}
    seen = {}
    docs = documents.Scanner()
    result = {"counts": counts, "duplicates": {"source": [], "doc": docs.pairs},
              "signatures": {"source": [], "doc": docs.signatures}, "documents": [], "python": {},
              "unreadable": [], "binary": [], "branches": {}, "assertions": {}, "skips": {}}
    if strict:
        result["strict"] = True
    for name in sorted(set(files)):
        path = Path(name)
        doc = is_document(path)
        if docs_only and not doc:
            continue
        try:
            data = read(name) if read else _read(root, name)
            if b"\0" in data:
                # A NUL byte in a source file should not silently exempt it.
                if doc or path.suffix.lower() in {".py", ".js", ".ts", ".tsx", ".go", ".rs", ".java"}:
                    result["unreadable"].append(name)
                else:
                    result["binary"].append(name)
                continue
            content = data.decode("utf-8-sig")
        except (OSError, ValueError):
            result["unreadable"].append(name)
            continue
        kind = "doc" if doc else "test" if TEST.search(name) else "source"
        lines = [(i, line.strip()) for i, line in enumerate(content.splitlines(), 1) if line.strip()]
        counts[kind]["files"] += 1
        counts[kind]["lines"] += len(lines)
        if doc:
            if lines:
                result["documents"].append(name)
            docs.add(name, content)
            continue
        parsed = {}
        if path.suffix.lower() == ".py":
            parsed = result["python"][name] = python_metrics.analyze(content, strict=strict)
        if kind == "test" or (path.suffix == ".rs" and "#[test]" in content):
            if parsed and not parsed.get("syntax_error"):
                result["assertions"][name] = parsed["assertions"]
                result["skips"][name] = parsed["skips"]
            else:
                result["assertions"][name] = len(ASSERT.findall(content))
                result["skips"][name] = len(SKIP.findall(content))
        else:
            result["branches"][name] = len(BRANCH.findall(content))
            _duplicates(lines, name, seen, result)
    return result


def _pairs(report, kind):
    for pair, digest in zip(report["duplicates"][kind], report["signatures"][kind], strict=True):
        paths = tuple(loc.rpartition(":")[0] for loc in pair)
        yield (paths, digest), " ↔ ".join(pair)


def _new_helpers(name, before, after):
    old = Counter(map(tuple, before.get(name, {}).get("helper_calls", [])))
    for level, module, fn in after.get(name, {}).get("helper_calls", []):
        key = level, module, fn
        old[key] -= 1
        if old[key] >= 0:
            continue
        paths = [name]
        if module:
            path = Path(module.replace(".", "/"))
            if level:
                if level > len(Path(name).parents):
                    continue
                path = Path(name).parents[level - 1] / path
            paths = [path.with_suffix(".py").as_posix(), (path / "__init__.py").as_posix()]
        for path in paths:
            helper = after.get(path, {})
            if fn in helper.get("helpers", []) and not helper.get("explicit_skips"):
                yield path


def compare(before: dict, after: dict, *, docs_only=False, strict=False, notices=None) -> tuple[list[str], list[str]]:
    failures, review = [], []
    for stage, report in (("基线", before), ("交付", after)):
        if not report or (not docs_only and not any(v["lines"] for v in report["counts"].values())):
            failures.append(f"{stage}缺少有效文本扫描结果")
        if strict and not (report and report.get("strict")):
            failures.append(f"{stage}缺少完整优化扫描结果")
        if report and report["unreadable"]:
            failures.append(f"{stage}未能扫描：{'、'.join(report['unreadable'])}")
    if failures:
        return failures, review
    existing_docs = 0
    examples = []
    for kind, label in (("source", "源码"), ("doc", "文档")):
        old = Counter(key for key, _ in _pairs(before, kind))
        for key, location in _pairs(after, kind):
            existing = old[key] > 0
            old[key] -= 1
            if existing and kind == "doc" and docs_only:
                existing_docs += 1
                if len(examples) < 3:
                    examples.append(location)
                continue
            review.append(Finding(f"{'原有' if existing else '新增'}{label}疑似重复 {location}", *key[0]))
    if existing_docs and notices is not None:
        notices.append(f"原有文档疑似重复 {existing_docs} 处，定位示例 {'、'.join(examples)}")
    for name in sorted(set(before["documents"]) - set(after["documents"])):
        review.append(Finding(f"{name} 文档删除或清空，核对独有内容去向", name))
    if before["counts"]["source"]["lines"] and not after["counts"]["source"]["lines"]:
        (failures if strict else review).append("源码内容全部消失")
    for name in sorted(before["python"].keys() | after["python"].keys()):
        left, right = before["python"].get(name, {}), after["python"].get(name, {})
        if left.get("syntax_error") or right.get("syntax_error"):
            regression = (strict and name in after["assertions"] and right.get("syntax_error")
                          and not left.get("syntax_error"))
            (failures if regression else review).append(Finding(f"{name} Python 语法树解析失败，需核对覆盖", name))
        if strict:
            old = Counter(digest for _, digest in left.get("unreachable", []))
            for number, digest in right.get("unreachable", []):
                existing = old[digest] > 0
                old[digest] -= 1
                target = review if existing or left.get("syntax_error") else failures
                target.append(Finding(f"{'原有' if existing else '新增'}不可达语句 {name}:{number}", name))
        for message in python_metrics.compare(left, right):
            review.append(Finding(f"{name} {message}", name))
    for name, count in before["assertions"].items():
        helpers = []
        if strict and count and after["assertions"].get(name, -1) <= count:
            helpers = sorted(set(_new_helpers(name, before["python"], after["python"])))
        if helpers:
            review.append(Finding(f"{name} 新增辅助函数调用，核对断言是否等效（{'、'.join(helpers)}）",
                                  name, *(path for path in helpers if path != name)))
            continue
        if after["assertions"].get(name, -1) < count:
            parsed = after["python"].get(name)
            cleared = (count and parsed and not parsed.get("syntax_error") and not parsed["assertions"]
                       and not before["python"][name].get("syntax_error"))
            target = failures if strict and (not after["assertions"] or cleared) else review
            target.append(Finding(f"{name} 测试文件消失或断言减少", name))
    for name, count in after["skips"].items():
        left, right = before["python"].get(name, {}), after["python"].get(name, {})
        explicit = right.get("explicit_skips", 0) > left.get("explicit_skips", 0)
        if explicit or count > before["skips"].get(name, 0):
            target = failures if strict and explicit and not left.get("syntax_error") else review
            target.append(Finding(f"{name} 测试跳过标记增加", name))
    for name, count in after["branches"].items():
        old = before["branches"].get(name, 0)
        if count >= 10 and count > old:
            review.append(Finding(f"{name} 分支标记增加 {old} → {count}", name))
    return failures, review
