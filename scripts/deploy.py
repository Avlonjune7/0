"""Mirror this repository's 0-* and me-* skills and global agent config into local agent directories.

By default, syncs both:
1. The managed skill folders (cc-switch, Codex, Antigravity, optional Claude Code / Gemini CLI), pruning retired ones.
2. Global AGENTS.md / CLAUDE.md, subagent definitions, execpolicy rules, and git-guard hooks (via scripts/install.py).
"""
import argparse
import importlib.util
import os
import re
import shutil
import stat
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
REPO_SKILLS = REPO_ROOT / "skills"
SKILLS = ["0-docs", "0-plan", "0-build", "0-review", "0-optimize", "0-handoff", "0-learn", "0-retro", "me-ui", "me-tools"]
RETIRED_SKILLS: list[str] = ["me-style", "0-setup"]
HOME = Path.home()
PRIMARY_TARGETS = [
    Path(r"D:\DATA\cc switch\skills"),
    HOME / ".codex" / "skills",
    HOME / ".gemini" / "config" / "skills",
]
OPTIONAL_TARGETS = [
    HOME / ".gemini" / "skills",
]
if shutil.which("claude"):
    OPTIONAL_TARGETS.append(HOME / ".claude" / "skills")
SKIP = {"__pycache__", ".pytest_cache", ".DS_Store", "Thumbs.db"}


