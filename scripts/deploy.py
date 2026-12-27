"""Sync committed 0-* / me-* skills and global agent config into local client directories.

By default, syncs:
1. Managed skill folders (existing skill roots and shared junctions), preserving unmanaged skills.
2. Codex subagent roles (agents/*.toml).
3. Enabled global AGENTS.md files (preserving missing or blank files).
   Use --global-item agents-md to explicitly enable global/AGENTS.md on clients without blank opt-out.
"""
import argparse
from functools import cache
import hashlib
import io
import os
from pathlib import Path
import posixpath
import re
import runpy
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile

REPO_ROOT = Path(__file__).resolve().parents[1]
REPO_SKILLS = REPO_ROOT / "skills"
CATALOG = runpy.run_path(str(Path(__file__).with_name("skill_catalog.py")))
CHECK_LINKS = runpy.run_path(str(REPO_SKILLS / "me-docs" / "scripts" / "check_links.py"))
SKILLS = CATALOG["SKILLS"]
HOME = Path.home()
CODEX = HOME / ".codex"
AGY = HOME / ".gemini" / "config"
CC_SKILLS = Path(r"D:\DATA\cc switch\skills")
CODEX_SKILLS = CODEX / "skills"
PRIMARY_TARGETS = [CC_SKILLS, CODEX_SKILLS, AGY / "skills"]
GLOBAL_PATHS = ("global", "agents")
GLOBAL_GROUPS = ("agents-md", "roles")
SUMMARY_LIMIT = 20


class DeployError(RuntimeError):
    """A deployment or global installation precondition failed."""


def is_reparse_or_link(p: Path) -> bool:
    if p.is_symlink():
        return True
    try:
        st = os.lstat(p)
    except OSError:
        return False
    return bool(st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def normalized(data: bytes) -> bytes:
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def digest(data: bytes) -> str:
    return hashlib.sha256(normalized(data)).hexdigest()


def baseline_path(dst: Path) -> Path:
    return dst.with_name(f".{dst.name}.sync.sha256")


def read_baseline(path: Path) -> str | None:
    if not os.path.lexists(path):
        return None
    if not is_reparse_or_link(path) and path.is_file() and path.stat().st_size == 64:
        data = path.read_bytes()
        if re.fullmatch(b"[0-9a-f]{64}", data):
            return data.decode()
    raise DeployError(f"invalid sync baseline, preserved: {path}")


def write_atomic(dst: Path, data: bytes) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dst.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        tmp.replace(dst)
    finally:
        tmp.unlink(missing_ok=True)


def save_baseline(path: Path, value: str) -> None:
    write_atomic(path, value.encode())


def resolve_revision(revision: str = "HEAD", repo: Path | None = None) -> str:
    repo = REPO_ROOT if repo is None else repo
    if revision != "HEAD" and not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise DeployError("expected HEAD or a full commit ID")
    proc = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--verify", f"{revision}^{{commit}}"],
        capture_output=True, text=True,
    )
    sha = proc.stdout.strip()
    if proc.returncode or not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise DeployError(f"cannot resolve commit {revision} in {repo}")
    return sha


def committed_files(repo: Path, revision: str, paths):
    """Yield validated ordinary files from one Git tree, never the index or worktree."""
    if revision != "HEAD" and not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise DeployError("expected a full commit ID")
    proc = subprocess.run(
        ["git", "-C", str(repo), "archive", "--format=tar", revision, "--", *paths],
        capture_output=True,
    )
    if proc.returncode:
        raise DeployError(f"cannot read committed files at {revision}")
    with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as archive:
        for item in archive:
            if item.isdir():
                continue
            parts = item.name.split("/")
            if (not item.isfile()
                    or any(x in ("", ".", "..") or "\\" in x or ":" in x for x in parts)):
                raise DeployError(f"invalid archive entry: {item.name}")
            extracted = archive.extractfile(item)
            if extracted is None:
                raise DeployError(f"cannot read archive entry: {item.name}")
            yield item.name, extracted.read()


def _managed_group(rel: str) -> str | None:
    if rel == "global/AGENTS.md":
        return "agents-md"
    if rel.startswith("agents/") and rel.endswith(".toml") and "/" not in rel[len("agents/"):]:
        return "roles"
    return None


def snapshot_global(revision: str = "HEAD", repo: Path | None = None) -> dict[str, bytes]:
    repo = REPO_ROOT if repo is None else repo
    return {name: data for name, data in committed_files(repo, revision, GLOBAL_PATHS)
            if _managed_group(name) is not None}


