"""Mirror this repository's 0-* and me-* skills and global agent config into local agent directories.

By default, syncs both:
1. The managed skill folders (cc-switch, Codex, Antigravity, optional Gemini CLI), preserving unknown local content.
2. Global AGENTS.md, subagent definitions, execpolicy rules, and git-guard hooks (via scripts/install.py).
"""
import argparse
import hashlib
import io
import importlib.util
import os
import re
import runpy
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
REPO_SKILLS = REPO_ROOT / "skills"
CATALOG = runpy.run_path(str(REPO_SKILLS / "0-learn/scripts/skill_catalog.py"))
SKILLS = CATALOG["SKILLS"]
RETIRED_SKILLS = CATALOG["RETIRED_SKILLS"]
HOME = Path.home()
PRIMARY_TARGETS = [
    Path(r"D:\DATA\cc switch\skills"),
    HOME / ".codex" / "skills",
    HOME / ".gemini" / "config" / "skills",
]
OPTIONAL_TARGETS = [
    HOME / ".gemini" / "skills",
]
SUMMARY_LIMIT = 20


class DeployError(RuntimeError):
    """A deployment precondition failed."""


def is_reparse_or_link(p: Path) -> bool:
    if p.is_symlink():
        return True
    try:
        st = os.lstat(p)
    except OSError:
        return False
    return bool(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def resolve_revision(revision: str = "HEAD") -> str:
    if revision != "HEAD" and not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise DeployError("expected HEAD or a full commit ID")
    proc = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "rev-parse", "--verify", f"{revision}^{{commit}}"],
        capture_output=True, text=True,
    )
    sha = proc.stdout.strip()
    if proc.returncode or not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise DeployError(f"cannot resolve commit {revision} in {REPO_ROOT}")
    return sha


def snapshot(names, revision="HEAD"):
    """Read only tracked files from one immutable Git tree, never the index or working copy."""
    if revision != "HEAD" and not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise DeployError("expected a full base commit ID")
    proc = subprocess.run(["git", "-C", str(REPO_ROOT), "archive", "--format=tar", revision,
                           "--", *("skills/" + n for n in names)], capture_output=True)
    if proc.returncode:
        raise DeployError(f"cannot read committed skills at {revision}")
    trees = {n: {} for n in names}
    with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as archive:
        for item in archive:
            if item.isdir():
                continue
            parts = item.name.split("/")
            if (not item.isfile() or len(parts) < 3 or parts[0] != "skills" or parts[1] not in trees
                    or any(x in ("", ".", "..") or "\\" in x or ":" in x for x in parts)):
                raise DeployError(f"invalid archive entry: {item.name}")
            trees[parts[1]]["/".join(parts[2:])] = archive.extractfile(item).read()
    return trees


def local_tree(root):
    assert_plain_tree(root, optional=True)
    if not root.exists():
        return {}
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*")
            if p.is_file() and not (p.suffix == ".pyc" and p.parent.name == "__pycache__")}


def normalized(data):
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def fingerprint(tree):
    h = hashlib.sha256()
    for name, data in sorted(tree.items()):
        h.update(name.encode() + b"\0" + hashlib.sha256(normalized(data)).digest())
    return h.hexdigest()


def drift(src, dst):
    out = [f"+ {r}" for r in sorted(src.keys() - dst.keys())]
    out += [f"- {r}" for r in sorted(dst.keys() - src.keys())]
    out += [f"~ {r}" for r in sorted(src.keys() & dst.keys()) if normalized(src[r]) != normalized(dst[r])]
    return out


def read_baseline(path):
    if not os.path.lexists(path):
        return None
    if not is_reparse_or_link(path) and path.is_file() and path.stat().st_size == 64:
        data = path.read_bytes()
        if re.fullmatch(b"[0-9a-f]{64}", data):
            return data.decode()
    raise DeployError(f"invalid sync baseline, preserved: {path}")


