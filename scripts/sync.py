"""One-step Windows sync, read-only health check, rollback, and Git commit-guard installer.

- `python -B scripts/sync.py --check`: silent (exit 0) when local install, state.json ledger,
  and global Git guard match; prints actionable differences and exits 1 otherwise.
- `python -B scripts/sync.py`: runs repository gates, snapshots affected targets under
  ~/.local/share/agent-workstation/0/backups/<id>/ (retaining the latest 10), syncs the 4
  managed skills, syncs Codex roles, installs git-guard.py, configures the global Git 2.56+
  prepare-commit-msg hook, and records baselines in a single state.json ledger (automatically
  retiring legacy scattered .*.sync.sha256 markers).
"""

import argparse
import base64
import hashlib
import json
import os
import re
import runpy
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOG = runpy.run_path(str(Path(__file__).with_name("skill_catalog.py")))
GUARD = runpy.run_path(str(Path(__file__).with_name("guard.py")))
AUDIT = runpy.run_path(str(Path(__file__).with_name("audit_skills.py")))

SKILLS: tuple[str, ...] = CATALOG["SKILLS"]
PRIVATE_PATH = GUARD["private_path"]

HOOK_PREFIX = "hook.delivery-judge."
HOOK_EVENT = "prepare-commit-msg"
DATA_REL = ".local/share/agent-workstation/0"
GUARD_REL = f"{DATA_REL}/bin/git-guard.py"
STATE_REL = f"{DATA_REL}/state.json"
BACKUPS_REL = f"{DATA_REL}/backups"
MAX_BACKUPS = 10
_HEX64 = re.compile(r"[0-9a-f]{64}\Z")
_BACKUP_ID = re.compile(r"\d{8}T\d{6}Z-[0-9a-f]{8}\Z")


class SyncError(RuntimeError):
    """Precondition, baseline conflict, or readback verification failure."""


def is_reparse_or_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        st = os.lstat(path)
    except OSError:
        return False
    return bool(getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def plain_parent(path: Path) -> None:
    parent = path.parent
    if os.path.lexists(parent) and (is_reparse_or_link(parent) or parent.resolve() != parent.absolute()):
        raise SyncError(f"拒绝通过链接或重定向父目录写入: {parent}")


def normalized(data: bytes) -> bytes:
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def digest(data: bytes) -> str:
    return hashlib.sha256(normalized(data)).hexdigest()


def legacy_marker_path(dst: Path) -> Path:
    return dst.with_name(f".{dst.name}.sync.sha256")


def read_legacy_marker(marker: Path) -> str | None:
    if not os.path.lexists(marker):
        return None
    if not is_reparse_or_link(marker) and marker.is_file() and marker.stat().st_size == 64:
        text = marker.read_text(encoding="ascii", errors="replace")
        if _HEX64.fullmatch(text):
            return text
    raise SyncError(f"旧版同步基线文件损坏或非普通文件，已保留现场: {marker}")


def load_state(home: Path) -> dict[str, str]:
    path = home / STATE_REL
    if not os.path.lexists(path):
        return {}
    if is_reparse_or_link(path) or not path.is_file():
        raise SyncError(f"同步状态账本不是普通文件: {path}")
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise SyncError(f"同步状态账本损坏: {path}") from exc
    managed = doc.get("managed") if isinstance(doc, dict) else None
    if not isinstance(managed, dict) or not all(
        isinstance(k, str) and isinstance(v, str) and _HEX64.fullmatch(v) for k, v in managed.items()
    ):
        raise SyncError(f"同步状态账本结构无效: {path}")
    return dict(managed)


def save_state(home: Path, managed: dict[str, str]) -> None:
    payload = (json.dumps({"managed": dict(sorted(managed.items()))}, indent=2, ensure_ascii=False) + "\n").encode()
    write_atomic(home / STATE_REL, payload)


def write_atomic(dst: Path, data: bytes) -> None:
    plain_parent(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dst.parent, delete=False) as handle:
        tmp = Path(handle.name)
        handle.write(data)
    try:
        tmp.replace(dst)
    finally:
        tmp.unlink(missing_ok=True)


def validate_rel_path(rel: str) -> None:
    parts = rel.split("/")
    if (
        not rel
        or "\\" in rel
        or ":" in rel
        or PRIVATE_PATH(rel)
        or any(p in ("", ".", "..") or (os.name == "nt" and os.path.isreserved(p)) for p in parts)
    ):
        raise SyncError(f"受管技能包含非法或私有路径: {rel}")


def assert_plain_tree(path: Path, *, optional: bool = False) -> list[Path]:
    if optional and not os.path.lexists(path):
        return []
    if is_reparse_or_link(path) or not path.is_dir():
        raise SyncError(f"期望普通目录而非链接或文件: {path}")
    pending = [path]
    files: list[Path] = []
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                info = entry.stat(follow_symlinks=False)
                if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT or stat.S_ISLNK(info.st_mode):
                    raise SyncError(f"目录内包含链接或重解析点: {entry.path}")
                if stat.S_ISDIR(info.st_mode):
                    pending.append(Path(entry.path))
                elif stat.S_ISREG(info.st_mode):
                    validate_rel_path(Path(entry.path).relative_to(path).as_posix())
                    files.append(Path(entry.path))
                else:
                    raise SyncError(f"目录内包含特殊文件: {entry.path}")
    return files


def read_tree(root: Path) -> dict[str, bytes]:
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(assert_plain_tree(root, optional=True))
        if not (p.suffix == ".pyc" and p.parent.name == "__pycache__")
    }


