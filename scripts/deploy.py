"""Mirror this repository's 0-* and me-* skills into local agent skill directories.

Only the nine managed skill folders are touched; other skills in the targets stay as they are.
Primary targets: cc-switch, Codex (~/.codex/skills), Antigravity (~/.gemini/config/skills).
Optional targets (synced automatically when parent directory exists): Claude Code (~/.claude/skills), Gemini CLI (~/.gemini/skills).
"""
import argparse
import shutil
import sys
from pathlib import Path

REPO_SKILLS = Path(__file__).resolve().parents[1] / "skills"
SKILLS = ["0-setup", "0-plan", "0-build", "0-review", "0-optimize", "0-handoff", "0-learn", "me-ui", "me-tools"]
HOME = Path.home()
PRIMARY_TARGETS = [
    Path(r"D:\DATA\cc switch\skills"),
    HOME / ".codex" / "skills",
    HOME / ".gemini" / "config" / "skills",
]
OPTIONAL_TARGETS = [
    HOME / ".claude" / "skills",
    HOME / ".gemini" / "skills",
]
SKIP = {"__pycache__", ".pytest_cache", ".DS_Store", "Thumbs.db"}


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


def safe_replace_dir(src: Path, dst: Path) -> None:
    """Copy to a sibling temp directory, swap via backup, and roll back if swap fails."""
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
    # For optional platforms (e.g. ~/.claude/skills), activate when ~/.claude exists (or the skills dir already exists).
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
    if not dirty:
        print(f"all {len(active)} active target(s) match the repository")
    return 1 if (dirty and check) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="report drift only; exit 1 when any target differs")
    ap.add_argument("--target", action="append", type=Path, help="explicit target skill root(s) (repeatable)")
    args = ap.parse_args()
    return deploy(args.target, check=args.check)


if __name__ == "__main__":
    sys.exit(main())
