"""Measure a supplied worktree scope. Similarity is evidence for review, never permission to delete."""

import hashlib
from pathlib import Path
import re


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


def _paragraphs(lines):
    # Compare maintaining the same instructions, not sharing a schema or table header.
    block = []
    for number, line in lines:
        heading = line.startswith("#")
        if block and (heading or number > block[-1][0] + 1):
            yield block[0][0], " ".join(value for _, value in block)
            block = []
        if not heading:
            block.append((number, line))
    if block:
        yield block[0][0], " ".join(value for _, value in block)


def _duplicates(lines, name, kind, seen, pairs):
    size = 1 if kind == "doc" else 3
    if kind == "doc":
        lines = list(_paragraphs(lines))
    previous = None
    for index, (number, _) in enumerate(lines):
        if index + size > len(lines):
            continue
        block = "\n".join(value for _, value in lines[index:index + size]).encode()
        if len(block) < (36 if kind == "doc" else 60):
            continue
        key = hashlib.sha256(block).digest()
        first = seen.setdefault(key, (name, index, number))
        other, start, location = first
        if other == name and index - start < size:
            continue
        if previous != (other, start - 1, index - 1):
            pairs.append([f"{other}:{location}", f"{name}:{number}"])
        previous = (other, start, index)


def scan(root: Path, files: list[str]) -> dict:
    counts = {kind: {"files": 0, "lines": 0} for kind in ("source", "doc", "test")}
    seen = {"source": {}, "doc": {}}
    result = {"counts": counts, "duplicates": {kind: [] for kind in seen},
              "unreadable": [], "binary": [], "branches": {}, "assertions": {}, "skips": {}}
    for name in sorted(set(files)):
        path = Path(name)
        doc = path.suffix.lower() in DOC or path.name.lower() == "readme"
        try:
            data = _read(root, name)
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
        if kind == "test" or (path.suffix == ".rs" and "#[test]" in content):
            result["assertions"][name] = len(ASSERT.findall(content))
            result["skips"][name] = len(SKIP.findall(content))
        if kind != "test":
            if kind == "source":
                result["branches"][name] = len(BRANCH.findall(content))
            _duplicates(lines, name, kind, seen[kind], result["duplicates"][kind])
    return result


def compare(before: dict, after: dict) -> tuple[list[str], list[str]]:
    failures, review = [], []
    for stage, report in (("基线", before), ("交付", after)):
        if not report or not any(v["lines"] for v in report["counts"].values()):
            failures.append(f"{stage}缺少有效文本扫描结果")
        if report and report["unreadable"]:
            failures.append(f"{stage}未能扫描：{'、'.join(report['unreadable'])}")
    if failures:
        return failures, review
    for kind, label in (("source", "源码"), ("doc", "文档")):
        pairs = after["duplicates"][kind]
        if pairs:
            review.append(f"{label}疑似重复 {len(pairs)} 处，示例 {' ↔ '.join(pairs[0])}")
        if before["counts"][kind]["lines"] and not after["counts"][kind]["lines"]:
            review.append(f"{label}内容全部消失")
    for name, count in before["assertions"].items():
        if after["assertions"].get(name, -1) < count:
            review.append(f"{name} 测试文件消失或断言减少")
    for name, count in after["skips"].items():
        if count > before["skips"].get(name, 0):
            review.append(f"{name} 测试跳过标记增加")
    for name, count in after["branches"].items():
        old = before["branches"].get(name, 0)
        if count >= 10 and count > old:
            review.append(f"{name} 分支标记增加 {old} → {count}")
    return failures, review
