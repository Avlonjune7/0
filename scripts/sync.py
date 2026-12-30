"""One-step sync, read-only health check, rollback, and Git commit-guard installer.

Replaces the former two-step deploy.py, health.py, and delivery_hooks.py:
- `python -B scripts/sync.py --check`: silent (exit 0) when local install & Git guard match;
  prints actionable differences and exits 1 otherwise.
- `python -B scripts/sync.py`: runs repository gates, backs up affected originals under
  ~/.local/share/agent-workstation/0/backups/<id>/, syncs the 4 managed skills, retires the
  6 legacy skills (preserving unverified edits), syncs Codex roles, installs git-guard.py,
  and configures the global Git 2.56+ prepare-commit-msg hook.
  Blank or missing local global AGENTS.md files are preserved untouched unless --enable-global
  is explicitly passed.
"""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid

REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOG = runpy.run_path(str(Path(__file__).with_name("skill_catalog.py")))
GUARD = runpy.run_path(str(Path(__file__).with_name("guard.py")))
AUDIT = runpy.run_path(str(Path(__file__).with_name("audit_skills.py")))

SKILLS: tuple[str, ...] = CATALOG["SKILLS"]
LEGACY_SKILLS: tuple[str, ...] = CATALOG["LEGACY_SKILLS"]
PRIVATE_PATH = GUARD["private_path"]

HOOK_PREFIX = "hook.delivery-judge."
HOOK_EVENT = "prepare-commit-msg"
GUARD_REL = ".local/share/agent-workstation/0/bin/git-guard.py"
LEGACY_JUDGES = (
    ".agents/skills/me-tools/scripts/judge.py",
    ".codex/skills/me-tools/scripts/judge.py",
)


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
    for parent in (path.parent,):
        if os.path.lexists(parent) and (is_reparse_or_link(parent) or parent.resolve() != parent.absolute()):
            raise SyncError(f"拒绝通过链接或重定向父目录写入: {parent}")


def normalized(data: bytes) -> bytes:
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def digest(data: bytes) -> str:
    return hashlib.sha256(normalized(data)).hexdigest()


def baseline_path(dst: Path) -> Path:
    return dst.with_name(f".{dst.name}.sync.sha256")


def read_baseline(marker: Path) -> str | None:
    if not os.path.lexists(marker):
        return None
    if not is_reparse_or_link(marker) and marker.is_file() and marker.stat().st_size == 64:
        raw = marker.read_bytes()
        if re.fullmatch(b"[0-9a-f]{64}", raw):
            return raw.decode("ascii")
    raise SyncError(f"同步基线文件损坏或非普通文件，已保留现场: {marker}")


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
    if (not rel or "\\" in rel or ":" in rel or PRIVATE_PATH(rel)
            or any(p in ("", ".", "..") or (os.name == "nt" and os.path.isreserved(p)) for p in parts)):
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


def read_tree(root: Path, *, include_cache: bool = False) -> dict[str, bytes]:
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(assert_plain_tree(root, optional=True))
        if include_cache or not (p.suffix == ".pyc" and p.parent.name == "__pycache__")
    }


def fingerprint(tree: dict[str, bytes]) -> str:
    h = hashlib.sha256()
    for name, data in sorted(tree.items()):
        h.update(name.encode("utf-8") + b"\0" + hashlib.sha256(normalized(data)).digest())
    return h.hexdigest()


def trees_equal(a: dict[str, bytes], b: dict[str, bytes]) -> bool:
    return a.keys() == b.keys() and all(normalized(a[k]) == normalized(b[k]) for k in a)


def global_file_stamps(is_agents_md: bool, data: bytes | None) -> set[str]:
    if data is None:
        return set()
    stamps = {digest(data)}
    if is_agents_md:
        text = normalized(data)
        if not text.endswith((b"\n", b"\r")):
            stamps.add(digest(data + b"\n"))
        elif text.endswith(b"\n") and not text.endswith(b"\n\n"):
            stamps.add(hashlib.sha256(text[:-1]).hexdigest())
    return stamps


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
                target = tmp / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as f:
                    f.write(content)
            if not trees_equal(read_tree(tmp), src):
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