def fingerprint(tree: dict[str, bytes]) -> str:
    h = hashlib.sha256()
    for name, data in sorted(tree.items()):
        h.update(name.encode("utf-8") + b"\0" + hashlib.sha256(normalized(data)).digest())
    return h.hexdigest()


def trees_equal(a: dict[str, bytes], b: dict[str, bytes]) -> bool:
    return a.keys() == b.keys() and all(normalized(a[k]) == normalized(b[k]) for k in a)


def safe_replace_dir(src: dict[str, bytes] | None, dst: Path) -> None:
    plain_parent(dst)
    for suffix in ("tmp", "bak"):
        leftover = dst.with_name(f".{dst.name}.{suffix}")
        if os.path.lexists(leftover):
            raise SyncError(f"检测到上次中断残留目录，请先核查: {leftover}")
    parent = dst.parent
    parent.mkdir(parents=True, exist_ok=True)
    tmp = parent / f".{dst.name}.tmp"
    bak = parent / f".{dst.name}.bak"
    moved = False
    try:
        if src is not None:
            tmp.mkdir()
            for rel, content in sorted(src.items()):
                validate_rel_path(rel)
                target = tmp / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as f:
                    f.write(content)
            if read_tree(tmp) != src:
                raise SyncError(f"暂存写入回读不一致: {tmp}")
        if os.path.lexists(dst):
            assert_plain_tree(dst)
            dst.rename(bak)
            moved = True
        if src is not None:
            tmp.rename(dst)
    except Exception:
        if moved and not os.path.lexists(dst) and bak.exists():
            bak.rename(dst)
        raise
    else:
        if moved and bak.exists():
            shutil.rmtree(bak)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)


def hook_command(script_path: Path) -> str:
    python = Path(sys.executable).as_posix()
    target = script_path.as_posix()
    if any(c in python + target for c in '"$`%\r\n'):
        raise SyncError("解释器或守卫脚本路径包含不安全字符")
    if re.search(r"[^A-Za-z0-9:/_.-]", python):
        python = f'"{python}"'
    return f'{python} -I -B "{target}" auto-commit'


def _is_legacy_managed_hook(cmd: str, script_path: Path) -> bool:
    target = script_path.as_posix()
    direct = f'"{target}" auto-commit'
    if cmd.casefold() == direct.casefold():
        return True
    suffix = f' -I -B "{target}" auto-commit'
    if not cmd.casefold().endswith(suffix.casefold()):
        return False
    raw = cmd[: -len(suffix)]
    if len(raw) >= 2 and raw[0] == raw[-1] == '"':
        inner = raw[1:-1]
        return bool(inner) and not any(c in inner for c in '"$`%\r\n')
    return bool(raw) and bool(re.fullmatch(r"[A-Za-z0-9:/_.-]+", raw))


