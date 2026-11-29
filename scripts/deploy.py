"""Mirror this repository's 0-* and me-* skills into local agent skill directories.

Only the nine managed skill folders are touched; other skills in the targets stay as they are.
"""
import argparse
import shutil
import sys
from pathlib import Path

REPO_SKILLS = Path(__file__).resolve().parents[1] / "skills"
SKILLS = ["0-setup", "0-plan", "0-build", "0-review", "0-optimize", "0-handoff", "0-learn", "me-ui", "me-tools"]
HOME = Path.home()
DEFAULT_TARGETS = [
    Path(r"D:\DATA\cc switch\skills"),
    HOME / ".codex" / "skills",
    HOME / ".gemini" / "config" / "skills",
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
    # Ignore CRLF/LF so checkout line endings do not count as drift.
    return a.read_bytes().replace(b"\r\n", b"\n") == b.read_bytes().replace(b"\r\n", b"\n")


def drift(src: Path, dst: Path) -> list[str]:
    s, d = files(src), files(dst)
    out = [f"+ {r}" for r in sorted(s - d)]
    out += [f"- {r}" for r in sorted(d - s)]
    out += [f"~ {r}" for r in sorted(s & d) if not same(src / r, dst / r)]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="report drift only; exit 1 when any target differs")
    ap.add_argument("--target", action="append", type=Path, help="override target skill roots (repeatable)")
    args = ap.parse_args()

    dirty = False
    for root in args.target or DEFAULT_TARGETS:
        if not root.is_dir():
            print(f"skip (missing): {root}")
            continue
        for name in SKILLS:
            src, dst = REPO_SKILLS / name, root / name
            changes = drift(src, dst)
            if not changes:
                continue
            dirty = True
            print(f"{dst}: {len(changes)} change(s)")
            for c in changes:
                print(f"  {c}")
            if not args.check:
                tmp = root / f".{name}.tmp"
                if tmp.exists():
                    shutil.rmtree(tmp)
                shutil.copytree(src, tmp, ignore=shutil.ignore_patterns(*SKIP, "*.pyc"))
                if dst.exists():
                    shutil.rmtree(dst)
                tmp.rename(dst)
    if not dirty:
        print("all targets match the repository")
    return 1 if (dirty and args.check) else 0


if __name__ == "__main__":
    sys.exit(main())