def hook_command(script_path: Path, action: str, python_exe: str | None = None) -> str:
    python = Path(python_exe or sys.executable).as_posix()
    target = script_path.as_posix()
    if any(c in python + target for c in '"$`%\r\n'):
        raise SyncError("解释器或守卫脚本路径包含不安全字符")
    if re.search(r"[^A-Za-z0-9:/_.-]", python):
        python = f'"{python}"'
    return f'{python} -I -B "{target}" {action}'


def _legacy_client_config(cmd: str, client: str) -> dict:
    handler = {"type": "command", "command": cmd, "timeout": 60}
    group = {"hooks": [handler]}
    if client == "codex":
        return {"hooks": {
            "UserPromptSubmit": [group],
            "PreToolUse": [{"matcher": "^(Bash|exec_command|read_file|apply_patch)$", **group}],
            "SubagentStop": [{"matcher": "^reviewer$", **group}],
            "Stop": [group],
        }}
    if client == "agy":
        return {"delivery": {
            "PreInvocation": [handler],
            "PreToolUse": [{"matcher": "run_command|read_file|write_file|edit_file", **group}],
            "Stop": [handler],
        }}
    raise ValueError(client)


def _contains_legacy_judge(node) -> bool:
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "command" and isinstance(v, str) and "me-tools/scripts/judge.py" in v.lower().replace("\\", "/"):
                return True
            if _contains_legacy_judge(v):
                return True
    elif isinstance(node, list):
        return any(_contains_legacy_judge(x) for x in node)
    return False


def _plan_legacy_hooks_json(client_root: Path, client: str, python_exe: str | None = None):
    path = client_root / "hooks.json"
    if not os.path.lexists(path):
        return path, None, None
    if is_reparse_or_link(path) or not path.is_file():
        raise SyncError(f"拒绝处理链接或非常规 hooks.json: {path}")
    original = path.read_bytes()

    def unique_pairs(pairs):
        out = dict(pairs)
        if len(out) != len(pairs):
            raise SyncError(f"hooks.json 含重复键: {path}")
        return out

    try:
        data = json.loads(original.decode("utf-8"), object_pairs_hook=unique_pairs)
    except (UnicodeError, ValueError) as exc:
        raise SyncError(f"无法解析 {path}: {exc}") from exc

    expected = _legacy_client_config(
        hook_command(client_root / "skills/me-tools/scripts/judge.py", "hook", python_exe),
        client,
    )
    section, groups = next(iter(expected.items()))
    if not isinstance(data, dict) or not isinstance(data.get(section, {}), dict):
        raise SyncError(f"配置结构冲突: {path}")
    hooks = data.get(section)
    found = False
    if hooks:
        for event, (group,) in groups.items():
            entries = hooks.get(event, [])
            if not isinstance(entries, list):
                raise SyncError(f"事件结构冲突: {path} {event}")
            if group in entries:
                found = True
                entries.remove(group)
                if not entries:
                    del hooks[event]
        if found and not hooks:
            del data[section]
    if _contains_legacy_judge(data):
        raise SyncError(f"存在非预期或重复的旧版交付钩子: {path}")
    if not found:
        return path, original, original
    updated = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8") if data else None
    return path, original, updated


def _git_cmd(env: dict[str, str] | None, *args: str, optional: bool = False) -> str:
    proc = subprocess.run(["git", *args], capture_output=True, encoding="utf-8", env=env)
    if proc.returncode and not (optional and proc.returncode == 1 and not proc.stderr):
        raise SyncError((proc.stderr or f"git {args[0]} 失败").strip())
    return proc.stdout


