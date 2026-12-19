"""Check documentation changes and explicit AC facts in one Git scope."""
import argparse
from pathlib import Path
import subprocess
import sys

DOCS = {".md", ".mdx", ".rst", ".adoc", ".txt"}
CODE = set(".py .js .mjs .cjs .ts .tsx .jsx .vue .svelte .html .css .scss .go .rs .c .h .cpp "
           ".cc .hpp .cs .java .kt .swift .dart .php .rb .sh .ps1 .psm1 .cmd .bat .sql .rules "
           ".json .yaml .yml .toml .ini .cfg .proto .graphql .gql .tf .tfvars .hcl .dockerfile".split())
CONFIG_NAMES = {"dockerfile", "makefile", "justfile", "procfile"}
LOCKFILES = {"package-lock.json", "pnpm-lock.yaml", "npm-shrinkwrap.json"}


def is_tracked_source(path: Path) -> bool:
    name = path.name.casefold()
    if name in LOCKFILES:
        return False
    return path.suffix.lower() in CODE or name in CONFIG_NAMES


def check(root, base, staged, expected, forbidden):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], stdin=subprocess.DEVNULL)

    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("--root must be the project Git root")
    if base is None:
        # An unborn branch has no HEAD. Compute the empty tree for this repo's hash format.
        base = git("rev-parse", "--revs-only", "HEAD").strip().decode()
        if not base:
            base = git("hash-object", "-t", "tree", "--stdin").strip().decode()
    rev = git("rev-parse", "--verify", "--end-of-options", base + "^{tree}").strip().decode()
    scope = ["--cached"] if staged else []
    raw = git("diff", "--numstat", "-z", "--no-renames", "--no-ext-diff", "--no-textconv",
              "--ignore-blank-lines", "--ignore-space-at-eol", *scope, rev, "--")
    changed, edited = set(), set()
    for row in raw.split(b"\0"):
        if not row:
            continue
        added, removed, name = row.split(b"\t", 2)
        path = Path(name.decode())
        changed.add(path)
        if added not in (b"-", b"0") or removed not in (b"-", b"0"):
            edited.add(path)
    if not staged:
        names = git("ls-files", "--others", "--exclude-standard", "-z")
        new = {Path(p.decode()) for p in names.split(b"\0") if p}
        changed.update(new)
        edited.update(new)
    elif edited:
        # Read regular index entries only, never a deleted file or a symlink's target.
        entries = git("ls-files", "--stage", "-z").split(b"\0")
        edited.intersection_update(Path(e.split(b"\t", 1)[1].decode()) for e in entries if e.startswith(b"100"))

    def contents(path):
        if path not in edited or path.name.casefold() in {"private.md", "ssh.md"}:
            return ""
        if staged:
            return git("show", ":" + path.as_posix()).decode("utf-8-sig")
        file = root / path
        if not file.is_file() or file.resolve() != file:
            return ""
        return file.read_text(encoding="utf-8-sig")

    required = {Path(p) for p, _ in expected + forbidden}
    if not required and not any(is_tracked_source(p) for p in changed):
        return []
    candidates = required or {p for p in edited if p.suffix.lower() in DOCS}
    errors = []
    has_doc = False
    for path in sorted(candidates):
        text = contents(path)
        if not text.strip() or "\0" in text:
            if required:
                errors.append(f"{path.as_posix()}: missing or unchanged")
            continue
        if path.suffix.lower() in DOCS:
            has_doc = True
            if not required:
                break
        if any(not value.strip() or value not in text for p, value in expected if Path(p) == path):
            errors.append(f"{path.as_posix()}: missing expected text")
        if any(value in text for p, value in forbidden if Path(p) == path):
            errors.append(f"{path.as_posix()}: obsolete text still present")
    if not has_doc:
        errors.append("Source changes require a documentation update in the same scope.")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--base", help="starting commit (default: HEAD)")
    parser.add_argument("--staged", action="store_true", help="inspect the index instead of the worktree")
    for flag in ("--expect", "--forbid"):
        parser.add_argument(flag, action="append", nargs=2, metavar=("FILE", "TEXT"), default=[])
    args = parser.parse_args()
    try:
        errors = check(args.root.resolve(), args.base, args.staged, args.expect, args.forbid)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Document check failed: {exc}")
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
