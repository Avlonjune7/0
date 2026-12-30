"""Skill-specific checks. Only inspect supplied files, never extract a package."""

from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import stat
import subprocess
import zipfile
import zlib

from . import optimize, snapshot
from .privacy import private_path

SKILLS = Path(__file__).resolve().parents[3]
RULE = SKILLS / "me-ui/assets/business-controls.yaml"
OPTION = re.compile(rb"(?<![-\w])--[a-zA-Z][a-zA-Z0-9_-]*")


def cli_options(files, read):
    """Index public-looking option spellings without persisting source lines."""
    found = set()
    for name in files:
        if Path(name).suffix.lower() not in {
            ".py", ".go", ".rs", ".js", ".ts", ".sh", ".ps1", ".c", ".cpp", ".java",
        } or re.search(r"(^|[./_-])(tests?|specs?)([./_-]|$)", name.lower()):
            continue
        found.update(flag.decode() for flag in OPTION.findall(read(name)))
    return found


def stale_options(root, files, before):
    removed = before - cli_options(files, lambda name: (root / name).read_bytes())
    if not removed:
        return []
    return [f"{name} 仍引用源码中已消失的 {flag}"
            for name in files if name.lower().endswith((".md", ".markdown"))
            for flag in sorted({s.decode() for s in OPTION.findall((root / name).read_bytes())} & removed)]


def design(root, files, failures, reviews):
    names = [name for name in files if Path(name).name == "DESIGN.md"]
    if not names:
        return
    # A Windows npm shim also looks up node. Keep project directories off both search paths.
    search = os.pathsep.join(p for p in os.get_exec_path() if Path(p).is_absolute()
                             and not Path(p).resolve().is_relative_to(root))
    tool = shutil.which("designmd", path=search)
    if not tool or not Path(tool).is_absolute() or Path(tool).resolve().is_relative_to(root):
        failures.extend(f"{name} 缺少项目外的 designmd" for name in names)
        return
    for name in names:
        try:
            # No project path in cmd.exe arguments. The option terminator makes "-" a positional stdin input.
            data = snapshot.checked_input(root, Path(name)).read_bytes()
            result = subprocess.run([tool, "lint", "--", "-"], cwd=Path(tool).parent,
                                    env={**os.environ, "PATH": search}, input=data, capture_output=True, timeout=60)
            report = json.loads(result.stdout)
            if result.returncode or report["summary"]["errors"]:
                failures.append(f"{name} lint 失败")
            if report["summary"]["warnings"]:
                reviews.append(f"{name} lint 有警告")
            if not any(f.get("rule") == "token-summary" and re.search(r"\b[1-9]\d* ", f["message"])
                       for f in report["findings"]):
                reviews.append(f"{name} 未确认识别到设计 Token")
        except (OSError, ValueError, subprocess.SubprocessError, TypeError, KeyError, AttributeError) as error:
            failures.append(f"{name} designmd 检查失败 {error}")


def _links(root, docs, failures, reviews):
    checker = runpy.run_path(str(SKILLS / "me-docs/scripts/check_links.py"))
    report = checker["check_files"](root, docs, listed_only=True)
    for category in ("input_errors", "broken", "unverified"):
        reasons = reviews if category == "unverified" else failures
        for issue in report[category]:
            reasons.append(f"{issue['file']}:{issue.get('line', '-')} {issue['reason']}")
    if set(report["files"]) != set(docs):
        failures.append("Markdown 检查未覆盖全部指定文件")


def _control(text):
    if text.startswith("<select"):
        return "select"
    if text.startswith("<textarea"):
        return "textarea"
    attribute = re.search(r"""\s(?:role|type)\s*=\s*\{?\s*["'](checkbox|radio|switch|combobox|listbox|dialog|menu)["']""", text, re.I)
    return attribute[1].lower() if attribute else ""