def select_entries(
    files: dict[str, bytes],
    items: list[str] | None,
    codex_dir: Path,
    agy_dir: Path,
) -> list[tuple[str, Path]]:
    if items is None:
        selected_rels = sorted(files.keys())
    else:
        normalized_items = [item.replace("\\", "/") for item in dict.fromkeys(items)]
        if not normalized_items:
            raise DeployError("empty global item selection")
        valid_groups = set(GLOBAL_GROUPS)
        unknown = [item for item in normalized_items if item not in valid_groups and item not in files]
        if unknown:
            raise DeployError("unknown global item(s): " + ", ".join(unknown))
        selected_set = set(normalized_items)
        selected_rels = [
            rel for rel in sorted(files)
            if rel in selected_set or _managed_group(rel) in selected_set
        ]
    entries = []
    for rel in selected_rels:
        if rel == "global/AGENTS.md":
            entries.extend((rel, folder / "AGENTS.md") for folder in (codex_dir, agy_dir))
        else:
            entries.append((rel, codex_dir / rel))
    return entries


def global_file_stamps(rel: str, local: bytes | None) -> set[str]:
    """Match existing source and baseline hashes without rewriting a client's final newline."""
    if local is None:
        return set()
    stamps = {digest(local)}
    if rel == "global/AGENTS.md":
        text = normalized(local)
        if not text.endswith((b"\n", b"\r")):
            stamps.add(digest(local + b"\n"))
        elif text.endswith(b"\n") and not text.endswith(b"\n\n"):
            stamps.add(hashlib.sha256(text[:-1]).hexdigest())
    return stamps


def deploy_global(
    codex_dir: Path = CODEX,
    agy_dir: Path = AGY,
    *,
    check: bool = False,
    revision: str = "HEAD",
    items: list[str] | None = None,
    base: str | None = None,
    repo: Path | None = None,
    pending_ok: bool = False,
    read_global=None,
) -> int:
    repo = REPO_ROOT if repo is None else repo
    read_global = read_global or snapshot_global
    try:
        files = read_global(revision, repo)
        previous = read_global(base, repo) if base else {}
        entries = select_entries(files, items, codex_dir, agy_dir)
    except (OSError, RuntimeError, tarfile.TarError) as exc:
        print(f"ERROR: {exc}")
        return 1

    dirty = False
    conflict = False
    for rel, dst in entries:
        src_bytes = files[rel]
        src_stamp = digest(src_bytes)
        marker = baseline_path(dst)
        try:
            if os.path.lexists(dst) and (is_reparse_or_link(dst) or not dst.is_file()):
                raise DeployError(f"expected an ordinary file: {dst}")
            local = dst.read_bytes() if dst.is_file() else None
            if rel == "global/AGENTS.md":
                if local is None and items is None:
                    print(f"SKIP: not enabled: {dst}")
                    continue
                if local is not None and not local.removeprefix(b"\xef\xbb\xbf").strip():
                    print(f"SKIP: blank opt-out: {dst}")
                    continue
            local_stamps = global_file_stamps(rel, local)
            baseline = read_baseline(marker)
        except (OSError, RuntimeError) as exc:
            print(f"ERROR: {exc}")
            return 1

        allowed = baseline
        if not allowed and rel in previous:
            allowed = digest(previous[rel])

        if src_stamp not in local_stamps:
            if (local is not None or baseline) and allowed not in local_stamps:
                conflict = True
                print(f"CONFLICT: local or unverified content preserved: {dst}")
                continue
            dirty = True
            print(f"~ {dst}")
            if not check:
                write_atomic(dst, src_bytes)
                save_baseline(marker, src_stamp)
        else:
            if check and rel == "global/AGENTS.md":
                status = "managed" if baseline == src_stamp else "matches, baseline pending"
                print(f"OK: {status}: {dst}")
            if not check and baseline != src_stamp:
                save_baseline(marker, src_stamp)

    if conflict:
        return 1
    if not dirty:
        print("local install matches the repository")
    return int(dirty and check and not pending_ok)


def snapshot(names, revision="HEAD"):
    trees = {n: {} for n in names}
    paths = [f"skills/{name}" for name in trees]
    for path, data in committed_files(REPO_ROOT, revision, paths):
        parts = path.split("/", 2)
        if len(parts) != 3 or parts[0] != "skills" or parts[1] not in trees:
            raise DeployError(f"invalid skill entry: {path}")
        trees[parts[1]][parts[2]] = data
    return trees


