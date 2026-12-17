#!/usr/bin/env python3
"""Collect a deterministic project baseline snapshot for 0-optimize."""

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tomllib

SKIP_DIRECTORIES = {
    ".git", ".hg", ".svn", ".venv", "venv", "node_modules", "vendor", "__pycache__",
    ".next", ".nuxt", ".pytest_cache", "build", "dist", "coverage", "target", ".turbo",
}
SOURCE_SUFFIXES = {
    ".c", ".cc", ".cpp", ".cs", ".dart", ".ex", ".exs", ".fs", ".go", ".h", ".hpp",
    ".java", ".js", ".jsx", ".kt", ".lua", ".mjs", ".cjs", ".php", ".py", ".rb",
    ".rs", ".scala", ".sh", ".ps1", ".sql", ".svelte", ".swift", ".ts", ".tsx", ".vue",
}
GIT_REPO_ENV_VARS = {
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
    "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
}
TOOL_PROBES = {
    "frontend": ("lighthouse", "npx", "playwright"),
    "backend": ("k6", "oha", "go", "pytest", "py-spy"),
    "static": ("scc", "jscpd", "knip", "golangci-lint", "ruff", "eslint"),
}


def entry_stat(path: Path):
    try:
        info = path.lstat()
    except (FileNotFoundError, NotADirectoryError, OSError):
        return None
    if stat.S_ISLNK(info.st_mode):
        return None
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return None
    return info


def iter_project_files(root: Path):
    exclusions = [f"--exclude={d}/" for d in sorted(SKIP_DIRECTORIES)]
    git_env = {k: v for k, v in os.environ.items() if k not in GIT_REPO_ENV_VARS}
    git_env["GIT_OPTIONAL_LOCKS"] = "0"
    try:
        listing = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others",
             "--exclude-standard", *exclusions, "--"],
            env=git_env, capture_output=True, check=False,
        )
        use_git = listing.returncode == 0
    except OSError:
        listing = None
        use_git = False

    if use_git and listing is not None:
        seen = set()
        for raw in listing.stdout.split(b"\0"):
            if not raw or raw in seen:
                continue
            seen.add(raw)
            rel = Path(os.fsdecode(raw))
            if rel.anchor or ".." in rel.parts:
                continue
            if any(p.casefold() in SKIP_DIRECTORIES for p in rel.parts[:-1]):
                continue
            info = entry_stat(root / rel)
            if info is not None and stat.S_ISREG(info.st_mode):
                yield rel, info.st_size
        return

    yield from walk_filesystem(root)


def walk_filesystem(root: Path, *, workspace=False):
    """In workspace mode also surface pruned artifact directories, without entering them."""
    def fail(error):
        raise error

    for loc, dirs, files in os.walk(root, onerror=fail if workspace else None):
        cur = Path(loc)
        if workspace and cur != root and (
            not VCS_MARKERS.isdisjoint(map(str.casefold, dirs))
            or not VCS_MARKERS.isdisjoint(map(str.casefold, files))
        ):
            dirs.clear()
            continue
        descend = []
        for d in sorted(dirs):
            path = cur / d
            name = d.casefold()
            if not workspace and name in SKIP_DIRECTORIES:
                continue
            if entry_stat(path) is None:
                continue
            if workspace:
                if name in PRIVATE_DIRS or name.startswith(".env"):
                    continue
                if name in ARTIFACT_DIRS:
                    if not any(os.path.lexists(path / marker) for marker in VCS_MARKERS):
                        yield path.relative_to(root), None
                    continue
            if name not in SKIP_DIRECTORIES:
                descend.append(d)
        dirs[:] = descend
        for name in sorted(files):
            p = cur / name
            info = entry_stat(p)
            if info is not None and stat.S_ISREG(info.st_mode):
                yield p.relative_to(root), info.st_size