def sync_git_hook(
    home: Path,
    *,
    check: bool = False,
    remove: bool = False,
    env: dict[str, str] | None = None,
    python_exe: str | None = None,
) -> list[str]:
    """Check, install/migrate, or remove the global Git 2.56+ prepare-commit-msg guard."""
    ver = re.search(r"(\d+)\.(\d+)", _git_cmd(env, "--version"))
    if not ver or tuple(map(int, ver.groups())) < (2, 56):
        raise SyncError("Git 提交保护需要 Git 2.56+")

    guard_script = home / GUARD_REL
    target_cmd = hook_command(guard_script, "auto-commit", python_exe)
    known_cmds = {target_cmd} | {
        hook_command(home / rel, "auto-commit", python_exe) for rel in LEGACY_JUDGES
    }
    expected = {} if remove else {HOOK_PREFIX + "command": target_cmd, HOOK_PREFIX + "event": HOOK_EVENT}

    query = ["config", "get", "--global", "--null", "--all", "--show-names", "--regexp"]
    rows = [r for r in _git_cmd(env, *query, "--includes", r"^hook\.", optional=True).split("\0") if r]
    own: list[tuple[str, str]] = []
    for row in rows:
        key, _, val = row.partition("\n")
        if key.startswith(HOOK_PREFIX):
            own.append((key, val))
        elif key.endswith(".command") and any(
            token in val.lower().replace("\\", "/")
            for token in ("me-tools/scripts/judge.py", "agent-workstation/0/bin/git-guard.py")
        ):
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
        or current[HOOK_PREFIX + "command"] not in known_cmds
    ):
        raise SyncError("hook.delivery-judge 已被手动改为非受管命令，拒绝覆盖")

    client_plans = [
        _plan_legacy_hooks_json(home / ".codex", "codex", python_exe),
        _plan_legacy_hooks_json(home / ".gemini/config", "agy", python_exe),
    ]

    diffs: list[str] = []
    if current != expected:
        diffs.append(f"~ git global {HOOK_PREFIX}* ({'remove' if remove else 'install/migrate'})")
    for path, orig, updated in client_plans:
        if orig != updated:
            diffs.append(f"~ retire legacy client hook in {path}")

    if check or not diffs:
        return diffs

    if not remove and (is_reparse_or_link(guard_script) or not guard_script.is_file()):
        raise SyncError(f"缺少独立守卫脚本，无法挂载 Git 钩子: {guard_script}")

    global_cfg = Path((env or os.environ).get("GIT_CONFIG_GLOBAL") or (home / ".gitconfig"))
    if is_reparse_or_link(global_cfg):
        raise SyncError(f"拒绝写入链接形式的全局 Git 配置: {global_cfg}")
    saved_cfg = global_cfg.read_bytes() if global_cfg.exists() else None
    applied_clients: list[tuple[Path, bytes | None]] = []
    try:
        for path, orig, updated in client_plans:
            if orig != updated:
                if updated is None:
                    path.unlink()
                else:
                    write_atomic(path, updated)
                applied_clients.append((path, orig))
        if current != expected:
            if current:
                _git_cmd(env, "config", "remove-section", "--global", HOOK_PREFIX[:-1])
            for k, v in expected.items():
                _git_cmd(env, "config", "set", "--global", k, v)
    except Exception:
        for path, orig in reversed(applied_clients):
            if orig is None:
                path.unlink(missing_ok=True)
            else:
                write_atomic(path, orig)
        if saved_cfg is None:
            global_cfg.unlink(missing_ok=True)
        else:
            write_atomic(global_cfg, saved_cfg)
        raise
    return diffs


def encode_entry(kind: str, data) -> dict:
    if kind == "absent":
        return {"kind": "absent"}
    if kind == "file":
        return {"kind": "file", "b64": base64.b64encode(data).decode("ascii")}
    if kind == "dir":
        return {
            "kind": "dir",
            "files": {k: base64.b64encode(v).decode("ascii") for k, v in sorted(data.items())},
        }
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