def local_tree(root, *, include_cache=False):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in assert_plain_tree(root, optional=True)
            if include_cache or not (p.suffix == ".pyc" and p.parent.name == "__pycache__")}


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


def assert_plain_tree(path: Path, *, optional: bool = False) -> list[Path]:
    """Return ordinary files only after checking the entire tree for links."""
    if optional and not os.path.lexists(path):
        return []
    if is_reparse_or_link(path) or not path.is_dir():
        raise DeployError(f"expected an ordinary directory: {path}")
    pending = [path]
    files = []
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                info = entry.stat(follow_symlinks=False)
                if info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    raise DeployError(f"unexpected nested link: {entry.path}")
                if stat.S_ISDIR(info.st_mode):
                    pending.append(Path(entry.path))
                elif stat.S_ISREG(info.st_mode):
                    files.append(Path(entry.path))
                else:
                    raise DeployError(f"expected an ordinary file: {entry.path}")
    return files


def check_destination(dst: Path) -> None:
    assert_plain_tree(dst, optional=True)
    for suffix in ("tmp", "bak"):
        leftover = dst.with_name(f".{dst.name}.{suffix}")
        if os.path.lexists(leftover):
            raise DeployError(f"inspect the previous staging or backup before retrying: {leftover}")


def safe_replace_dir(src, dst: Path, expected) -> None:
    """Swap in a prepared tree or retire it (src=None), restoring the original on mismatch."""
    check_destination(dst)
    parent = dst.parent
    tmp = parent / f".{dst.name}.tmp"
    bak = parent / f".{dst.name}.bak"
    parent.mkdir(parents=True, exist_ok=True)
    if src is not None:
        tmp.mkdir()
    moved_original = False
    try:
        if src is not None:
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
            if local_tree(bak, include_cache=src is None) != expected:
                raise DeployError(f"local edit during sync: {dst}")
        elif expected:
            raise DeployError(f"destination disappeared: {dst}")
        if src is not None:
            tmp.rename(dst)
    except Exception:
        if moved_original and not os.path.lexists(dst):
            bak.rename(dst)
        raise
    else:
        if moved_original:
            shutil.rmtree(bak)
    finally:
        if src is not None and tmp.exists():
            shutil.rmtree(tmp)


def resolve_targets(explicit: list[Path] | None) -> tuple[list[Path], list[Path]]:
    if explicit is not None:
        return [p for p in explicit if p.is_dir()], [p for p in explicit if not p.is_dir()]
    return [p for p in PRIMARY_TARGETS if os.path.lexists(p)], []


def validate_sources(trees) -> None:
    for name, tree in trees.items():
        entry = REPO_SKILLS / name / "SKILL.md"
        text = normalized(tree.get("SKILL.md", b"")).decode("utf-8")
        header = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
        if not header or re.findall(r"^name:[ \t]*(.*?)[ \t]*$", header[1], re.M) != [name]:
            raise DeployError(f"invalid source {entry}: expected frontmatter name {name!r}")


def collect_cross_skill_deps(sources: dict[str, dict[str, bytes]]) -> list[tuple[str, str, int, str, str, str]]:
    """Extract cross-skill references from the selected revision or installed Markdown."""
    deps: list[tuple[str, str, int, str, str, str]] = []
    prose_lines = CHECK_LINKS["prose_lines"]
    find_links = CHECK_LINKS["find_links"]
    parse_local_target = CHECK_LINKS["parse_local_target"]
    for name, tree in sorted(sources.items()):
        for rel, data in sorted(tree.items()):
            if b"[" not in data or Path(rel).suffix.lower() not in {".md", ".markdown"}:
                continue
            text = data.decode("utf-8-sig")
            # Leaving a skill requires "..". Keep encoded, escaped and tab-separated
            # targets for the parser, including Markdown reference definitions.
            if not any(token in text for token in ("..", "%", "&", "\\", "\t")):
                continue
            if "](" not in text and "]:" not in text:
                continue
            lines = prose_lines(text)
            src_dir = posixpath.dirname(f"{name}/{rel}")
            for line_no, raw_target, reason in find_links(lines):
                if reason:
                    continue
                status, path_str, fragment, _ = parse_local_target(raw_target)
                if status != "local" or not path_str or path_str.startswith("/"):
                    continue
                resolved = posixpath.normpath(posixpath.join(src_dir, path_str))
                if resolved in (".", "..") or resolved.startswith("../"):
                    continue
                parts = resolved.split("/", 1)
                if len(parts) != 2:
                    continue
                dep_skill, dep_rel = parts
                if dep_skill != name and dep_skill in SKILLS and dep_rel:
                    deps.append((name, rel, line_no, dep_skill, dep_rel, fragment))
    return deps