def save_baseline(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(value.encode())
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def assert_plain_tree(path: Path, *, optional: bool = False) -> None:
    """Reject links before any reads or copies of the managed tree."""
    if optional and not os.path.lexists(path):
        return
    if is_reparse_or_link(path) or not path.is_dir():
        raise DeployError(f"expected an ordinary directory: {path}")
    pending = [path]
    while pending:
        for child in pending.pop().iterdir():
            if is_reparse_or_link(child):
                raise DeployError(f"unexpected nested link: {child}")
            if child.is_dir():
                pending.append(child)
            elif not child.is_file():
                raise DeployError(f"expected an ordinary file: {child}")


def check_destination(dst: Path) -> None:
    assert_plain_tree(dst, optional=True)
    tmp = dst.with_name(f".{dst.name}.tmp")
    bak = dst.with_name(f".{dst.name}.bak")
    for leftover in (tmp, bak):
        if os.path.lexists(leftover):
            raise DeployError(f"inspect the previous staging or backup before retrying: {leftover}")


def safe_replace_dir(src, dst: Path, expected) -> None:
    """Swap a prepared directory and restore the original if the swap fails."""
    check_destination(dst)
    parent = dst.parent
    tmp = parent / f".{dst.name}.tmp"
    bak = parent / f".{dst.name}.bak"
    parent.mkdir(parents=True, exist_ok=True)
    tmp.mkdir()
    moved_original = False
    try:
        for name, data in src.items():
            file = tmp / name
            file.parent.mkdir(parents=True, exist_ok=True)
            with file.open("xb") as f:
                f.write(data)
        if local_tree(tmp) != src:
            raise DeployError(f"staging mismatch: {tmp}")
        if dst.exists():
            assert_plain_tree(dst)
            dst.rename(bak)
            moved_original = True
            if local_tree(bak) != expected:
                raise DeployError(f"local edit during sync: {dst}")
        elif expected:
            raise DeployError(f"destination disappeared: {dst}")
        tmp.rename(dst)
    except Exception:
        if moved_original and not os.path.lexists(dst):
            bak.rename(dst)
        raise
    else:
        if moved_original:
            shutil.rmtree(bak)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)


def resolve_targets(explicit: list[Path] | None, check: bool = False) -> tuple[list[Path], list[Path]]:
    if explicit is not None:
        found = [p for p in explicit if p.is_dir()]
        missing = [p for p in explicit if not p.is_dir()]
        return found, missing
    found = [p for p in PRIMARY_TARGETS if os.path.lexists(p)]
    for opt in OPTIONAL_TARGETS:
        if os.path.lexists(opt) and opt not in found:
            found.append(opt)
    return found, []


def validate_sources(trees) -> None:
    for name, tree in trees.items():
        entry = REPO_SKILLS / name / "SKILL.md"
        text = normalized(tree.get("SKILL.md", b"")).decode("utf-8")
        header = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
        if not header or re.findall(r"^name:[ \t]*(.*?)[ \t]*$", header[1], re.M) != [name]:
            raise DeployError(f"invalid source {entry}: expected frontmatter name {name!r}")


