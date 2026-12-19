"""Install the global rules, Codex agent roles and the Git guard hook on this machine.

Sync global instructions and Git guards to Codex and Antigravity from one immutable Git commit.
Codex also receives agent roles and command rules. Personal config.toml is never modified.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile

REPO = Path(__file__).resolve().parents[1]
HOME = Path.home()
CODEX = HOME / ".codex"
AGY = HOME / ".gemini" / "config"
GUARD = "git_guard.py"
GLOBAL_PATHS = ("global/AGENTS.md", "agents", f"hooks/{GUARD}", "rules/default.rules")
GLOBAL_GROUPS = ("agents-md", "roles", "git-guard", "rules")


class InstallError(RuntimeError):
    """A global installation precondition failed."""


def is_reparse_or_link(p: Path) -> bool:
    if p.is_symlink():
        return True
    try:
        st = os.lstat(p)
    except OSError:
        return False
    return bool(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def normalized(data: bytes) -> bytes:
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def digest(data: bytes) -> str:
    return hashlib.sha256(normalized(data)).hexdigest()


def norm(p: Path) -> bytes:
    return normalized(p.read_bytes()) if p.exists() else b""


def baseline_path(dst: Path) -> Path:
    return dst.with_name(f".{dst.name}.sync.sha256")


def read_baseline(path: Path) -> str | None:
    if not os.path.lexists(path):
        return None
    if not is_reparse_or_link(path) and path.is_file() and path.stat().st_size == 64:
        data = path.read_bytes()
        if re.fullmatch(b"[0-9a-f]{64}", data):
            return data.decode()
    raise InstallError(f"invalid sync baseline, preserved: {path}")


def save_baseline(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(value.encode())
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def write_atomic(dst: Path, data: bytes) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dst.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        tmp.replace(dst)
    finally:
        tmp.unlink(missing_ok=True)


def backup_once(path: Path) -> None:
    if path.is_file():
        bak = path.parent / (path.name + ".bak")
        if not bak.exists():
            shutil.copyfile(path, bak)


def resolve_revision(revision: str = "HEAD", repo: Path = REPO) -> str:
    if revision == "HEAD":
        proc = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--verify", "HEAD^{commit}"],
            capture_output=True,
            text=True,
        )
        sha = proc.stdout.strip()
        if proc.returncode or not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise InstallError(f"cannot resolve HEAD commit in {repo}")
        return sha
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise InstallError("expected a full commit ID")
    return revision


def _managed_group(rel: str) -> str | None:
    if rel == "global/AGENTS.md":
        return "agents-md"
    if rel.startswith("agents/") and rel.endswith(".toml") and "/" not in rel[len("agents/"):]:
        return "roles"
    if rel == f"hooks/{GUARD}":
        return "git-guard"
    if rel == "rules/default.rules":
        return "rules"
    return None


def snapshot_global(revision: str = "HEAD", repo: Path = REPO) -> dict[str, bytes]:
    """Read only tracked global config files from one immutable Git tree."""
    if revision != "HEAD" and not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise InstallError("expected a full commit ID")
    proc = subprocess.run(
        ["git", "-C", str(repo), "archive", "--format=tar", revision, "--", *GLOBAL_PATHS],
        capture_output=True,
    )
    if proc.returncode:
        raise InstallError(f"cannot read committed global config at {revision}")
    files: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(proc.stdout), mode="r:") as archive:
        for item in archive:
            if item.isdir():
                continue
            parts = item.name.split("/")
            if (not item.isfile()
                    or any(x in ("", ".", "..") or "\\" in x or ":" in x for x in parts)):
                raise InstallError(f"invalid archive entry: {item.name}")
            if _managed_group(item.name) is None:
                continue
            extracted = archive.extractfile(item)
            if extracted is None:
                raise InstallError(f"cannot read archive entry: {item.name}")
            files[item.name] = extracted.read()
    return files


def copies(codex_dir: Path = CODEX, agy_dir: Path = AGY) -> list[tuple[Path, Path]]:
    global_rules = REPO / "global" / "AGENTS.md"
    pairs = [(global_rules, codex_dir / "AGENTS.md"), (global_rules, agy_dir / "AGENTS.md")]
    pairs += [(p, codex_dir / "agents" / p.name) for p in sorted((REPO / "agents").glob("*.toml"))]
    pairs += [(REPO / "hooks" / GUARD, codex_dir / "hooks" / GUARD), (REPO / "hooks" / GUARD, agy_dir / "hooks" / GUARD)]
    pairs += [(REPO / "rules" / "default.rules", codex_dir / "rules" / "default.rules")]
    return pairs


def _destination_map(rel: str, codex_dir: Path, agy_dir: Path) -> list[Path]:
    if rel == "global/AGENTS.md":
        return [codex_dir / "AGENTS.md", agy_dir / "AGENTS.md"]
    if rel.startswith("agents/"):
        return [codex_dir / "agents" / Path(rel).name]
    if rel == f"hooks/{GUARD}":
        return [codex_dir / "hooks" / GUARD, agy_dir / "hooks" / GUARD]
    if rel == "rules/default.rules":
        return [codex_dir / "rules" / "default.rules"]
    return []


def select_entries(
    files: dict[str, bytes],
    items: list[str] | None,
    codex_dir: Path,
    agy_dir: Path,
) -> tuple[list[tuple[str, Path]], bool]:
    if items is None:
        selected_rels = sorted(files)
        include_hooks = True
    else:
        normalized_items = [item.replace("\\", "/") for item in dict.fromkeys(items)]
        if not normalized_items:
            raise InstallError("empty global item selection")
        valid_groups = set(GLOBAL_GROUPS)
        unknown = [item for item in normalized_items if item not in valid_groups and item not in files]
        if unknown:
            raise InstallError("unknown global item(s): " + ", ".join(unknown))
        selected_set = set(normalized_items)
        selected_rels = [
            rel for rel in sorted(files)
            if rel in selected_set or _managed_group(rel) in selected_set
        ]
        include_hooks = "git-guard" in selected_set or f"hooks/{GUARD}" in selected_set
    entries: list[tuple[str, Path]] = []
    for rel in selected_rels:
        for dst in _destination_map(rel, codex_dir, agy_dir):
            entries.append((rel, dst))
    return entries, include_hooks


def repair_guard(groups: list, group_index: int, hook_index: int, matcher: str, updates: dict) -> None:
    """Move only the guard when its matcher changes, leaving sibling triggers intact."""
    entry = groups[group_index]
    hooks = list(entry["hooks"])
    updated = {**hooks[hook_index], **updates}
    if entry.get("matcher") == matcher:
        hooks[hook_index] = updated
        groups[group_index] = {**entry, "hooks": hooks}
    else:
        hooks.pop(hook_index)
        repaired = {**entry, "matcher": matcher, "hooks": [updated]}
        groups[group_index:group_index + 1] = (
            [{**entry, "hooks": hooks}, repaired] if hooks else [repaired]
        )


def codex_hooks(data: dict, codex_dir: Path = CODEX) -> bool:
    """Update only our command and matcher, preserving custom handler settings."""
    hooks = data.setdefault("hooks", {})
    matcher = "Bash|shell|exec_command|local_shell|exec|code_mode_exec"
    script = codex_dir / "hooks" / GUARD
    commands = {"command": f"python '{script.as_posix()}'", "commandWindows": f'python "{script}"'}
    groups = hooks.setdefault("PreToolUse", [])
    managed = re.compile(rf"""python\s+['"]?(?:[^'"\r\n]*[\\/])?{re.escape(GUARD)}['"]?""", re.I)
    for group_index, group in enumerate(groups):
        for hook_index, handler in enumerate(group.get("hooks", [])):
            if not any(managed.fullmatch(handler.get(key, "")) for key in commands):
                continue
            if group.get("matcher") == matcher and commands.items() <= handler.items():
                return False
            repair_guard(groups, group_index, hook_index, matcher, commands)
            return True
    handler = {"type": "command", **commands, "timeout": 5, "statusMessage": "Git guard"}
    groups.append({"matcher": matcher, "hooks": [handler]})
    return True


def agy_hooks(data: dict, agy_dir: Path = AGY) -> bool:
    script = agy_dir.resolve() / "hooks" / GUARD
    matcher = "run_command"
    handler = {
        "type": "command",
        "command": f'python "{script.as_posix()}" --agy',
        "timeout": 5,
    }
    group = data.get("git-guard")
    if not isinstance(group, dict):
        group = {}
    groups = group.get("PreToolUse")
    groups = list(groups) if isinstance(groups, list) else []
    managed = re.compile(rf"""(?:^|[\s"'\\/]){re.escape(GUARD)}(?=$|[\s"'])""", re.I)
    for group_index, entry in enumerate(groups):
        for hook_index, hook in enumerate(entry.get("hooks", [])):
            command = hook.get("command")
            if not isinstance(command, str) or not managed.search(command):
                continue
            repair_guard(groups, group_index, hook_index, matcher, handler)
            break
        else:
            continue
        break
    else:
        groups.append({"matcher": matcher, "hooks": [handler]})

    if group.get("enabled", True) is True and group.get("PreToolUse") == groups:
        return False
    data["git-guard"] = {**group, "enabled": True, "PreToolUse": groups}
    return True


def run_install(
    codex_dir: Path = CODEX,
    agy_dir: Path = AGY,
    *,
    check: bool = False,
    revision: str = "HEAD",
    items: list[str] | None = None,
    base: str | None = None,
    repo: Path = REPO,
) -> int:
    try:
        files = snapshot_global(revision=revision, repo=repo)
        previous = snapshot_global(revision=base, repo=repo) if base else {}
        entries, include_hooks = select_entries(files, items, codex_dir, agy_dir)
    except (OSError, RuntimeError, tarfile.TarError) as exc:
        print(f"ERROR: {exc}")
        return 1

    dirty = False
    conflicts: list[Path] = []
    for rel, dst in entries:
        src_bytes = files[rel]
        src_stamp = digest(src_bytes)
        marker = baseline_path(dst)
        try:
            if os.path.lexists(dst) and (is_reparse_or_link(dst) or not dst.is_file()):
                raise InstallError(f"expected an ordinary file: {dst}")
            baseline = read_baseline(marker)
        except (OSError, RuntimeError) as exc:
            print(f"ERROR: {exc}")
            return 1

        exists = dst.is_file()
        local_stamp = digest(dst.read_bytes()) if exists else None
        allowed = baseline
        if not allowed and rel in previous:
            allowed = digest(previous[rel])

        if local_stamp != src_stamp:
            if (exists or baseline) and local_stamp != allowed:
                conflicts.append(dst)
                print(f"CONFLICT: local or unverified content preserved: {dst}")
                continue
            dirty = True
            print(f"~ {dst}")
            if not check:
                dst.parent.mkdir(parents=True, exist_ok=True)
                backup_once(dst)
                write_atomic(dst, src_bytes)
                save_baseline(marker, src_stamp)
        elif not check and baseline != src_stamp:
            save_baseline(marker, src_stamp)

    if include_hooks:
        hook_targets = [
            (codex_dir / "hooks.json", lambda d: codex_hooks(d, codex_dir=codex_dir)),
            (agy_dir / "hooks.json", lambda d: agy_hooks(d, agy_dir=agy_dir)),
        ]
        for path, merge in hook_targets:
            if path.parent / "hooks" / GUARD in conflicts:
                continue  # Never register or enable an unverified local guard.
            data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
            if merge(data):
                dirty = True
                print(f"+ updated {path}")
                if not check:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    backup_once(path)
                    write_atomic(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

    if conflicts:
        return 1
    if not dirty:
        print("local install matches the repository")
    return 1 if (dirty and check) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("--check", action="store_true", help="report drift only; exit 1 when anything differs")
    ap.add_argument("--revision", default="HEAD", help="full commit ID to install from (defaults to HEAD)")
    ap.add_argument("--base", help="previously verified full commit for clients without a global file baseline")
    ap.add_argument("--item", action="append", help="sync only selected global group(s) or repo-relative file path(s)")
    args = ap.parse_args()
    try:
        rev = resolve_revision(args.revision)
    except InstallError as exc:
        print(f"ERROR: {exc}")
        return 1
    return run_install(check=args.check, revision=rev, items=args.item, base=args.base)


if __name__ == "__main__":
    sys.exit(main())