VCS_MARKERS = {".git", ".hg", ".svn"}
PRIVATE_DIRS = VCS_MARKERS | {".ssh", ".gnupg", ".aws", ".azure", ".kube", "secrets"}
PRIVATE_ROOT_NOTES = {"private.md", "ssh.md"}
ARTIFACT_DIRS = {
    ".tmp", ".cache", ".pytest_cache", ".mypy_cache", ".ruff_cache", "__pycache__", ".parcel-cache",
    ".turbo", ".next", ".nuxt", "build", "dist", "coverage", "target",
}
CONFIG_FILES = {
    "package.json", "pyproject.toml", "requirements.txt", "go.mod", "cargo.toml",
    "pom.xml", "build.gradle", "build.gradle.kts", "makefile", "justfile", "dockerfile",
    "taskfile.yml", "taskfile.yaml", "tsconfig.json", "config.toml", "compose.yaml",
}


def workspace_inventory(root: Path, top_n: int, max_files: int):
    """Collect path hints only. No content reads, executable probes, writes or deletions."""
    for directory in (*reversed(root.parents), root):
        info = entry_stat(directory)
        if info is None or not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"expected a readable, non-link directory: {directory}")
    structure = defaultdict(set)
    candidates = defaultdict(set)
    scanned = 0
    truncated = False
    for rel, size in walk_filesystem(root, workspace=True):
        name, suffix = rel.name.casefold(), rel.suffix.casefold()
        if len(rel.parts) == 1 and name in PRIVATE_ROOT_NOTES:
            continue
        if name.startswith((".env", "id_rsa", "id_ed25519", "credentials.", "secrets.")) or suffix in {".key", ".pem", ".pfx", ".p12"}:
            continue
        if scanned >= max_files:
            truncated = True
            break
        scanned += 1
        path = rel.as_posix()
        if size is None:
            candidates["artifact_dirs"].add(path)
            continue
        if suffix in {".md", ".mdx", ".rst", ".adoc"} or name in {"readme", "license", "changelog"}:
            structure["documents"].add(path)
        elif name in CONFIG_FILES or path.startswith(".github/workflows/") or name.startswith(("vite.config.", "webpack.config.")):
            structure["configurations"].add(path)
        elif suffix in SOURCE_SUFFIXES:
            structure["source_dirs"].add(rel.parent.as_posix())
        if name in {
            "verify", "verify.py", "verify.sh", "verify.ps1", "verify.cmd",
            "verify.bat", "verify.js", "verify.mjs", "verify.ts",
        } and "assets" not in path.casefold().split("/"):
            structure["verify_candidates"].add(path)

        if rel.parent == Path("docs") and (suffix == ".txt" or re.search(r"20\d\d-?\d\d-?\d\d", name)):
            candidates["historical_docs"].add(path)
        elif suffix in {".zip", ".tar", ".gz", ".tgz", ".7z", ".rar"}:
            candidates["archives"].add(path)
        elif suffix in {".tmp", ".log", ".bak", ".swp"} or name.startswith(("screenshot-", "screenshot_", "屏幕截图", "截图")):
            candidates["temporary_files"].add(path)
        elif len(rel.parts) == 1 and name.startswith(("tmp_", "temp_", "debug_", "scratch", "test-output")):
            candidates["root_misc"].add(path)

    def samples(groups):
        return {key: {"count": len(paths), "paths": sorted(paths)[:top_n]} for key, paths in sorted(groups.items())}

    return {
        "entries_scanned": scanned, "truncated": truncated,
        "structure": samples(structure), "cleanup_candidates": samples(candidates),
    }


def count_lines(path: Path):
    total = 0
    non_empty = 0
    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                total += 1
                if line.strip():
                    non_empty += 1
    except OSError:
        return 0, 0
    return total, non_empty