def is_reparse_or_link(p: Path) -> bool:
    if p.is_symlink():
        return True
    try:
        st = os.lstat(p)
    except OSError:
        return False
    return bool(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def remove_entry(p: Path) -> None:
    if is_reparse_or_link(p):
        try:
            p.unlink()
        except (PermissionError, IsADirectoryError):
            os.rmdir(p)
    elif p.is_dir():
        shutil.rmtree(p)
    else:
        p.unlink(missing_ok=True)


def files(root: Path) -> set[str]:
    if not root.is_dir():
        return set()
    return {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and not SKIP.intersection(p.relative_to(root).parts) and p.suffix != ".pyc"
    }


def same(a: Path, b: Path) -> bool:
    return a.read_bytes().replace(b"\r\n", b"\n") == b.read_bytes().replace(b"\r\n", b"\n")


def drift(src: Path, dst: Path) -> list[str]:
    s, d = files(src), files(dst)
    out = [f"+ {r}" for r in sorted(s - d)]
    out += [f"- {r}" for r in sorted(d - s)]
    out += [f"~ {r}" for r in sorted(s & d) if not same(src / r, dst / r)]
    return out


def recover_if_interrupted(dst: Path) -> bool:
    """If a previous run crashed after renaming dst -> .bak, restore .bak before comparing or replacing."""
    bak = dst.parent / f".{dst.name}.bak"
    if not dst.exists() and bak.exists():
        bak.rename(dst)
        return True
    return False


def sync_in_place(src: Path, dst: Path) -> None:
    """Fallback when Windows holds a directory handle on dst (cannot rename dir, can update files)."""
    dst.mkdir(parents=True, exist_ok=True)
    src_files = files(src)
    dst_files = files(dst)
    for rel in sorted(dst_files - src_files):
        (dst / rel).unlink(missing_ok=True)
    for rel in sorted(src_files):
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / rel, target)
    for d in sorted((p for p in dst.rglob("*") if p.is_dir()), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()


def safe_replace_dir(src: Path, dst: Path) -> None:
    """Copy to a sibling temp directory, swap via backup, and fall back to in-place sync on Windows lock."""
    recover_if_interrupted(dst)
    parent = dst.parent
    tmp = parent / f".{dst.name}.tmp"
    bak = parent / f".{dst.name}.bak"
    for p in (tmp, bak):
        if p.exists():
            shutil.rmtree(p)
    shutil.copytree(src, tmp, ignore=shutil.ignore_patterns(*SKIP, "*.pyc"))
    try:
        if dst.exists():
            dst.rename(bak)
        tmp.rename(dst)
    except PermissionError:
        if not dst.exists() and bak.exists():
            bak.rename(dst)
        if tmp.exists():
            shutil.rmtree(tmp, ignore_errors=True)
        sync_in_place(src, dst)
    except Exception:
        if not dst.exists() and bak.exists():
            bak.rename(dst)
        if tmp.exists():
            shutil.rmtree(tmp, ignore_errors=True)
        raise
    else:
        if bak.exists():
            shutil.rmtree(bak, ignore_errors=True)


def resolve_targets(explicit: list[Path] | None, check: bool = False) -> tuple[list[Path], list[Path]]:
    if explicit:
        found = [p for p in explicit if p.is_dir()]
        missing = [p for p in explicit if not p.is_dir()]
        return found, missing
    found = [p for p in PRIMARY_TARGETS if p.is_dir()]
    for opt in OPTIONAL_TARGETS:
        if opt.is_dir() and opt not in found:
            found.append(opt)
        elif opt.name == "skills" and (HOME / ".claude") == opt.parent and opt.parent.is_dir():
            if not check:
                opt.mkdir(parents=True, exist_ok=True)
            if opt not in found:
                found.append(opt)
    return found, []


def deploy(targets: list[Path] | None = None, check: bool = False) -> int:
    for name in SKILLS:
        entry = REPO_SKILLS / name / "SKILL.md"
        try:
            text = entry.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            print(f"ERROR: invalid source {entry}: {exc}")
            return 1
        header = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
        if not header or re.findall(r"^name:[ \t]*(.*?)[ \t]*$", header[1], re.M) != [name]:
            print(f"ERROR: invalid source {entry}: expected frontmatter name {name!r}")
            return 1
    active, missing_explicit = resolve_targets(targets, check=check)
    if missing_explicit:
        for m in missing_explicit:
            print(f"ERROR: target directory does not exist: {m}")
        return 1
    if not active:
        print("ERROR: no active target skill directories found")
        return 1

    dirty = False
    for root in active:
        for name in SKILLS:
            src, dst = REPO_SKILLS / name, root / name
            if not check and root.is_dir():
                recover_if_interrupted(dst)
            changes = drift(src, dst)
            if not changes:
                continue
            dirty = True
            print(f"{dst}: {len(changes)} change(s)")
            for c in changes:
                print(f"  {c}")
            if not check:
                safe_replace_dir(src, dst)
        for name in RETIRED_SKILLS:
            for p in (root / name, root / f".{name}.bak", root / f".{name}.tmp"):
                if not os.path.lexists(p):
                    continue
                dirty = True
                removed = sorted(files(p)) if p.is_dir() and not is_reparse_or_link(p) else []
                print(f"{p}: retired ({len(removed) or 1} change(s))")
                for r in (removed or [p.name]):
                    print(f"  - {r}")
                if not check:
                    remove_entry(p)
    if not dirty:
        print(f"all {len(active)} active target(s) match the repository: " + ", ".join(str(p) for p in active))
    return 1 if (dirty and check) else 0


def deploy_global(check: bool = False) -> int:
    install_script = REPO_ROOT / "scripts" / "install.py"
    if not install_script.is_file():
        return 0
    spec = importlib.util.spec_from_file_location("install_mod", install_script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.run_install(check=check)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="report drift only; exit 1 when any target differs")
    ap.add_argument("--target", action="append", type=Path, help="explicit target skill root(s) (implies --skills-only)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--skills-only", action="store_true", help=f"sync only the {len(SKILLS)} managed skill folders")
    mode.add_argument("--global-only", action="store_true", help="sync only global AGENTS.md, hooks, rules, and subagents")
    args = ap.parse_args()
    if args.global_only and args.target:
        ap.error("--target cannot be combined with --global-only")

    rc = 0
    if not args.global_only:
        rc |= deploy(args.target, check=args.check)
        if rc and not args.check:
            return 1
    if not args.skills_only and not args.target:
        rc |= deploy_global(check=args.check)
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