def plan_and_sync(
    *,
    home: Path | None = None,
    repo: Path = REPO_ROOT,
    check: bool = False,
    enable_global: bool = False,
    skills_only: bool = False,
    run_verify: bool = True,
    env: dict[str, str] | None = None,
    python_exe: str | None = None,
) -> tuple[int, list[str], str | None]:
    """Check or apply synchronization from `repo` into `home`."""
    home = (home or Path.home()).resolve()
    repo = repo.resolve()
    shared_skills = home / ".agents/skills"
    codex_dir = home / ".codex"
    agy_dir = home / ".gemini/config"
    guard_dst = home / GUARD_REL
    backups_root = home / ".local/share/agent-workstation/0/backups"

    audit_errors = AUDIT["audit"](repo / "skills", repository=True)
    if audit_errors:
        raise SyncError("仓库技能审计未通过:\n  " + "\n  ".join(audit_errors))

    if not check and run_verify:
        proc = subprocess.run([python_exe or sys.executable, "-B", str(repo / "scripts/verify.py")], cwd=repo)
        if proc.returncode:
            raise SyncError(f"总验收 verify.py 未通过（退出码 {proc.returncode}），已中止同步")

    # Reject client-specific skill copies that would shadow ~/.agents/skills.
    shadows = [
        root / name
        for root in (codex_dir / "skills", agy_dir / "skills")
        for name in (*SKILLS, *LEGACY_SKILLS)
        if os.path.lexists(root / name)
    ]
    if shadows:
        raise SyncError("客户端私有 skills 目录存在同名副本或链接，请先核查清理: " + ", ".join(map(str, shadows)))

    diffs: list[str] = []
    # Each action: (label, dst, marker, old_kind, old_val, new_kind, new_val, new_stamp)
    actions: list[tuple[str, Path, Path | None, str, object, str, object, str | None]] = []

    # 1. Active managed skills in ~/.agents/skills
    for name in SKILLS:
        src_tree = read_tree(repo / "skills" / name)
        src_fp = fingerprint(src_tree)
        dst = shared_skills / name
        marker = baseline_path(dst)
        baseline = read_baseline(marker)
        if os.path.lexists(dst):
            cur_tree = read_tree(dst)
            cur_fp = fingerprint(cur_tree)
            if trees_equal(cur_tree, src_tree):
                if baseline != src_fp:
                    diffs.append(f"~ baseline {marker}")
                    actions.append((f"skill-baseline:{name}", dst, marker, "dir", cur_tree, "dir", src_tree, src_fp))
                continue
            if baseline != cur_fp:
                raise SyncError(f"本地技能存在未同步修改或缺少可信基线，拒绝覆盖: {dst}")
            diffs.append(f"~ skill {dst}")
            actions.append((f"skill:{name}", dst, marker, "dir", cur_tree, "dir", src_tree, src_fp))
        else:
            if baseline is not None:
                raise SyncError(f"技能目录缺失但遗留同步基线，请先核查: {marker}")
            diffs.append(f"+ skill {dst}")
            actions.append((f"skill:{name}", dst, marker, "absent", None, "dir", src_tree, src_fp))

    # 2. Legacy v1 managed skills retirement in ~/.agents/skills
    for legacy in LEGACY_SKILLS:
        dst = shared_skills / legacy
        marker = baseline_path(dst)
        baseline = read_baseline(marker)
        if os.path.lexists(dst):
            cur_tree = read_tree(dst)
            cur_fp = fingerprint(cur_tree)
            if baseline is None or baseline != cur_fp:
                raise SyncError(f"待退役旧技能存在本地未同步修改或非受管副本，已保留现场: {dst}")
            diffs.append(f"- retire legacy skill {dst}")
            actions.append((f"retire:{legacy}", dst, marker, "dir", cur_tree, "absent", None, None))
        elif baseline is not None:
            diffs.append(f"- clean orphan baseline {marker}")
            actions.append((f"retire-baseline:{legacy}", dst, marker, "absent", None, "absent", None, None))

    if not skills_only:
        # 3. Codex subagent roles
        for role_src in sorted((repo / "agents").glob("*.toml")):
            src_bytes = role_src.read_bytes()
            src_stamp = digest(src_bytes)
            dst = codex_dir / "agents" / role_src.name
            marker = baseline_path(dst)
            baseline = read_baseline(marker)
            if os.path.lexists(dst):
                if is_reparse_or_link(dst) or not dst.is_file():
                    raise SyncError(f"角色目标不是普通文件: {dst}")
                cur_bytes = dst.read_bytes()
                cur_stamp = digest(cur_bytes)
                if cur_stamp == src_stamp:
                    if baseline != src_stamp:
                        diffs.append(f"~ baseline {marker}")
                        actions.append((f"role-baseline:{role_src.name}", dst, marker, "file", cur_bytes, "file", src_bytes, src_stamp))
                    continue
                if baseline is not None and baseline != cur_stamp:
                    raise SyncError(f"本地角色文件已手改，拒绝覆盖: {dst}")
                if baseline is None:
                    raise SyncError(f"本地已存在未受管角色文件，拒绝覆盖: {dst}")
                diffs.append(f"~ role {dst}")
                actions.append((f"role:{role_src.name}", dst, marker, "file", cur_bytes, "file", src_bytes, src_stamp))
            else:
                if baseline is not None:
                    raise SyncError(f"角色文件缺失但遗留基线: {marker}")
                diffs.append(f"+ role {dst}")
                actions.append((f"role:{role_src.name}", dst, marker, "absent", None, "file", src_bytes, src_stamp))

        # 4. Global AGENTS.md (preserve blank/missing by default unless --enable-global)
        global_src = (repo / "global/AGENTS.md").read_bytes()
        if enable_global and not global_src.removeprefix(b"\xef\xbb\xbf").strip():
            raise SyncError("仓库 global/AGENTS.md 为空，无法执行 --enable-global")
        global_stamp = digest(global_src)
        for client_root in (codex_dir, agy_dir):
            dst = client_root / "AGENTS.md"
            marker = baseline_path(dst)
            baseline = read_baseline(marker)
            if os.path.lexists(dst):
                if is_reparse_or_link(dst) or not dst.is_file():
                    raise SyncError(f"全局指引目标不是普通文件: {dst}")
                cur_bytes = dst.read_bytes()
            else:
                cur_bytes = None
            is_blank = not (cur_bytes or b"").removeprefix(b"\xef\xbb\xbf").strip()
            if is_blank and not enable_global:
                # Intentional blank/missing opt-out: leave completely untouched.
                continue
            stamps = global_file_stamps(True, cur_bytes)
            if global_stamp in stamps:
                if baseline != global_stamp:
                    diffs.append(f"~ baseline {marker}")
                    actions.append((f"global-baseline:{client_root.name}", dst, marker, "file", cur_bytes, "file", cur_bytes, global_stamp))
                continue
            if not (enable_global and is_blank):
                if baseline is None or baseline not in stamps:
                    raise SyncError(f"全局 AGENTS.md 含未同步的本地内容，拒绝覆盖: {dst}")
            old_kind = "absent" if cur_bytes is None else "file"
            diffs.append(f"{'+' if cur_bytes is None else '~'} global {dst}")
            actions.append((f"global:{client_root.name}", dst, marker, old_kind, cur_bytes, "file", global_src, global_stamp))

        # 5. Standalone git-guard.py binary & global Git 2.56+ hook
        guard_src = (repo / "scripts/guard.py").read_bytes()
        guard_stamp = digest(guard_src)
        guard_marker = baseline_path(guard_dst)
        guard_base = read_baseline(guard_marker)
        if os.path.lexists(guard_dst):
            if is_reparse_or_link(guard_dst) or not guard_dst.is_file():
                raise SyncError(f"守卫脚本路径不是普通文件: {guard_dst}")
            cur_guard = guard_dst.read_bytes()
            cur_gstamp = digest(cur_guard)
            if cur_gstamp != guard_stamp:
                if guard_base is not None and guard_base != cur_gstamp:
                    raise SyncError(f"本地 git-guard.py 存在手改冲突: {guard_dst}")
                diffs.append(f"~ guard {guard_dst}")
                actions.append(("guard", guard_dst, guard_marker, "file", cur_guard, "file", guard_src, guard_stamp))
            elif guard_base != guard_stamp:
                diffs.append(f"~ baseline {guard_marker}")
                actions.append(("guard-baseline", guard_dst, guard_marker, "file", cur_guard, "file", guard_src, guard_stamp))
        else:
            diffs.append(f"+ guard {guard_dst}")
            actions.append(("guard", guard_dst, guard_marker, "absent", None, "file", guard_src, guard_stamp))

        hook_diffs = sync_git_hook(home, check=True, env=env, python_exe=python_exe)
        diffs.extend(hook_diffs)

    if check:
        return (1 if diffs else 0), diffs, None

    if not diffs:
        return 0, [], None

    # Persist full rollback snapshot before mutating any destination.
    backup_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    backup_dir = backups_root / backup_id
    records = []
    for label, dst, marker, old_kind, old_val, new_kind, new_val, new_stamp in actions:
        old_marker = marker.read_bytes() if (marker and os.path.lexists(marker)) else None
        records.append({
            "label": label,
            "path": str(dst),
            "marker": str(marker) if marker else None,
            "before": encode_entry(old_kind, old_val),
            "before_marker": base64.b64encode(old_marker).decode("ascii") if old_marker is not None else None,
            "after": encode_entry(new_kind, new_val),
            "after_stamp": new_stamp,
        })
    manifest_bytes = (json.dumps({"id": backup_id, "entries": records}, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    write_atomic(backup_dir / "manifest.json", manifest_bytes)

    # Apply filesystem changes and verify readback.
    for _, dst, marker, _, _, new_kind, new_val, new_stamp in actions:
        if new_kind == "absent":
            if os.path.lexists(dst):
                safe_replace_dir(None, dst) if dst.is_dir() else dst.unlink()
            if marker and os.path.lexists(marker):
                marker.unlink()
            if os.path.lexists(dst) or (marker and os.path.lexists(marker)):
                raise SyncError(f"清理退役目标后回读仍存在: {dst}")
        elif new_kind == "dir":
            safe_replace_dir(new_val, dst)
            assert isinstance(new_val, dict) and isinstance(new_stamp, str)
            if not trees_equal(read_tree(dst), new_val):
                raise SyncError(f"目录同步后回读不一致: {dst}")
            if marker:
                write_atomic(marker, new_stamp.encode("ascii"))
        elif new_kind == "file":
            assert isinstance(new_val, bytes) and isinstance(new_stamp, str)
            write_atomic(dst, new_val)
            if dst.read_bytes() != new_val:
                raise SyncError(f"文件同步后回读不一致: {dst}")
            if marker:
                write_atomic(marker, new_stamp.encode("ascii"))

    if not skills_only:
        sync_git_hook(home, check=False, env=env, python_exe=python_exe)

    return 0, diffs, backup_id


def rollback(
    backup_id: str,
    *,
    home: Path | None = None,
    check: bool = False,
) -> list[str]:
    """Restore files and skill directories from a backup manifest if untouched since sync."""
    home = (home or Path.home()).resolve()
    manifest_path = home / ".local/share/agent-workstation/0/backups" / backup_id / "manifest.json"
    if is_reparse_or_link(manifest_path) or not manifest_path.is_file():
        raise SyncError(f"未找到有效的备份清单: {manifest_path}")
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = doc.get("entries", [])
    if not entries:
        raise SyncError("备份清单为空")

    # Pre-verify no post-sync local edits occurred before restoring anything.
    restorations = []
    summary = []
    for item in entries:
        dst = Path(item["path"])
        marker = Path(item["marker"]) if item.get("marker") else None
        exp_kind, exp_val = decode_entry(item["after"])
        if exp_kind == "absent":
            if os.path.lexists(dst):
                raise SyncError(f"退役路径在同步后出现了新内容，拒绝回滚覆盖: {dst}")
        elif exp_kind == "dir":
            if not dst.is_dir() or not trees_equal(read_tree(dst), exp_val):
                raise SyncError(f"目录在同步后已被修改，保留现场: {dst}")
        elif exp_kind == "file":
            if not dst.is_file() or normalized(dst.read_bytes()) != normalized(exp_val):
                raise SyncError(f"文件在同步后已被修改，保留现场: {dst}")
        before_kind, before_val = decode_entry(item["before"])
        before_marker = base64.b64decode(item["before_marker"]) if item.get("before_marker") else None
        summary.append(f"rollback {item['label']} -> {before_kind} ({dst})")
        restorations.append((dst, marker, before_kind, before_val, before_marker))

    if check:
        return summary

    for dst, marker, before_kind, before_val, before_marker in reversed(restorations):
        if before_kind == "absent":
            if os.path.lexists(dst):
                safe_replace_dir(None, dst) if dst.is_dir() else dst.unlink()
        elif before_kind == "dir":
            safe_replace_dir(before_val, dst)
        elif before_kind == "file":
            write_atomic(dst, before_val)
        if marker:
            if before_marker is None:
                marker.unlink(missing_ok=True)
            else:
                write_atomic(marker, before_marker)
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