def detect_dependencies(root: Path):
    deps = {}
    pkg = root / "package.json"
    if pkg.is_file():
        try:
            data = json.loads(pkg.read_text(encoding="utf-8-sig"))
            deps["npm_dependencies"] = len(data.get("dependencies") or {})
            deps["npm_devDependencies"] = len(data.get("devDependencies") or {})
        except (OSError, ValueError):
            pass

    gomod = root / "go.mod"
    if gomod.is_file():
        try:
            in_block = False
            count = 0
            for raw in gomod.read_text(encoding="utf-8", errors="replace").splitlines():
                line = raw.split("//", 1)[0].strip()
                if line == "require (":
                    in_block = True
                elif in_block and line == ")":
                    in_block = False
                elif in_block and line:
                    count += 1
                elif line.startswith("require ") and not line.endswith("("):
                    count += 1
            deps["go_requires"] = count
        except OSError:
            pass

    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8-sig"))
            proj = data.get("project") if isinstance(data.get("project"), dict) else {}
            opt = proj.get("optional-dependencies") if isinstance(proj.get("optional-dependencies"), dict) else {}
            groups = data.get("dependency-groups") if isinstance(data.get("dependency-groups"), dict) else {}
            tool = data.get("tool") if isinstance(data.get("tool"), dict) else {}
            poetry = tool.get("poetry") if isinstance(tool.get("poetry"), dict) else {}
            poetry_deps = poetry.get("dependencies") if isinstance(poetry.get("dependencies"), dict) else {}
            poetry_groups = poetry.get("group") if isinstance(poetry.get("group"), dict) else {}
            has_poetry = "dependencies" in poetry or any(
                isinstance(g, dict) and "dependencies" in g for g in poetry_groups.values()
            )
            if "dependencies" in proj or "optional-dependencies" in proj or "dependency-groups" in data or has_poetry:
                proj_deps = proj.get("dependencies")
                items = list(proj_deps) if isinstance(proj_deps, list) else []
                for vals in (*opt.values(), *groups.values()):
                    if isinstance(vals, list):
                        items.extend(vals)
                count = sum(1 for x in items if isinstance(x, str))
                count += sum(1 for k in poetry_deps if isinstance(k, str) and k.casefold() != "python")
                for grp in poetry_groups.values():
                    if isinstance(grp, dict) and isinstance(grp.get("dependencies"), dict):
                        count += sum(1 for k in grp["dependencies"] if isinstance(k, str) and k.casefold() != "python")
                deps["pyproject_dependencies"] = count
        except (OSError, ValueError):
            pass

    req = root / "requirements.txt"
    if req.is_file():
        try:
            lines = [
                l.strip() for l in req.read_text(encoding="utf-8", errors="replace").splitlines()
                if l.strip() and not l.strip().startswith(("#", "-"))
            ]
            deps["pip_requirements"] = len(lines)
        except OSError:
            pass

    cargo = root / "Cargo.toml"
    if cargo.is_file():
        try:
            in_deps = False
            count = 0
            for raw in cargo.read_text(encoding="utf-8", errors="replace").splitlines():
                line = raw.split("#", 1)[0].strip()
                if line.startswith("["):
                    in_deps = line in ("[dependencies]", "[dev-dependencies]", "[build-dependencies]")
                elif in_deps and "=" in line:
                    count += 1
            deps["cargo_dependencies"] = count
        except OSError:
            pass

    return deps


def detect_stacks(root: Path, by_ext: dict):
    stacks = []
    if (root / "package.json").is_file() or any(e in by_ext for e in (".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte")):
        stacks.append("node/web")
    if (root / "go.mod").is_file() or ".go" in by_ext:
        stacks.append("go")
    if (root / "pyproject.toml").is_file() or (root / "requirements.txt").is_file() or ".py" in by_ext:
        stacks.append("python")
    if (root / "Cargo.toml").is_file() or ".rs" in by_ext:
        stacks.append("rust")
    if (root / "pom.xml").is_file() or ".java" in by_ext or ".kt" in by_ext:
        stacks.append("java/jvm")
    return stacks