def validate_cross_skill_deps(sources: dict[str, dict[str, bytes]], active: list[Path]) -> None:
    """Check both ends of links affected by this selection, without expanding writes."""
    roots = {root.resolve() for root in active}
    outgoing = collect_cross_skill_deps(sources)
    installed = {}
    for root in sorted(roots):
        # Overlay the selected revision on each client's remaining managed files.
        trees = sources.copy()
        deps = outgoing.copy()
        for name in sorted(set(SKILLS) - sources.keys()):
            folder = (root / name).resolve()
            if folder.parent not in roots or folder.name != name or not folder.is_dir():
                continue
            if folder not in installed:
                tree = {p.relative_to(folder).as_posix():
                        p.read_bytes() if p.suffix.lower() in {".md", ".markdown"} else b""
                        for p in assert_plain_tree(folder)}
                installed[folder] = tree, collect_cross_skill_deps({name: tree})
            trees[name], incoming = installed[folder]
            deps.extend(link for link in incoming if link[3] in sources)

        for name, rel, line, target, path, fragment in deps:
            data = trees.get(target, {}).get(path)
            where = f"{root / name}/{rel}:{line}: {target}/{path}"
            if data is None:
                raise DeployError(
                    f"missing cross-skill dependency for {where} "
                    f"(check --skill {name} and --skill {target} together)"
                )
            if fragment:
                lines = CHECK_LINKS["prose_lines"](data.decode("utf-8-sig"))
                if fragment not in CHECK_LINKS["anchors"](lines):
                    raise DeployError(f"incompatible cross-skill anchor for {where}#{fragment}")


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
    physical_roots = {path for full, path in roots.items() if full == path and not is_reparse_or_link(full)}
    if not set(roots.values()) <= physical_roots:
        raise DeployError("a skill root links to a directory outside the selected physical roots")
    source_root = REPO_SKILLS.resolve()
    ordinary: dict[Path, str] = {}
    aliases: dict[Path, Path] = {full: real for full, real in roots.items() if full != real}
    skill_links: dict[Path, str] = {}
    for root in sorted(physical_roots):
        for other in physical_roots - {root}:
            if any(other.is_relative_to(root / label) for name in set(SKILLS).union(names)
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


def plan_skill_layout(
    active: list[Path], names: tuple[str, ...], destinations: dict[Path, str], *, default_targets: bool
) -> dict[Path, Path]:
    """Keep one physical skill root per client, including unselected installations."""
    new_links = {}
    for root in sorted({client.resolve() for client in active}):
        parents = set()
        for name in SKILLS:
            dst = root / name
            if os.path.lexists(dst):
                actual = dst.resolve(strict=True)
                if actual.name != name or not actual.is_dir():
                    raise DeployError(f"inconsistent skill mapping: {dst} -> {actual}")
                parents.add(actual.parent)
            elif os.path.lexists(baseline_path(dst)):
                parents.add(root)
        for name in names:
            dst = root / name
            if dst not in destinations or os.path.lexists(dst):
                continue
            shared = CC_SKILLS / name
            if (default_targets and root == CODEX_SKILLS and shared in destinations
                    and root != CC_SKILLS and parents <= {CC_SKILLS}):
                new_links[dst] = shared
                del destinations[dst]
                parents.add(CC_SKILLS)
            else:
                parents.add(root)
        if len(parents) > 1:
            raise DeployError(f"mixed physical skill roots for {root}: {sorted(map(str, parents))}")
    return new_links


def retire_skills(targets, names, *, check, revision, base, pending_ok=False, read_skills=None) -> int:
    """Remove only explicitly selected, unchanged installations of deleted skills."""
    names = tuple(dict.fromkeys(names))
    try:
        if not base or not re.fullmatch(r"[0-9a-f]{40}", base):
            raise DeployError("retirement requires a full --base commit ID")
        if not names or any(not CATALOG["NAME"].fullmatch(n) or n in SKILLS for n in names):
            raise DeployError("expected retired skill names outside the current catalog")
        old = (read_skills or snapshot)(names, base)
        validate_sources(old)
        remaining = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "ls-tree", "--name-only", revision, "--",
             *(f"skills/{n}" for n in names)])
        if remaining:
            raise DeployError("skill still present in the selected revision")
        active, missing = resolve_targets(targets)
        if missing or not active:
            raise DeployError("missing retirement target")
        copies, links = plan_destinations(active, names)
        for link, target in links.items():
            if target not in copies or not link.is_symlink() or os.path.lexists(baseline_path(link)):
                raise DeployError(f"unverified link preserved: {link}")
            print(f"- {link} -> {target}")
        removals = {}
        for dst, name in copies.items():
            marker = baseline_path(dst)
            baseline = read_baseline(marker)
            if not dst.exists() and baseline is None:
                continue
            local = local_tree(dst, include_cache=True)
            if baseline != fingerprint(old[name]) or drift(old[name], local):
                raise DeployError(f"CONFLICT: local or unverified content preserved: {dst}")
            removals[dst] = local
            print(f"- {dst} and {marker.name}")
        if not links and not removals:
            print("already retired: " + ", ".join(names))
            return 0
        if check:
            return int(not pending_ok)
        for link, target in links.items():
            if not link.is_symlink() or link.resolve(strict=True) != target:
                raise DeployError(f"link changed during retirement: {link}")
            link.unlink()
        for dst, local in removals.items():
            safe_replace_dir(None, dst, local)
            baseline_path(dst).unlink()
    except (OSError, RuntimeError, subprocess.CalledProcessError, tarfile.TarError) as exc:
        print(f"ERROR: {exc}")
        return 1
    return 0