def _global_gitconfig_path(home: Path, env: dict[str, str] | None) -> Path:
    cfg_env = env or os.environ
    if explicit := cfg_env.get("GIT_CONFIG_GLOBAL"):
        path = Path(explicit)
    else:
        dot = home / ".gitconfig"
        xdg = Path(cfg_env.get("XDG_CONFIG_HOME") or (home / ".config")) / "git/config"
        path = dot if os.path.lexists(dot) or not os.path.lexists(xdg) else xdg
    if is_reparse_or_link(path):
        raise SyncError(f"拒绝写入链接形式的全局 Git 配置: {path}")
    plain_parent(path)
    return path.absolute()


def _git_cmd(env: dict[str, str] | None, *args: str, optional: bool = False) -> str:
    proc = subprocess.run(["git", *args], capture_output=True, encoding="utf-8", env=env, check=False)
    if proc.returncode and not (optional and proc.returncode == 1 and not proc.stderr):
        raise SyncError((proc.stderr or f"git {args[0]} 失败").strip())
    return proc.stdout


def _hook_env(home: Path, env: dict[str, str] | None) -> dict[str, str] | None:
    """An explicit test home must never fall back to the caller's Git configuration."""
    if env is not None or home == Path.home().resolve():
        return env
    isolated = dict(os.environ, HOME=str(home), USERPROFILE=str(home), XDG_CONFIG_HOME=str(home / ".config"))
    isolated.pop("GIT_CONFIG_GLOBAL", None)
    return isolated


def _read_hook(home: Path, env: dict[str, str] | None) -> str | None:
    """Only accept a single managed command bound to the expected event."""
    ver = re.search(r"(\d+)\.(\d+)", _git_cmd(env, "--version"))
    if not ver or tuple(map(int, ver.groups())) < (2, 56):
        raise SyncError("Git 提交保护需要 Git 2.56+")

    guard_script = home / GUARD_REL
    target_cmd = hook_command(guard_script)

    query = ["config", "get", "--global", "--null", "--all", "--show-names", "--regexp"]
    rows = [r for r in _git_cmd(env, *query, "--includes", r"^hook\.", optional=True).split("\0") if r]
    own: list[tuple[str, str]] = []
    for row in rows:
        key, _, val = row.partition("\n")
        if key.startswith(HOOK_PREFIX):
            own.append((key, val))
        elif key.endswith(".command") and "agent-workstation/0/bin/git-guard.py" in val.lower().replace("\\", "/"):
            raise SyncError(f"检测到其他名下的重复提交守卫钩子: {key}")

    direct = [
        tuple(r.partition("\n")[::2])
        for r in _git_cmd(env, *query, r"^hook\.delivery-judge\.", optional=True).split("\0")
        if r
    ]
    if own != direct:
        raise SyncError("全局 Git include 文件中存在冲突的 hook.delivery-judge 配置")
    if len(dict(own)) != len(own):
        raise SyncError("hook.delivery-judge 存在多值配置冲突")

    current = dict(own)
    if current and (
        set(current) != {HOOK_PREFIX + "command", HOOK_PREFIX + "event"}
        or current[HOOK_PREFIX + "event"] != HOOK_EVENT
        or (
            current[HOOK_PREFIX + "command"] != target_cmd
            and not _is_legacy_managed_hook(current[HOOK_PREFIX + "command"], guard_script)
        )
    ):
        raise SyncError("hook.delivery-judge 已被手动改为非受管命令，拒绝覆盖")

    return current.get(HOOK_PREFIX + "command")


def _replace_hook(home: Path, env: dict[str, str] | None, before: str | None, after: str | None) -> None:
    guard_script = home / GUARD_REL
    if after is not None:
        if after != hook_command(guard_script) and not _is_legacy_managed_hook(after, guard_script):
            raise SyncError("拒绝写入非受管钩子命令")
        if is_reparse_or_link(guard_script) or not guard_script.is_file():
            raise SyncError(f"缺少独立守卫脚本，无法挂载 Git 钩子: {guard_script}")
    global_cfg = _global_gitconfig_path(home, env)
    if _read_hook(home, env) != before:
        raise SyncError("受管 Git 钩子已变化，拒绝覆盖")
    saved_cfg = global_cfg.read_bytes() if global_cfg.exists() else None
    try:
        if after is None:
            _git_cmd(env, "config", "remove-section", "--global", HOOK_PREFIX[:-1])
        else:
            _git_cmd(env, "config", "set", "--global", HOOK_PREFIX + "command", after)
            if before is None:
                _git_cmd(env, "config", "set", "--global", HOOK_PREFIX + "event", HOOK_EVENT)
        if _read_hook(home, env) != after:
            raise SyncError("受管 Git 钩子回读不一致")
    except Exception:
        if saved_cfg is None:
            global_cfg.unlink(missing_ok=True)
        else:
            write_atomic(global_cfg, saved_cfg)
        raise


