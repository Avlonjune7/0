"""Extract a compact, zero-dependency Repo Map (signatures, imports, related tests) for 0-build.

Replaces multi-turn exploratory reads with a single deterministic skeleton view under a line budget.
"""
import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

IGNORE_DIRS = frozenset({
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "__pycache__",
    "dist", "build", ".next", ".nuxt", "target", "vendor", ".handoff",
    ".idea", ".vscode", ".pytest_cache", ".mypy_cache", "coverage",
})
CODE_EXTS = frozenset({
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".go", ".rs",
})
TEST_HINTS = ("test_", "_test.", ".test.", ".spec.")

RE_TS_JS = re.compile(
    r"^\s*(?:export\s+(?:default\s+)?)?(?:declare\s+)?(?:async\s+)?"
    r"(?:function\s+\w+\s*(?:<[^>]*>)?\s*\([^)]*\)(?:\s*:\s*[^={;]+)?|"
    r"(?:abstract\s+)?class\s+\w+(?:\s+extends\s+[\w.]+)?|"
    r"(?:interface|type|enum)\s+\w+(?:\s*<[^>]*>)?|"
    r"(?:const|let)\s+\w+\s*(?::\s*[^=]+)?=\s*(?:async\s*)?\([^)]*\)\s*=>)"
)
RE_GO = re.compile(
    r"^(?:func\s+(?:\([^)]+\)\s*)?\w+\s*(?:\[[^\]]+\])?\([^)]*\)(?:\s*[^{]+)?|"
    r"type\s+\w+\s+(?:struct|interface)\b)"
)
RE_RS = re.compile(
    r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:unsafe\s+)?"
    r"(?:fn\s+\w+(?:<[^>]*>)?\s*\([^)]*\)(?:\s*->\s*[^{;]+)?|"
    r"(?:struct|enum|trait)\s+\w+(?:<[^>]*>)?|"
    r"impl(?:<[^>]*>)?\s+[^{]+)"
)
RE_PY_FALLBACK = re.compile(r"^\s*(?:async\s+def|def|class)\s+\w+[^:]*:")
RE_JS_IMPORT = re.compile(r"""^\s*import\s+.*?\s+from\s+['"]([^'"]+)['"]""")
RE_GO_IMPORT = re.compile(r'^\s*"([^"]+)"')


def is_test_file(path: Path) -> bool:
    name = path.name.lower()
    parts = {p.lower() for p in path.parts}
    return any(h in name for h in TEST_HINTS) or "tests" in parts or "__tests__" in parts