def deploy(
    targets: list[Path] | None = None,
    check: bool = False,
    *,
    skills: list[str] | None = None,
    verbose: bool = False,
    base: str | None = None,
    revision: str = "HEAD",
    pending_ok: bool = False,
    read_skills=None,
) -> int:
    names = tuple(dict.fromkeys(skills)) if skills is not None else SKILLS
    read_skills = read_skills or snapshot
    if not names or not set(names) <= set(SKILLS):
        print("ERROR: empty selection or unknown managed skill")
        return 1
    try:
        sources = read_skills(names, revision)
        validate_sources(sources)
        previous = read_skills(names, base) if base else {}
        active, missing = resolve_targets(targets)
        if missing:
            raise DeployError("target directory does not exist: " + ", ".join(map(str, missing)))
        if not active:
            raise DeployError("no active target skill directories found")
        destinations, aliases = plan_destinations(active, names)
        new_links = plan_skill_layout(active, names, destinations, default_targets=targets is None)
        validate_cross_skill_deps(sources, active)
        changes = {}
        conflicts = []
        for dst, name in destinations.items():
            local = local_tree(dst)
            diff = drift(sources[name], local)
            marker = baseline_path(dst)
            baseline = read_baseline(marker)
            allowed = baseline
            if not allowed and name in previous:
                allowed = fingerprint(previous[name])
            if diff and (local or baseline) and fingerprint(local) != allowed:
                conflicts.append(dst)
            changes[dst] = (diff, local, marker, baseline)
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
        for link, shared in new_links.items():
            if shared not in conflicts:
                report(f"+ {link}: link to {shared}")
        for dst, (diff, local, marker, baseline) in changes.items():
            if diff:
                counts = [sum(line.startswith(m) for line in diff) for m in ("+", "~", "-")]
                report(f"{dst}: {len(diff)} change(s) (+{counts[0]} ~{counts[1]} -{counts[2]})", diff)
            if check or dst in conflicts:
                continue
            src = sources[destinations[dst]]
            if diff:
                safe_replace_dir(src, dst, local)
            stamp = fingerprint(src)
            if stamp != baseline:
                save_baseline(marker, stamp)
        if not check and not conflicts:
            for link, shared in new_links.items():
                if os.path.lexists(baseline_path(link)) or drift(sources[link.name], local_tree(shared)):
                    raise DeployError(f"shared skill changed during sync: {link} -> {shared}")
                link.symlink_to(shared, target_is_directory=True)
    except (OSError, UnicodeError, RuntimeError, tarfile.TarError) as exc:
        print(f"ERROR: {exc}")
        return 1
    if not verbose and reports > SUMMARY_LIMIT:
        print(f"{reports - SUMMARY_LIMIT} more entries. Use --verbose for all details.")
    if conflicts:
        return 1
    pending = bool(new_links) or any(row[0] for row in changes.values())
    if not pending:
        scope = " (" + ", ".join(names) + ")" if skills else ""
        print(f"all {len(active)} active target(s) match the repository{scope}: " + ", ".join(str(p) for p in active))
    return int(check and pending and not pending_ok)