def plan_destinations(
    active: list[Path], names: tuple[str, ...]
) -> tuple[dict[Path, str], dict[Path, Path]]:
    """Allow links only to an ordinary copy of the same skill in the selected roots."""
    roots: dict[Path, Path] = {}
    for root in active:
        present = os.path.lexists(root)
        if present and not root.is_dir():
            raise DeployError(f"expected a skill root directory: {root}")
        roots[Path(os.path.abspath(root))] = root.resolve(strict=present)
    # A link in a parent directory redirects writes just like a linked root.
    physical_roots = {path for full, path in roots.items() if full == path and not is_reparse_or_link(full)}
    if not set(roots.values()) <= physical_roots:
        raise DeployError("a skill root links to a directory outside the selected physical roots")
    source_root = REPO_SKILLS.resolve()
    ordinary: dict[Path, str] = {}
    aliases: dict[Path, Path] = {
        full: real for full, real in roots.items() if full != real
    }
    skill_links: dict[Path, str] = {}
    for root in sorted(physical_roots):
        for other in physical_roots - {root}:
            if any(other.is_relative_to(root / label) for name in (*SKILLS, *RETIRED_SKILLS)
                   for label in (name, f".{name}.tmp", f".{name}.bak")):
                raise DeployError(f"selected root is inside another root's managed path: {other}")
        for name in names:
            dst = root / name
            if dst.is_relative_to(source_root) or source_root.is_relative_to(dst):
                raise DeployError(f"target overlaps the source: {dst}")
            if is_reparse_or_link(dst):
                skill_links[dst] = name
            else:
                check_destination(dst)
                ordinary[dst] = name
    for dst, name in skill_links.items():
        actual = dst.resolve(strict=True)
        if ordinary.get(actual) != name:
            raise DeployError(f"target link does not point to a selected physical copy of {name}: {dst} -> {actual}")
        for suffix in ("tmp", "bak"):
            if os.path.lexists(dst.with_name(f".{name}.{suffix}")):
                raise DeployError(f"previous staging or backup exists beside link: {dst}")
        aliases[dst] = actual
    return ordinary, aliases


def deploy(
    targets: list[Path] | None = None,
    check: bool = False,
    *,
    skills: list[str] | None = None,
    verbose: bool = False,
    drift_code: int = 1,
    recheck: bool = False,
    base: str | None = None,
    revision: str = "HEAD",
) -> int:
    names = tuple(dict.fromkeys(skills)) if skills is not None else SKILLS
    if not names or not set(names) <= set(SKILLS):
        print("ERROR: empty selection or unknown managed skill")
        return 1
    try:
        sources = snapshot(names) if revision == "HEAD" else snapshot(names, revision)
        validate_sources(sources)
        previous = snapshot(names, base) if base else {}
        active, missing = resolve_targets(targets, check=check)
        if missing:
            raise DeployError("target directory does not exist: " + ", ".join(map(str, missing)))
        if not active:
            raise DeployError("no active target skill directories found")
        destinations, aliases = plan_destinations(active, names)
        changes = {}
        conflicts = []
        retired = []
        for dst, name in destinations.items():
            local = local_tree(dst)
            diff = drift(sources[name], local)
            marker = dst.with_name(f".{name}.sync.sha256")
            baseline = read_baseline(marker)
            allowed = baseline
            if not allowed and name in previous:
                allowed = fingerprint(previous[name])
            if diff and (local or baseline) and fingerprint(local) != allowed:
                conflicts.append(dst)
            changes[dst] = (diff, local, marker, baseline)
        if skills is None:
            for root in sorted({p.resolve() for p in active}):
                for name in RETIRED_SKILLS:
                    for p in (root / name, root / f".{name}.bak", root / f".{name}.tmp"):
                        if os.path.lexists(p):
                            if is_reparse_or_link(p) or not p.is_dir() or any(p.iterdir()):
                                conflicts.append(p)
                            else:
                                retired.append(p)
        reports = 0

        def report(message: str, details: tuple[str, ...] | list[str] = ()) -> None:
            nonlocal reports
            if verbose or reports < SUMMARY_LIMIT:
                print(message)
            if verbose and details:
                print("\n".join(f"  {line}" for line in details))
            reports += 1

        if len(aliases) > 1 and not verbose:
            report(f"{len(aliases)} shared paths counted once. Use --verbose for mappings.")
        else:
            for alias, actual in aliases.items():
                report(f"{alias}: shares {actual}")
        for p in conflicts:
            print(f"CONFLICT: local or unverified content preserved: {p}")
        for dst, (diff, local, marker, baseline) in changes.items():
            if diff:
                counts = [sum(line.startswith(marker) for line in diff) for marker in ("+", "~", "-")]
                report(f"{dst}: {len(diff)} change(s) (+{counts[0]} ~{counts[1]} -{counts[2]})", diff)
            if check or dst in conflicts:
                continue
            src = sources[destinations[dst]]
            if diff:
                safe_replace_dir(src, dst, local)
            stamp = fingerprint(src)
            if stamp != baseline:
                save_baseline(marker, stamp)
        for p in retired:
            report(f"{p}: retired (empty directory)")
            if not check:
                p.rmdir()
    except (OSError, UnicodeError, RuntimeError, tarfile.TarError) as exc:
        print(f"ERROR: {exc}")
        return 1
    if not verbose and reports > SUMMARY_LIMIT:
        print(f"{reports - SUMMARY_LIMIT} more entries. Use --verbose for all details.")
    if conflicts:
        return 1
    pending = any(row[0] for row in changes.values()) or retired
    if not pending:
        scope = " (" + ", ".join(names) + ")" if skills else ""
        print(f"all {len(active)} active target(s) match the repository{scope}: " + ", ".join(str(p) for p in active))
    if recheck and not check:
        # A default client may disappear between the write and the readback.
        print("Rechecking deployed skills...")
        return deploy(active, check=True, skills=skills, verbose=verbose, revision=revision)
    return drift_code if check and pending else 0