def sync_git_hook(
    home: Path,
    *,
    check: bool = False,
    remove: bool = False,
    env: dict[str, str] | None = None,
) -> list[str]:
    env = _hook_env(home, env)
    before = _read_hook(home, env)
    after = None if remove else hook_command(home / GUARD_REL)
    if before == after:
        return []
    if not check:
        _replace_hook(home, env, before, after)
    return [f"~ git global {HOOK_PREFIX}* ({'remove' if remove else 'install'})"]


def encode_entry(kind: str, data) -> dict:
    if kind == "absent":
        return {"kind": "absent"}
    if kind == "file":
        return {"kind": "file", "b64": base64.b64encode(data).decode("ascii")}
    if kind == "dir":
        return {"kind": "dir", "files": {k: base64.b64encode(v).decode("ascii") for k, v in sorted(data.items())}}
    raise ValueError(kind)


def decode_entry(entry: dict):
    kind = entry["kind"]
    if kind == "absent":
        return "absent", None
    if kind == "file":
        return "file", base64.b64decode(entry["b64"])
    if kind == "dir":
        return "dir", {k: base64.b64decode(v) for k, v in entry["files"].items()}
    raise ValueError(kind)


def _prune_backups(backups_root: Path, keep: int = MAX_BACKUPS) -> None:
    if not backups_root.is_dir() or is_reparse_or_link(backups_root):
        return
    valid = sorted(
        p for p in backups_root.iterdir()
        if not is_reparse_or_link(p) and p.is_dir() and _BACKUP_ID.fullmatch(p.name)
    )
    for stale in valid[:-keep]:
        shutil.rmtree(stale)