def _fmt_py_func(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    prefix = "async def " if isinstance(node, ast.AsyncFunctionDef) else "def "
    args = ast.unparse(node.args) if hasattr(ast, "unparse") else "..."
    ret = f" -> {ast.unparse(node.returns)}" if node.returns is not None and hasattr(ast, "unparse") else ""
    sig = f"{prefix}{node.name}({args}){ret}"
    return sig if len(sig) <= 110 else f"{sig[:107]}..."


def extract_python(text: str) -> tuple[list[str], list[tuple[int, str]]]:
    imports: list[str] = []
    symbols: list[tuple[int, str]] = []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        for i, line in enumerate(text.splitlines(), 1):
            if RE_PY_FALLBACK.match(line):
                symbols.append((i, line.rstrip().rstrip(":")))
        return imports, symbols

    for node in tree.body:
        if isinstance(node, ast.Import):
            imports.extend(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            mod = ("." * node.level) + (node.module or "")
            if mod:
                imports.append(mod)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            symbols.append((node.lineno, _fmt_py_func(node)))
        elif isinstance(node, ast.ClassDef):
            bases = ", ".join(ast.unparse(b) for b in node.bases) if node.bases and hasattr(ast, "unparse") else ""
            header = f"class {node.name}({bases})" if bases else f"class {node.name}"
            symbols.append((node.lineno, header))
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    symbols.append((item.lineno, f"  {_fmt_py_func(item)}"))
    return sorted(dict.fromkeys(imports)), symbols


def extract_regex(text: str, ext: str) -> tuple[list[str], list[tuple[int, str]]]:
    imports: list[str] = []
    symbols: list[tuple[int, str]] = []
    pattern = RE_GO if ext == ".go" else RE_RS if ext == ".rs" else RE_TS_JS
    for i, line in enumerate(text.splitlines(), 1):
        if ext in (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue"):
            m_imp = RE_JS_IMPORT.match(line)
            if m_imp:
                imports.append(m_imp.group(1))
        elif ext == ".go":
            m_imp = RE_GO_IMPORT.match(line)
            if m_imp:
                imports.append(m_imp.group(1))
        m = pattern.match(line)
        if m:
            sig = re.sub(r"\s+", " ", m.group(0).strip()).rstrip("{;").strip()
            if len(sig) > 110:
                sig = f"{sig[:107]}..."
            symbols.append((i, sig))
    return sorted(dict.fromkeys(imports)), symbols


def walk_code_files(root: Path, targets: list[str], max_files: int) -> tuple[list[Path], list[Path]]:
    all_tests: list[Path] = []
    selected: list[Path] = []
    seen: set[Path] = set()

    def scan_dir(base: Path, collect_non_test: bool) -> None:
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS and not d.startswith("."))
            for fname in sorted(filenames):
                p = Path(dirpath) / fname
                if p.suffix.lower() not in CODE_EXTS:
                    continue
                if is_test_file(p.relative_to(root)):
                    all_tests.append(p)
                elif collect_non_test and p not in seen and len(selected) < max_files:
                    seen.add(p)
                    selected.append(p)

    if targets:
        for raw in targets:
            p = (root / raw).resolve() if not Path(raw).is_absolute() else Path(raw).resolve()
            if p.is_file() and p.suffix.lower() in CODE_EXTS and p not in seen:
                seen.add(p)
                selected.append(p)
            elif p.is_dir():
                scan_dir(p, collect_non_test=True)
        # Lightweight pass to locate related tests across root
        scan_dir(root, collect_non_test=False)
    else:
        scan_dir(root, collect_non_test=True)

    return selected, sorted(dict.fromkeys(all_tests))


def match_related_tests(selected: list[Path], all_tests: list[Path], root: Path) -> list[str]:
    stems = {p.stem.lower() for p in selected if len(p.stem) >= 2}
    if not stems:
        return []
    matched: list[str] = []
    for t in all_tests:
        name = t.stem.lower()
        if any(s in name for s in stems):
            matched.append(t.relative_to(root).as_posix())
    return matched


def build_map(root: Path, targets: list[str], max_files: int) -> dict:
    selected, all_tests = walk_code_files(root, targets, max_files)
    entries = []
    for p in selected:
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        ext = p.suffix.lower()
        imports, symbols = extract_python(text) if ext == ".py" else extract_regex(text, ext)
        entries.append({
            "path": p.relative_to(root).as_posix(),
            "lines": len(text.splitlines()),
            "imports": imports[:8],
            "symbols": symbols,
        })
    return {
        "root": root.name,
        "file_count": len(entries),
        "files": entries,
        "related_tests": match_related_tests(selected, all_tests, root)[:12],
    }


def format_text(data: dict, max_lines: int) -> str:
    out = [f"[Context Map] root={data['root']} files={data['file_count']} (budget {max_lines} lines)"]
    truncated = 0
    for entry in data["files"]:
        if len(out) >= max_lines - 2:
            truncated += 1
            continue
        imp = f" | imports: {', '.join(entry['imports'])}" if entry["imports"] else ""
        out.append(f"{entry['path']} ({entry['lines']}L){imp}")
        for lineno, sig in entry["symbols"]:
            if len(out) >= max_lines - 2:
                truncated += 1
                break
            out.append(f"  L{lineno}: {sig}")
    if truncated:
        out.append(f"... ({truncated} more entries omitted; pass narrower paths or larger --max-lines)")
    if data["related_tests"] and len(out) < max_lines:
        out.append("[Related Tests]")
        for t in data["related_tests"]:
            if len(out) >= max_lines:
                break
            out.append(f"  {t}")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="*", help="optional target files or directories relative to --root")
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="project root directory")
    ap.add_argument("--max-lines", type=int, default=120, help="maximum output lines (default: 120)")
    ap.add_argument("--max-files", type=int, default=40, help="maximum source files to inspect (default: 40)")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of compact text")
    args = ap.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        print(f"Error: root not found: {root}", file=sys.stderr)
        return 1
    data = build_map(root, args.paths, max(1, args.max_files))
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(format_text(data, max(10, args.max_lines)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