def verify_revision(rev: str) -> None:
    """Run the trusted commit's own gate without using the current worktree or index."""
    with tempfile.TemporaryDirectory(prefix="verify-0-") as folder:
        env = {**os.environ, "TEMP": folder, "TMP": folder, "TMPDIR": folder, "DEV_TEMP": folder}
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"):
            env.pop(key, None)
        root = Path(folder) / "source"
        # Borrow Git objects only for this temporary checkout. Its index and files are independent.
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout",
                        "-c", "core.fsmonitor=false", "--", str(REPO_ROOT), str(root)],
                       env=env, check=True)
        subprocess.run(["git", "switch", "-q", "--detach", rev], cwd=root, env=env, check=True)
        subprocess.run([sys.executable, "-B", "scripts/verify.py"], cwd=root, env=env, check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("--check", action="store_true", help="report drift only; exit 1 when any target differs")
    ap.add_argument("--target", action="append", type=Path, help="explicit target skill root(s) (implies --skills-only)")
    ap.add_argument("--skill", action="append", choices=SKILLS, help="sync only the selected skill(s); repeatable")
    ap.add_argument("--retire-skill", action="append", help="remove an unchanged skill deleted since --base; repeatable")
    ap.add_argument("--global-item", action="append", help="sync only selected global group(s) or repo-relative path(s); repeatable")
    ap.add_argument("--revision", default="HEAD", help="use the same approved commit ID for preview and deployment")
    ap.add_argument("--base", help="previous full commit for baseline recovery or explicit skill retirement")
    ap.add_argument("--verbose", action="store_true", help="list individual skill file differences")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--skills-only", action="store_true", help=f"sync only the {len(SKILLS)} managed skill folders")
    mode.add_argument("--global-only", action="store_true", help="sync only Codex roles and enabled AGENTS.md")
    args = ap.parse_args()
    if args.global_only and (args.target or args.skill or args.retire_skill):
        ap.error("skill options cannot be combined with --global-only")
    if args.retire_skill and args.skill:
        ap.error("--retire-skill cannot be combined with --skill")
    if args.global_item and (args.skills_only or args.target):
        ap.error("--global-item cannot be combined with --skills-only or --target")

    run_skills = (not args.global_only) and not args.retire_skill and (
        args.skills_only or bool(args.target) or bool(args.skill) or not args.global_item
    )
    run_global = (not args.skills_only) and (not args.target) and (
        args.global_only or bool(args.global_item) or not (args.skill or args.retire_skill)
    )

    # Share only immutable Git input within this invocation. Every pass rereads clients.
    read_skills, read_global = cache(snapshot), cache(snapshot_global)
    try:
        rev = resolve_revision(args.revision)
        if args.base == "HEAD" and not args.retire_skill:
            args.base = resolve_revision("HEAD")
        if run_skills and args.global_item:
            # Validate the whole selection before changing any skill.
            select_entries(read_global(rev, REPO_ROOT), args.global_item, CODEX, AGY)
    except (OSError, RuntimeError, tarfile.TarError) as exc:
        print(f"ERROR: {exc}")
        return 1

    def sync(*, check: bool, pending_ok: bool = False) -> int:
        options = dict(check=check, revision=rev, base=args.base, pending_ok=pending_ok)
        rc = 0
        if run_skills:
            rc |= deploy(args.target, skills=args.skill, verbose=args.verbose or pending_ok, read_skills=read_skills, **options)
        if run_global and (not rc or check):
            rc |= deploy_global(items=args.global_item, read_global=read_global, **options)
        if args.retire_skill and (not rc or check):
            rc |= retire_skills(args.target, args.retire_skill, read_skills=read_skills, **options)
        return rc

    if args.check:
        return sync(check=True)
    if args.revision != rev:
        print("ERROR: writing requires --revision with the full approved commit ID")
        return 1
    try:
        verify_revision(rev)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: verification failed for {rev}: {exc}")
        return 1
    print(f"Verified {rev} with scripts/verify.py")
    # Preview the entire selection at the pinned revision before the first target write.
    if sync(check=True, pending_ok=True):
        return 1
    if sync(check=False):
        return 1
    return sync(check=True)


if __name__ == "__main__":
    sys.exit(main())