def plan_and_sync(
    *,
    home: Path | None = None,
    repo: Path = REPO_ROOT,
    check: bool = False,
    enable_global: bool = False,
    skills_only: bool = False,
    run_verify: bool = True,
    env: dict[str, str] | None = None,
) -> tuple[int, list[str], str | None]:
    """Check or apply synchronization from `repo` into `home`."""
    home = (home or Path.home()).resolve()
    repo = repo.resolve()
    shared_skills = home / ".agents/skills"
    codex_dir = home / ".codex"
    agy_dir = home / ".gemini/config"
    guard_dst = home / GUARD_REL
    backups_root = home / BACKUPS_REL

    if check or not run_verify or repo != REPO_ROOT.resolve():
        audit_errors = AUDIT["audit"](repo / "skills", repository=True)
        if audit_errors:
            raise SyncError("仓库技能审计未通过:\n  " + "\n  ".join(audit_errors))

    if not check and run_verify:
        proc = subprocess.run([sys.executable, "-B", str(repo / "scripts/verify.py")], cwd=repo, check=False)
        if proc.returncode:
            raise SyncError(f"总验收 verify.py 未通过（退出码 {proc.returncode}），已中止同步")

    shadows = [
        root / name
        for root in (codex_dir / "skills", agy_dir / "skills")
        for name in SKILLS
        if os.path.lexists(root / name)
    ]
    if shadows:
        raise SyncError("客户端私有 skills 目录存在同名副本或链接，请先核查清理: " + ", ".join(map(str, shadows)))

    old_state = load_state(home)
    new_state = dict(old_state)
    diffs: list[str] = []
    legacy_markers: list[Path] = []
    # Each action: (label, dst, old_kind, old_val, new_kind, new_val)
    actions: list[tuple[str, Path, str, object, str, object]] = []
    hook = None

    def resolve_baseline(dst: Path) -> tuple[str, str | None]:
        key = dst.relative_to(home).as_posix()
        marker = legacy_marker_path(dst)
        legacy_val = read_legacy_marker(marker)
        if os.path.lexists(marker):
            legacy_markers.append(marker)
        return key, old_state.get(key) or legacy_val

    # 1. Active managed skills in ~/.agents/skills
    for name in SKILLS:
        src_tree = read_tree(repo / "skills" / name)
        src_fp = fingerprint(src_tree)
        dst = shared_skills / name
        key, baseline = resolve_baseline(dst)
        if os.path.lexists(dst):
            cur_tree = read_tree(dst)
            cur_fp = fingerprint(cur_tree)
            if trees_equal(cur_tree, src_tree):
                new_state[key] = src_fp
                continue
            if baseline != cur_fp:
                raise SyncError(f"本地技能存在未同步修改或缺少可信基线，拒绝覆盖: {dst}")
            diffs.append(f"~ skill {dst}")
            actions.append((f"skill:{name}", dst, "dir", cur_tree, "dir", src_tree))
        else:
            if baseline is not None:
                raise SyncError(f"技能目录缺失但遗留同步基线，请先核查: {dst}")
            diffs.append(f"+ skill {dst}")
            actions.append((f"skill:{name}", dst, "absent", None, "dir", src_tree))
        new_state[key] = src_fp

    if not skills_only:
        # 2. Codex subagent roles (retire previously managed roles removed from repo/agents)
        role_sources = {p.name: p for p in sorted((repo / "agents").glob("*.toml"))}
        for name, role_src in role_sources.items():
            src_bytes = role_src.read_bytes()
            src_stamp = digest(src_bytes)
            dst = codex_dir / "agents" / name
            key, baseline = resolve_baseline(dst)
            if os.path.lexists(dst):
                if is_reparse_or_link(dst) or not dst.is_file():
                    raise SyncError(f"角色目标不是普通文件: {dst}")
                cur_bytes = dst.read_bytes()
                cur_stamp = digest(cur_bytes)
                if cur_stamp == src_stamp:
                    new_state[key] = src_stamp
                    continue
                if baseline is not None and baseline != cur_stamp:
                    raise SyncError(f"本地角色文件已手改，拒绝覆盖: {dst}")
                if baseline is None:
                    raise SyncError(f"本地已存在未受管角色文件，拒绝覆盖: {dst}")
                diffs.append(f"~ role {dst}")
                actions.append((f"role:{name}", dst, "file", cur_bytes, "file", src_bytes))
            else:
                if baseline is not None:
                    raise SyncError(f"角色文件缺失但遗留基线: {dst}")
                diffs.append(f"+ role {dst}")
                actions.append((f"role:{name}", dst, "absent", None, "file", src_bytes))
            new_state[key] = src_stamp

        roles_dst_dir = codex_dir / "agents"
        retired_names = {
            Path(k).name for k in old_state if k.startswith(".codex/agents/") and k.endswith(".toml")
        }
        if roles_dst_dir.is_dir() and not is_reparse_or_link(roles_dst_dir):
            retired_names |= {
                m.name[1:-len(".sync.sha256")] for m in roles_dst_dir.glob(".*.toml.sync.sha256")
            }
        for role_name in sorted(retired_names - role_sources.keys()):
            dst = roles_dst_dir / role_name
            key, baseline = resolve_baseline(dst)
            if os.path.lexists(dst):
                if is_reparse_or_link(dst) or not dst.is_file():
                    raise SyncError(f"角色目标不是普通文件: {dst}")
                cur_bytes = dst.read_bytes()
                if baseline != digest(cur_bytes):
                    raise SyncError(f"待移除角色文件存在本地手改，已保留现场: {dst}")
                diffs.append(f"- role {dst}")
                actions.append((f"role-remove:{role_name}", dst, "file", cur_bytes, "absent", None))
            new_state.pop(key, None)

        # 3. Global AGENTS.md (preserve blank/missing by default unless --enable-global)
        global_src = (repo / "global/AGENTS.md").read_bytes()
        if enable_global and not global_src.removeprefix(b"\xef\xbb\xbf").strip():
            raise SyncError("仓库 global/AGENTS.md 为空，无法执行 --enable-global")
        global_stamp = digest(global_src)
        for client_root in (codex_dir, agy_dir):
            dst = client_root / "AGENTS.md"
            key, baseline = resolve_baseline(dst)
            if os.path.lexists(dst):
                if is_reparse_or_link(dst) or not dst.is_file():
                    raise SyncError(f"全局指引目标不是普通文件: {dst}")
                cur_bytes = dst.read_bytes()
            else:
                cur_bytes = None
            is_blank = not (cur_bytes or b"").removeprefix(b"\xef\xbb\xbf").strip()
            if is_blank and not enable_global:
                new_state.pop(key, None)
                continue
            cur_stamp = digest(cur_bytes) if cur_bytes is not None else None
            if cur_stamp == global_stamp:
                new_state[key] = global_stamp
                continue
            if not (enable_global and is_blank) and (baseline is None or baseline != cur_stamp):
                raise SyncError(f"全局 AGENTS.md 含未同步的本地内容，拒绝覆盖: {dst}")
            old_kind = "absent" if cur_bytes is None else "file"
            diffs.append(f"{'+' if cur_bytes is None else '~'} global {dst}")
            actions.append((f"global:{client_root.name}", dst, old_kind, cur_bytes, "file", global_src))
            new_state[key] = global_stamp

        # 4. Standalone git-guard.py & global Git 2.56+ hook
        guard_src = (repo / "scripts/guard.py").read_bytes()
        guard_stamp = digest(guard_src)
        guard_key, guard_base = resolve_baseline(guard_dst)
        if os.path.lexists(guard_dst):
            if is_reparse_or_link(guard_dst) or not guard_dst.is_file():
                raise SyncError(f"守卫脚本路径不是普通文件: {guard_dst}")
            cur_guard = guard_dst.read_bytes()
            cur_gstamp = digest(cur_guard)
            if cur_gstamp != guard_stamp:
                if guard_base is not None and guard_base != cur_gstamp:
                    raise SyncError(f"本地 git-guard.py 存在手改冲突: {guard_dst}")
                diffs.append(f"~ guard {guard_dst}")
                actions.append(("guard", guard_dst, "file", cur_guard, "file", guard_src))
        else:
            diffs.append(f"+ guard {guard_dst}")
            actions.append(("guard", guard_dst, "absent", None, "file", guard_src))
        new_state[guard_key] = guard_stamp

        env = _hook_env(home, env)
        before = _read_hook(home, env)
        after = hook_command(guard_dst)
        if before != after:
            # Never put the rest of the user's Git config in a persistent backup.
            hook = {"config": str(_global_gitconfig_path(home, env)), "before": before, "after": after}
            diffs.append(f"~ git global {HOOK_PREFIX}* (install)")

    for marker in legacy_markers:
        diffs.append(f"- legacy-marker {marker}")
    if new_state != old_state and not actions and not legacy_markers:
        diffs.append(f"~ state {home / STATE_REL}")

    if check:
        return (1 if diffs else 0), diffs, None
    if not diffs:
        return 0, [], None

    backup_id: str | None = None
    if actions or hook:
        backup_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
        records = [
            {
                "label": label,
                "path": str(dst),
                "before": encode_entry(old_kind, old_val),
                "after": encode_entry(new_kind, new_val),
            }
            for label, dst, old_kind, old_val, new_kind, new_val in actions
        ]
        manifest = {
            "id": backup_id,
            "before_state": old_state,
            "after_state": new_state,
            "entries": records,
            "git_hook": hook,
        }
        manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        write_atomic(backups_root / backup_id / "manifest.json", manifest_bytes)

    for _, dst, _, _, new_kind, new_val in actions:
        if new_kind == "absent":
            if os.path.lexists(dst):
                safe_replace_dir(None, dst) if dst.is_dir() else dst.unlink()
            if os.path.lexists(dst):
                raise SyncError(f"清理目标后回读仍存在: {dst}")
        elif new_kind == "dir":
            assert isinstance(new_val, dict)
            safe_replace_dir(new_val, dst)
            if read_tree(dst) != new_val:
                raise SyncError(f"目录同步后回读不一致: {dst}")
        elif new_kind == "file":
            assert isinstance(new_val, bytes)
            write_atomic(dst, new_val)
            if dst.read_bytes() != new_val:
                raise SyncError(f"文件同步后回读不一致: {dst}")

    if new_state != old_state:
        save_state(home, new_state)
    for marker in legacy_markers:
        marker.unlink(missing_ok=True)

    if hook:
        _replace_hook(home, env, hook["before"], hook["after"])
    if backup_id:
        _prune_backups(backups_root)

    return 0, diffs, backup_id


