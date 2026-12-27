"""Skill-specific checks. Only inspect supplied files, never extract a package."""

import hashlib
import json
from pathlib import Path
import re
import runpy
import shutil
import stat
import subprocess
import zipfile
import zlib

SKILLS = Path(__file__).resolve().parents[3]
RULE = SKILLS / "me-ui/assets/business-controls.yaml"
OPTION = re.compile(rb"(?<![-\w])--[a-zA-Z][a-zA-Z0-9_-]*")


def cli_options(root, files, *, digests=None):
    """Index public-looking option spellings without persisting source lines."""
    found = {}
    for name in files:
        if Path(name).suffix.lower() not in {
            ".py", ".go", ".rs", ".js", ".ts", ".sh", ".ps1", ".c", ".cpp", ".java",
        } or re.search(r"(^|[./_-])(tests?|specs?)([./_-]|$)", name.lower()):
            continue
        data = (root / name).read_bytes()
        if digests is not None and hashlib.sha256(data).hexdigest() != digests[name]:
            raise ValueError(f"采集参数时现场改变 {name}")
        for flag in set(OPTION.findall(data)):
            found.setdefault(flag.decode(), []).append(name)
    return found


def stale_options(root, files, before):
    removed = before.keys() - cli_options(root, files).keys()
    if not removed:
        return []
    return [f"{name} 仍引用源码中已消失的 {flag}"
            for name in files if name.lower().endswith((".md", ".markdown"))
            for flag in sorted({s.decode() for s in OPTION.findall((root / name).read_bytes())} & removed)]


def facts(root, files, policy):
    errors = []
    for rule in ("expect", "forbid"):
        for name, value in policy[rule]:
            if name not in files or not value.strip():
                errors.append(f"{name} 缺少受检文件或有效断言")
                continue
            text = (root / name).read_text(encoding="utf-8-sig")
            if not text.strip() or (value in text) != (rule == "expect"):
                errors.append(f"{name} 未满足 {rule} 断言")
    return errors


def design(root, failures, reviews):
    tool = shutil.which("designmd")
    if not tool:
        failures.append("缺少 designmd")
        return
    result = subprocess.run([tool, "lint", "DESIGN.md"], cwd=root, capture_output=True, encoding="utf-8")
    report = json.loads(result.stdout)
    if result.returncode or report["summary"]["errors"]:
        failures.append("DESIGN.md lint 失败")
    if report["summary"]["warnings"]:
        reviews.append("DESIGN.md lint 有警告")
    if not any(f.get("rule") == "token-summary" and re.search(r"\b[1-9]\d* ", f["message"])
               for f in report["findings"]):
        reviews.append("DESIGN.md 未确认识别到设计 Token")


def _links(root, docs, failures, reviews):
    checker = runpy.run_path(str(SKILLS / "me-docs/scripts/check_links.py"))
    report = checker["check_files"](root, docs)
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
    if path.resolve().name.casefold() in {"private.md", "ssh.md", ".env"}:
        raise ValueError("不能读取私有资料")
    with zipfile.ZipFile(path) as package:
        seen = set()
        has_file = False
        for entry in package.infolist():
            name = entry.orig_filename
            parts = name.removesuffix("/").casefold().split("/")
            if ("\\" in name or ":" in name or "\x00" in name
                    or any(not p or p.endswith((".", " ")) for p in parts)
                    or set(parts) & {".git", "private.md", "ssh.md", ".env"}
                    or any(p.startswith(".env.") and p not in {".env.example", ".env.sample", ".env.template"}
                           for p in parts)):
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