def _ui(root, files, failures, reviews):
    tsx = [name for name in files if name.endswith(".tsx")]
    primitives = {}
    business = set()
    for name in tsx:
        path = Path(name)
        if path.parent.parts[-2:] == ("components", "ui"):
            primitives[name] = path.stem.lower()
        elif ({"pages", "features", "routes", "views"} & set(path.parts[:-1])
              or path.name in {"page.tsx", "App.tsx"}):
            business.add(name)
    if not business:
        reviews.append("未识别业务 TSX 入口，需核对项目实际组件检查范围")
    if not tsx:
        return

    # Explicit paths and per-file inspection catch ignored, empty or unscanned inputs.
    adopted = "checks/business-controls.yaml" in files and (
        (root / "checks/business-controls.yaml").read_bytes() == RULE.read_bytes()
    )
    while tsx:
        batch = []
        size = 0
        while tsx and size < 16000:
            name = tsx.pop()
            batch.append("./" + name)
            size += len(name) + 5
        result = subprocess.run(
            ["ast-grep", "scan", "--rule", RULE, "--json=compact", "--inspect=entity", *batch],
            cwd=root, capture_output=True, encoding="utf-8", timeout=60,
        )
        scanned = re.findall(r"^sg: entity\|file\|(.+): language=Tsx,appliedRuleCount=1$",
                             result.stderr, re.MULTILINE)
        if set(map(Path, scanned)) != set(map(Path, batch)):
            failures.append("ast-grep 未确认每个 TSX 文件都应用了业务控件规则")
        hits = json.loads(result.stdout)
        if not isinstance(hits, list) or result.returncode != int(bool(hits)):
            failures.append(f"ast-grep 检查异常，退出码 {result.returncode}")
            continue
        for hit in hits:
            name = Path(hit["file"]).as_posix()
            control = _control(hit["text"])
            if control and primitives.get(name) == control:
                continue
            local = any(stem == control and Path(name).is_relative_to(Path(file).parents[2])
                        for file, stem in primitives.items())
            required = name in business and (adopted or local)
            reasons = failures if required else reviews
            reasons.append(f"{name}:{hit['range']['start']['line'] + 1} 核对公共控件 {control}")


def _archive(path):
    if private_path(str(path.resolve())):
        raise ValueError("不能读取私有资料")
    with zipfile.ZipFile(path) as package:
        seen = set()
        has_file = False
        for entry in package.infolist():
            name = entry.orig_filename
            parts = name.removesuffix("/").casefold().split("/")
            if ("\\" in name or ":" in name or "\x00" in name
                    or any(not p or p.endswith((".", " ")) for p in parts)
                    or ".git" in parts or private_path(name)):
                raise ValueError("ZIP 路径不合法或含私有资料")
            key = "/".join(parts)
            mode = stat.S_IFMT(entry.external_attr >> 16)
            if key in seen or mode not in {0, stat.S_IFDIR if entry.is_dir() else stat.S_IFREG}:
                raise ValueError("ZIP 含重名或特殊条目")
            seen.add(key)
            has_file |= not entry.is_dir()
        if not has_file or package.testzip() is not None:
            raise ValueError("ZIP 为空或完整性检查失败")


def check(root: Path, files: list[str], skills: set[str], archives: list[Path]) -> tuple[list[str], list[str]]:
    failures, reviews = [], []
    if skills & {"me-docs", "0-optimize"}:
        docs = [name for name in files if name.lower().endswith((".md", ".markdown"))]
        if docs:
            try:
                _links(root, docs, failures, reviews)
            except (OSError, ValueError, RuntimeError) as error:
                failures.append(f"Markdown 检查失败 {error}")
        elif "me-docs" in skills:
            reviews.append("范围内未发现 Markdown，需核对文档入口")
    if "me-ui" in skills:
        try:
            _ui(root, files, failures, reviews)
        except (OSError, ValueError, subprocess.SubprocessError, KeyError, TypeError) as error:
            failures.append(f"TSX 检查失败 {error}")
    for archive in archives:
        try:
            _archive(root / archive)
        except (OSError, ValueError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error) as error:
            failures.append(f"{archive} 检查失败 {error}")
    return failures, reviews


def _archives(root, archives):
    result = {}
    for name in archives:
        if name.suffix.casefold() != ".zip":
            raise ValueError(f"只接受 ZIP 文件：{name}")
        path = snapshot.checked_input(root, name)
        with path.open("rb") as stream:
            result[name] = file_digest(stream, "sha256").digest()
    return result


def inspect(root, skills, archives, against_head=False, paths=()):
    state = snapshot.capture(root, against_head, paths) if skills else None
    files = list(state.files) if state else []
    packages = _archives(root, archives)
    fail, review = check(root, files, skills, list(packages))
    notices = []
    report = dict(readonly=True, fail=fail, review=review, notices=notices)
    if paths:
        report["listed_files"] = files
    if skills & {"me-docs", "0-optimize"}:
        docs_only = "0-optimize" not in skills
        options = dict(docs_only=docs_only, strict=against_head and not docs_only)
        after = optimize.scan(root, files, **options)
        report["metrics"] = after["counts"]
        before = after
        if against_head:
            with snapshot.head_files(root, state.head) as (names, read):
                before = optimize.scan(root, names, read=read, **options)
                review.extend(stale_options(root, files, cli_options(names, read)))
        errors, concerns = optimize.compare(before, after, notices=notices, **options)
        fail.extend(errors)
        review.extend(concerns)
    if "me-ui" in skills:
        design(root, files, fail, review)
    if (state and state != snapshot.capture(root, against_head, paths)) or packages != _archives(root, archives):
        fail.append("扫描期间文件发生变化")
    report["result"] = "FAIL" if fail else "REVIEW" if review else "READY"
    return report