def rollback(
    backup_id: str,
    *,
    home: Path | None = None,
    check: bool = False,
    env: dict[str, str] | None = None,
) -> list[str]:
    """Restore managed files, Git hook, and ledger only after checking all targets."""
    home = (home or Path.home()).resolve()
    manifest_path = home / BACKUPS_REL / backup_id / "manifest.json"
    if is_reparse_or_link(manifest_path) or not manifest_path.is_file():
        raise SyncError(f"未找到有效的备份清单: {manifest_path}")
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = doc.get("entries", [])
    hook = doc.get("git_hook")
    if not entries and not hook:
        raise SyncError("备份清单为空")

    restorations = []
    summary = []
    for item in entries:
        dst = Path(item["path"])
        exp_kind, exp_val = decode_entry(item["after"])
        if exp_kind == "absent" and os.path.lexists(dst):
            raise SyncError(f"目标路径在同步后出现了新内容，拒绝回滚覆盖: {dst}")
        if exp_kind == "dir" and (not dst.is_dir() or not trees_equal(read_tree(dst), exp_val)):
            raise SyncError(f"目录在同步后已被修改，保留现场: {dst}")
        if exp_kind == "file" and (not dst.is_file() or normalized(dst.read_bytes()) != normalized(exp_val)):
            raise SyncError(f"文件在同步后已被修改，保留现场: {dst}")
        before_kind, before_val = decode_entry(item["before"])
        summary.append(f"rollback {item['label']} -> {before_kind} ({dst})")
        restorations.append((dst, before_kind, before_val))

    if hook:
        env = _hook_env(home, env)
        if (hook["config"] != str(_global_gitconfig_path(home, env))
                or hook["after"] != hook_command(home / GUARD_REL)
                or _read_hook(home, env) != hook["after"]):
            raise SyncError("全局 Git 配置路径或受管钩子已变化，拒绝回滚覆盖")
        summary.append(f"rollback git global {HOOK_PREFIX}*")

    if check:
        return summary

    if hook:
        # Detach the hook before removing the script it points to.
        _replace_hook(home, env, hook["after"], hook["before"])
    for dst, before_kind, before_val in reversed(restorations):
        if before_kind == "absent" and os.path.lexists(dst):
            safe_replace_dir(None, dst) if dst.is_dir() else dst.unlink()
        elif before_kind == "dir":
            safe_replace_dir(before_val, dst)
        elif before_kind == "file":
            write_atomic(dst, before_val)

    if isinstance(doc.get("before_state"), dict) and doc["before_state"] != doc.get("after_state"):
        save_state(home, doc["before_state"])
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rollback", metavar="BACKUP_ID", help="从指定备份编号回退一次本机同步")
    mode.add_argument("--remove-hook", action="store_true", help="仅移除本工具登记的全局 Git 提交保护钩子")
    parser.add_argument("--check", action="store_true", help="只读巡检/预览差异（一致且正常时静默返回 0）")
    parser.add_argument("--enable-global", action="store_true", help="显式将 global/AGENTS.md 写入双端（覆盖空文件）")
    parser.add_argument("--skills-only", action="store_true", help="仅检查或同步 ~/.agents/skills")
    parser.add_argument("--skip-verify", action="store_true", help="跳过同步前的 verify.py 总验收")
    args = parser.parse_args(argv)

    try:
        if args.remove_hook:
            diffs = sync_git_hook(Path.home(), check=args.check, remove=True)
            for line in diffs:
                print(line)
            return 1 if (args.check and diffs) else 0
        if args.rollback:
            restored = rollback(args.rollback, check=args.check)
            for line in restored:
                print(line)
            return 0
        code, diffs, backup_id = plan_and_sync(
            check=args.check,
            enable_global=args.enable_global,
            skills_only=args.skills_only,
            run_verify=not args.skip_verify,
        )
        for line in diffs:
            print(line)
        if backup_id:
            print(f"Backup: {backup_id}")
        return code
    except (OSError, SyncError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