def deploy_global(
    check: bool = False,
    *,
    revision: str = "HEAD",
    items: list[str] | None = None,
    base: str | None = None,
) -> int:
    install_script = REPO_ROOT / "scripts" / "install.py"
    if not install_script.is_file():
        print(f"ERROR: missing global installer: {install_script}")
        return 1
    spec = importlib.util.spec_from_file_location("install_mod", install_script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.run_install(check=check, revision=revision, items=items, base=base, repo=REPO_ROOT)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("--check", action="store_true", help="report drift only; exit 1 when any target differs")
    ap.add_argument("--target", action="append", type=Path, help="explicit target skill root(s) (implies --skills-only)")
    ap.add_argument("--skill", action="append", choices=SKILLS, help="sync only the selected skill(s); repeatable")
    ap.add_argument("--global-item", action="append", help="sync only selected global group(s) or repo-relative path(s); repeatable")
    ap.add_argument("--revision", default="HEAD", help="use the same approved commit ID for preview and deployment")
    ap.add_argument("--base", help="previously verified full commit for clients without a sync baseline")
    ap.add_argument("--verbose", action="store_true", help="list individual skill file differences")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--skills-only", action="store_true", help=f"sync only the {len(SKILLS)} managed skill folders")
    mode.add_argument("--global-only", action="store_true", help="sync only global AGENTS.md, hooks, rules, and subagents")
    args = ap.parse_args()
    if args.global_only and (args.target or args.skill):
        ap.error("--target and --skill cannot be combined with --global-only")
    if args.global_item and (args.skills_only or args.target):
        ap.error("--global-item cannot be combined with --skills-only or --target")

    run_skills = (not args.global_only) and (
        args.skills_only or bool(args.target) or bool(args.skill) or not args.global_item
    )
    run_global = (not args.skills_only) and (not args.target) and (
        args.global_only or bool(args.global_item) or not args.skill
    )

    try:
        rev = resolve_revision(args.revision)
    except DeployError as exc:
        print(f"ERROR: {exc}")
        return 1

    rc = 0
    if run_skills:
        targets = args.target
        if run_global and not args.check:
            # Keep the original clients even if a directory vanishes during global installation.
            targets, _ = resolve_targets(None)
        rc |= deploy(targets, check=args.check, skills=args.skill, verbose=args.verbose,
                     recheck=True, base=args.base, revision=rev)
        if rc and not args.check:
            return 1
    if run_global:
        rc |= deploy_global(check=args.check, revision=rev, items=args.global_item, base=args.base)
        if not args.check and not rc:
            rc |= deploy_global(check=True, revision=rev, items=args.global_item, base=args.base)
            if run_skills and not rc:
                # The first readback gates global writes. Catch later edits without writing again.
                print("Rechecking skills after global installation...")
                rc |= deploy(targets, check=True, skills=args.skill, verbose=args.verbose, revision=rev)
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