def build_snapshot(root: Path, top_n: int, max_files: int):
    info = entry_stat(root)
    if info is None or not stat.S_ISDIR(info.st_mode):
        raise ValueError(f"not a regular directory: {root}")

    by_ext = defaultdict(lambda: {"files": 0, "lines": 0, "non_empty_lines": 0})
    file_records = []
    files_scanned = 0
    truncated = False
    large_files = 0
    total_lines = 0
    total_non_empty = 0

    for rel, size in iter_project_files(root):
        name = rel.name.casefold()
        if len(rel.parts) == 1 and name in PRIVATE_ROOT_NOTES:
            continue
        if name == ".git" or (name == ".env" or name.startswith(".env.")) and name not in {".env.example", ".env.sample", ".env.template"}:
            continue
        if files_scanned >= max_files:
            truncated = True
            break
        files_scanned += 1
        suffix = rel.suffix.casefold()
        if suffix not in SOURCE_SUFFIXES:
            continue
        lines, non_empty = count_lines(root / rel)
        total_lines += lines
        total_non_empty += non_empty
        if lines > 500:
            large_files += 1
        ext_stat = by_ext[suffix]
        ext_stat["files"] += 1
        ext_stat["lines"] += lines
        ext_stat["non_empty_lines"] += non_empty
        file_records.append({
            "path": rel.as_posix(),
            "lines": lines,
            "non_empty_lines": non_empty,
            "bytes": size,
        })

    file_records.sort(key=lambda r: (-r["lines"], r["path"]))
    sorted_ext = dict(sorted(by_ext.items(), key=lambda kv: (-kv[1]["lines"], kv[0])))
    stacks = detect_stacks(root, sorted_ext)
    deps = detect_dependencies(root)
    available_tools = {
        group: [tool for tool in tools if shutil.which(tool)]
        for group, tools in TOOL_PROBES.items()
    }
    quadrants = ["3_delivery", "4_complexity"]
    if "node/web" in stacks:
        quadrants.insert(0, "1_frontend_entry")
    if any(s in stacks for s in ("go", "python", "rust", "java/jvm", "node/web")):
        quadrants.insert(1 if "1_frontend_entry" in quadrants else 0, "2_service_data")

    return {
        "root": str(root),
        "files_scanned": files_scanned,
        "truncated": truncated,
        "stacks": stacks,
        "suggested_quadrants": quadrants,
        "summary": {
            "source_files": len(file_records),
            "total_lines": total_lines,
            "non_empty_lines": total_non_empty,
            "large_files_gt_500": large_files,
            "total_dependencies": sum(deps.values()),
            "by_extension": sorted_ext,
        },
        "top_files": file_records[:top_n],
        "dependencies": deps,
        "available_tools": available_tools,
    }


def compute_delta(before: dict, after: dict):
    b_sum = before.get("summary", {})
    a_sum = after.get("summary", {})
    keys = ("source_files", "total_lines", "non_empty_lines", "large_files_gt_500", "total_dependencies")
    return {k: a_sum.get(k, 0) - b_sum.get(k, 0) for k in keys}


def compact_view(snapshot: dict) -> dict:
    s = snapshot["summary"]
    out = {
        "files_scanned": snapshot["files_scanned"],
        "truncated": snapshot["truncated"],
        "stacks": snapshot["stacks"],
        "suggested_quadrants": snapshot["suggested_quadrants"],
        "summary": {k: s[k] for k in ("source_files", "total_lines", "non_empty_lines", "large_files_gt_500", "total_dependencies")},
        "top_files": snapshot["top_files"][:5],
        "available_tools": snapshot["available_tools"],
    }
    if "delta" in snapshot:
        out["delta"] = snapshot["delta"]
    return out


def main():
    parser = argparse.ArgumentParser(description="Collect a deterministic project baseline snapshot for 0-optimize.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root (default: cwd)")
    parser.add_argument("--top", type=int, default=10, help="largest files or workspace samples per group (default: 10)")
    parser.add_argument("--max-files", type=int, default=5000, help="max files to scan (default: 5000)")
    parser.add_argument("--out", type=Path, help="optional path to save full snapshot JSON (stdout prints compact summary)")
    parser.add_argument("--compare", type=Path, help="optional baseline JSON path to compute delta")
    parser.add_argument("--summary", action="store_true", help="print compact summary instead of full JSON")
    parser.add_argument("--workspace", action="store_true", help="read-only structure and cleanup hints, --top paths per group")
    args = parser.parse_args()

    if args.workspace and (args.compare or args.out):
        parser.error("--workspace is read-only and cannot be combined with --out or --compare")
    try:
        if args.workspace:
            top = min(args.top, 5) if args.summary else args.top
            report = workspace_inventory(args.root, max(1, top), max(1, args.max_files))
            sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0
        snapshot = build_snapshot(args.root.resolve(strict=True), max(1, args.top), max(1, args.max_files))
        if args.compare:
            before = json.loads(args.compare.read_text(encoding="utf-8-sig"))
            snapshot["delta"] = compute_delta(before, snapshot)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 1

    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    view = compact_view(snapshot) if (args.summary or args.out or args.compare) else snapshot
    print(json.dumps(view, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
