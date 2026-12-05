"""Global multithreaded stdio MCP server delegating single & parallel batch tasks to local Codex CLI.

v1.3.1 (finalized):
- Absolute-path cross-request write lock (catches parent/child workspace collisions & Windows case-insensitivity
  while preserving disjoint parallel writes like frontend/ vs backend/).
- Uncapped default batch concurrency; duplicate task IDs rejected before dispatch.
- Shared request deadline (<= 560s, below MCP 600s) across queuing, Codex execution, and verification.
- Approved-only verify_cmd (shell=False, allowlist in settings.json, blocked for read-only roles).
- Reliable status handling (exceptions always force status='failed'; empty replies fail).
- Strict session_id registry (unknown or mismatched session_id rejected).
- Progressive disclosure: concise 1-line batch summaries; codex_get_result returns full summary + failure diagnostics.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
import uuid

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SETTINGS_FILE = PLUGIN_ROOT / "settings.json"
EFFORTS = ("low", "medium", "high", "xhigh", "max", "ultra")
SPEED_TIERS = {"standard": "default", "fast": "priority", "ultrafast": "ultrafast"}
SANDBOXES = ("workspace-write", "read-only")

DEFAULT_APPROVED_VERIFY_CMDS = [
    "python -B -m unittest",
    "python -m unittest",
    "pytest",
    "npm test",
    "pnpm test",
    "yarn test",
    "go test",
    "cargo test",
]
FORBIDDEN_SHELL_TOKENS = (";", "&&", "||", "|", "`", "$(", ">", "<", "\n", "\r")

TOOL_SINGLE = "codex_run_task"
TOOL_BATCH = "codex_run_batch"
TOOL_GET_RESULT = "codex_get_result"

MAX_BATCH_TASKS = 100
MAX_REQUEST_SECONDS = 560  # Strictly below MCP timeoutSeconds=600
MAX_SINGLE_SUMMARY_CHARS = 2000
MAX_BATCH_LINE_CHARS = 180
MAX_STORED_RUNS = 32

STDOUT_LOCK = threading.Lock()
STATE_LOCK = threading.Lock()

# Active write claims: {claim_id: set_of_normalized_absolute_paths}
ACTIVE_WRITE_CLAIMS = {}
# Session registry: {session_id: {"workspace": norm_ws_key, "agent": agent_name}}
SESSION_REGISTRY = {}
ACTIVE_SESSIONS = set()
# Stored batch full results: {run_id: {task_id: detail_dict}}
BATCH_STORE = {}
BATCH_STORE_ORDER = []


def _norm_abs(path_obj):
    s = Path(path_obj).resolve().as_posix().rstrip("/")
    return s.lower() if os.name == "nt" else s


def _norm_ws_key(ws_path):
    return _norm_abs(ws_path)


def _abs_claim_paths(ws, rel_hints):
    """Resolve relative hints against ws into normalized absolute paths (or ws root if empty)."""
    ws_resolved = Path(ws).resolve()
    if not rel_hints:
        return {_norm_abs(ws_resolved)}
    out = set()
    for h in rel_hints:
        if not isinstance(h, str) or not h.strip():
            continue
        p = Path(h.strip())
        target = p.resolve() if p.is_absolute() else (ws_resolved / p).resolve()
        if not (target == ws_resolved or target.is_relative_to(ws_resolved)):
            raise ValueError(f"files_hint 路径超出工作区范围：{h}")
        out.add(_norm_abs(target))
    return out or {_norm_abs(ws_resolved)}


def _paths_overlap(a, b):
    if a == b:
        return True
    return a.startswith(b + "/") or b.startswith(a + "/")


def _acquire_write_claim(ws, rel_hints, label):
    """Acquire an absolute-path-scoped write claim across all workspaces; raises ValueError on overlap."""
    claim_paths = _abs_claim_paths(ws, rel_hints)
    claim_id = f"{label}:{uuid.uuid4().hex[:8]}"
    with STATE_LOCK:
        for other_id, other_paths in ACTIVE_WRITE_CLAIMS.items():
            for p1 in claim_paths:
                for p2 in other_paths:
                    if _paths_overlap(p1, p2):
                        other_label = other_id.split(":", 1)[0]
                        raise ValueError(
                            f"并发写入冲突：当前任务 '{label}' ({p1}) 与运行中任务 '{other_label}' ({p2}) 存在路径重叠；请拆分为互不重叠的 files_hint 或等待完成"
                        )
        ACTIVE_WRITE_CLAIMS[claim_id] = claim_paths
    return claim_id


def _release_write_claim(claim_id):
    if not claim_id:
        return
    with STATE_LOCK:
        ACTIVE_WRITE_CLAIMS.pop(claim_id, None)


def _store_batch_details(run_id, details_map):
    with STATE_LOCK:
        BATCH_STORE[run_id] = details_map
        BATCH_STORE_ORDER.append(run_id)
        while len(BATCH_STORE_ORDER) > MAX_STORED_RUNS:
            old_id = BATCH_STORE_ORDER.pop(0)
            BATCH_STORE.pop(old_id, None)


TASK_COMMON_PROPS = {
    "task": {
        "type": "string",
        "minLength": 1,
        "maxLength": 12000,
        "description": "Clear goal, constraints, and acceptance criteria.",
    },
    "agent": {
        "type": "string",
        "minLength": 1,
        "maxLength": 64,
        "description": "Codex agent profile from ~/.codex/agents/<agent>.toml (e.g. 'worker', 'explorer', 'reviewer'). Defaults to 'worker'.",
    },
    "sandbox": {
        "type": "string",
        "enum": list(SANDBOXES),
        "description": "Optional sandbox override. Can only tighten (never elevate a read-only agent to workspace-write).",
    },
    "files_hint": {
        "type": "array",
        "items": {"type": "string", "minLength": 1},
        "maxItems": 20,
        "description": "Relative file/dir paths to inspect/own. Required and must be disjoint for concurrent write tasks.",
    },
    "verify_cmd": {
        "type": "string",
        "maxLength": 500,
        "description": "Optional approved project test entrypoint (must match settings.json approved_verify_cmds; workspace-write tasks only).",
    },
    "session_id": {
        "type": "string",
        "minLength": 1,
        "maxLength": 128,
        "description": "Explicit session_id from a prior receipt in this server session (must match workspace & agent).",
    },
    "model": {
        "type": "string",
        "description": "Override model ID only when explicitly requested (e.g. gpt-6.2-sol, gpt-6-luna).",
    },
    "reasoning_effort": {
        "type": "string",
        "enum": list(EFFORTS),
        "description": "Optional user-selected reasoning effort.",
    },
    "speed": {
        "type": "string",
        "enum": list(SPEED_TIERS),
        "description": "Only set when user specifies speed: standard, fast, or ultrafast.",
    },
    "timeout_seconds": {
        "type": "integer",
        "minimum": 30,
        "maximum": MAX_REQUEST_SECONDS,
        "description": f"Total time budget in seconds for Codex + verification (default 300, max {MAX_REQUEST_SECONDS}).",
    },
}

TOOL_SINGLE_DEF = {
    "name": TOOL_SINGLE,
    "description": (
        "Delegate a single task inside a local workspace directly to local Codex CLI, reusing "
        "~/.codex/agents/<agent>.toml. Supports absolute-path concurrent writes, strict session_id resume, "
        "approved-entrypoint verification, and workspace git observation."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "workspace": {
                "type": "string",
                "minLength": 1,
                "description": "Absolute path to the target project root directory.",
            },
            **TASK_COMMON_PROPS,
        },
        "required": ["workspace", "task"],
        "additionalProperties": False,
    },
}

TOOL_BATCH_DEF = {
    "name": TOOL_BATCH,
    "description": (
        "Run up to 100 independent Codex subtasks in parallel in ONE tool call (uncapped concurrency by default). "
        "Allows concurrent writes when each write task specifies disjoint files_hint (e.g. frontend/ vs backend/). "
        "All subtasks share one request deadline. Returns concise 1-line summaries; use codex_get_result(run_id, task_id) for full output & failure details."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "workspace": {
                "type": "string",
                "minLength": 1,
                "description": "Absolute path to the target project root directory.",
            },
            "tasks": {
                "type": "array",
                "minItems": 1,
                "maxItems": MAX_BATCH_TASKS,
                "items": {
                    "type": "object",
                    "properties": {
                        "id": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 64,
                            "description": "Unique short label for this subtask (e.g. 'frontend', 'backend'). Duplicates are rejected.",
                        },
                        **TASK_COMMON_PROPS,
                    },
                    "required": ["task"],
                    "additionalProperties": False,
                },
                "description": "List of independent subtasks to execute concurrently.",
            },
            "max_concurrency": {
                "type": "integer",
                "minimum": 1,
                "maximum": MAX_BATCH_TASKS,
                "description": "Optional concurrency limit. Omit for uncapped parallel execution; set 1 for serial execution.",
            },
            "timeout_seconds": {
                "type": "integer",
                "minimum": 30,
                "maximum": MAX_REQUEST_SECONDS,
                "description": f"Shared deadline budget in seconds for the entire batch (default 480, max {MAX_REQUEST_SECONDS}).",
            },
        },
        "required": ["workspace", "tasks"],
        "additionalProperties": False,
    },
}

TOOL_GET_RESULT_DEF = {
    "name": TOOL_GET_RESULT,
    "description": "Fetch the full summary and failure/verification details of a subtask from a previous codex_run_batch call.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "run_id": {"type": "string", "minLength": 1, "description": "run_id returned by codex_run_batch."},
            "task_id": {"type": "string", "minLength": 1, "description": "Subtask id to inspect."},
        },
        "required": ["run_id", "task_id"],
        "additionalProperties": False,
    },
}


def load_settings():
    settings = {
        "defaults_from": "worker",
        "model": None,
        "reasoning_effort": None,
        "speed": None,
        "allowed_roots": None,
        "approved_verify_cmds": list(DEFAULT_APPROVED_VERIFY_CMDS),
    }
    if SETTINGS_FILE.is_file():
        loaded = json.loads(SETTINGS_FILE.read_text("utf-8-sig"))
        allowed_keys = {"model", "reasoning_effort", "speed", "defaults_from", "allowed_roots", "approved_verify_cmds"}
        if not isinstance(loaded, dict) or set(loaded) - allowed_keys:
            raise ValueError("settings.json 包含不支持的字段")
        settings.update(loaded)
    return settings


def validate_workspace(raw_path):
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ValueError("workspace 必须是非空的绝对目录路径")
    path = Path(raw_path.strip())
    if not path.is_absolute():
        raise ValueError("workspace 必须是绝对路径")
    if not path.exists() or not path.is_dir():
        raise ValueError(f"workspace 目录不存在：{raw_path}")
    resolved = path.resolve()
    if resolved.parent == resolved:
        raise ValueError("安全限制：不允许将磁盘根目录作为 workspace")
    home = Path.home().resolve()
    if resolved == home:
        raise ValueError("安全限制：不允许将用户主目录根路径作为 workspace")

    blocked_dirs = [home / ".gemini", home / ".codex"]
    if os.name == "nt":
        for env_var in ("WINDIR", "ProgramFiles", "ProgramFiles(x86)"):
            val = os.environ.get(env_var)
            if val:
                blocked_dirs.append(Path(val).resolve())
    for bdir in blocked_dirs:
        if resolved == bdir or resolved.is_relative_to(bdir):
            raise ValueError(f"安全限制：不允许将系统或配置目录作为 workspace：{resolved}")

    settings = load_settings()
    roots = settings.get("allowed_roots")
    if roots is not None:
        if not isinstance(roots, list) or not all(isinstance(r, str) and r.strip() for r in roots):
            raise ValueError("settings.json 中 allowed_roots 必须是目录路径列表")
        if not any(resolved == Path(r).resolve() or resolved.is_relative_to(Path(r).resolve()) for r in roots):
            raise ValueError(f"安全限制：workspace 不在 settings.json 的 allowed_roots 允许范围内：{resolved}")
    return resolved


def validate_verify_cmd(verify_cmd, sandbox):
    if verify_cmd is None:
        return None
    if not isinstance(verify_cmd, str) or len(verify_cmd.strip()) > 500:
        raise ValueError("verify_cmd 必须是 <=500 字符的字符串")
    cmd = verify_cmd.strip()
    if not cmd:
        return None
    if sandbox == "read-only":
        raise ValueError("权限拒绝：只读角色不允许触发自动验收命令 verify_cmd")
    if any(tok in cmd for tok in FORBIDDEN_SHELL_TOKENS):
        raise ValueError("安全限制：verify_cmd 禁止包含管道、重定向或命令拼接符号")

    settings = load_settings()
    approved = settings.get("approved_verify_cmds") or []
    if not isinstance(approved, list) or not all(isinstance(x, str) and x.strip() for x in approved):
        raise ValueError("settings.json 中 approved_verify_cmds 格式无效")

    argv = shlex.split(cmd, posix=(os.name != "nt"))
    if not argv:
        raise ValueError("verify_cmd 不能为空")
    for prefix in approved:
        p_argv = shlex.split(prefix.strip(), posix=(os.name != "nt"))
        if len(argv) >= len(p_argv) and [x.lower() for x in argv[: len(p_argv)]] == [x.lower() for x in p_argv]:
            return argv
    raise ValueError(f"未批准的验收命令：{cmd}（仅允许 settings.json 的 approved_verify_cmds 白名单前缀）")


def find_codex_cli():
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    cfg = home / "config.toml"
    if cfg.is_file():
        try:
            m = re.search(r"CODEX_CLI_PATH\s*=\s*['\"]([^'\"]+codex\.exe)['\"]", cfg.read_text("utf-8-sig", errors="replace"), re.I)
            if m and Path(m[1]).is_file():
                return m[1]
        except OSError:
            pass
    return shutil.which("codex.exe") or shutil.which("codex.cmd")


def kill_process_tree(proc):
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
        )
    else:
        proc.kill()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass


def load_agent_profile(agent_name):
    if not isinstance(agent_name, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", agent_name):
        raise ValueError("agent 名称格式无效")
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    agent_file = home / "agents" / f"{agent_name}.toml"
    if not agent_file.is_file():
        if agent_name == "worker":
            return {}
        raise ValueError(f"找不到 Codex 角色配置：{agent_file}")
    return tomllib.loads(agent_file.read_text("utf-8-sig"))


def banner_value(log, field):
    header = re.search(r"(?ms)^OpenAI Codex [^\n]*\n-{4,}\r?\n(.*?)^-{4,}\r?$", log)
    m = re.search(r"(?m)^" + re.escape(field) + r":[ \t]*([^\r\n]+)", header[1]) if header else None
    return m[1].strip() if m else "未确认"


def diagnostic(log):
    patterns = [
        ("账户或额度", r"unauthorized|quota|usage limit|429 too many|please log in"),
        ("Windows 权限", r"access is denied|permission denied|os error 5|EPERM|EACCES|拒绝访问"),
        ("网络连接", r"connect|transport|dns|network|proxy|TLS"),
        ("启动路径", r"cannot find|not recognized|not found|不是内部|找不到"),
        ("配置或沙箱", r"sandbox|config|provisioning"),
        ("会话不存在", r"no session|session.*not found|could not find session"),
    ]
    return next((label for label, pattern in patterns if re.search(pattern, log, re.I)), "未知")


def resolve_execution_config(agent_name, sandbox, model, effort, speed):
    settings = load_settings()
    profile = load_agent_profile(agent_name) if settings.get("defaults_from") == "worker" or agent_name != "worker" else {}

    eff_model = model if model is not None else settings.get("model")
    eff_effort = effort if effort is not None else settings.get("reasoning_effort")
    eff_speed = speed if speed is not None else settings.get("speed")

    if eff_model is None:
        eff_model = profile.get("model")
    if eff_effort is None:
        eff_effort = profile.get("model_reasoning_effort")
    if eff_speed is None:
        tier = profile.get("service_tier")
        eff_speed = {"default": "standard", "priority": "fast"}.get(tier, tier)

    prof_sb = profile.get("sandbox_mode")
    base_sb = prof_sb if prof_sb in SANDBOXES else "workspace-write"
    if sandbox is None:
        eff_sandbox = base_sb
    else:
        if sandbox not in SANDBOXES:
            raise ValueError("sandbox 只接受 workspace-write 或 read-only")
        if base_sb == "read-only" and sandbox == "workspace-write":
            raise ValueError(f"权限拒绝：角色 '{agent_name}' 在配置中为只读（read-only），禁止提权为 workspace-write")
        eff_sandbox = sandbox

    flags = []
    if eff_model is not None:
        if not isinstance(eff_model, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,99}", eff_model):
            raise ValueError("请使用实际模型 ID，例如 gpt-6.2-sol")
        flags.extend(["--model", eff_model])
    if eff_effort is not None:
        if eff_effort not in EFFORTS:
            raise ValueError("思考深度可选 " + ", ".join(EFFORTS))
        flags.extend(["-c", "model_reasoning_effort=" + eff_effort])
    if eff_speed is not None:
        if not isinstance(eff_speed, str) or eff_speed not in SPEED_TIERS:
            raise ValueError("速度可选 " + ", ".join(SPEED_TIERS))
        flags.extend(["-c", "service_tier=" + SPEED_TIERS[eff_speed]])

    dev_instructions = str(profile.get("developer_instructions") or "").strip()
    return flags, eff_speed, eff_sandbox, dev_instructions


def _parse_git_porcelain_z(raw_bytes):
    tokens = raw_bytes.split(b"\x00")
    entries = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        i += 1
        if len(tok) < 4:
            continue
        code = tok[:2].decode("ascii", "replace")
        path1 = tok[3:].decode("utf-8", "replace")
        if code[0] in ("R", "C") and i < len(tokens):
            i += 1
        entries.append((code, path1))
    return entries


def git_snapshot(ws):
    git = shutil.which("git")
    if not git:
        return False, set()
    try:
        chk = subprocess.run(
            [git, "rev-parse", "--is-inside-work-tree"],
            cwd=ws, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=5,
        )
        if chk.returncode != 0 or chk.stdout.strip().lower() != "true":
            return False, set()
        st = subprocess.run(
            [git, "status", "--porcelain", "-z"],
            cwd=ws, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10,
        )
        return True, set(_parse_git_porcelain_z(st.stdout))
    except (OSError, subprocess.SubprocessError):
        return False, set()


def git_workspace_observation(ws, before_entries):
    git = shutil.which("git")
    if not git:
        return [], ""
    try:
        st = subprocess.run(
            [git, "status", "--porcelain", "-z"],
            cwd=ws, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10,
        )
        after_entries = _parse_git_porcelain_z(st.stdout)
        changed = [e[1] for e in after_entries if e not in before_entries]
        if not changed and after_entries:
            changed = [e[1] for e in after_entries]
        diff = subprocess.run(
            [git, "diff", "--stat"],
            cwd=ws, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", timeout=10,
        )
        stat_text = diff.stdout.strip()
        if len(stat_text) > 1200:
            stat_text = stat_text[:1200] + "\n...(truncated)"
        return changed, stat_text
    except (OSError, subprocess.SubprocessError):
        return [], ""


def run_verify_argv(ws, argv, remaining_seconds):
    """Execute approved verify_cmd directly (shell=False) within remaining deadline."""
    if remaining_seconds <= 1:
        return "verify_failed", -1, "请求剩余时间不足，无法执行自动验收"
    exe = shutil.which(argv[0]) or argv[0]
    proc = subprocess.Popen(
        [exe, *argv[1:]], cwd=ws, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    try:
        out_bytes, _ = proc.communicate(timeout=remaining_seconds)
    except subprocess.TimeoutExpired:
        kill_process_tree(proc)
        return "verify_failed", -1, f"verify_cmd 超出共享截止时间（剩余 {int(remaining_seconds)}s）"
    text = out_bytes.decode("utf-8", "replace").strip()
    lines = text.splitlines()
    if len(lines) > 25:
        text = "\n".join(lines[-25:])
    if len(text) > 1200:
        text = text[-1200:]
    status = "verified" if proc.returncode == 0 else "verify_failed"
    return status, proc.returncode, text


def build_prompt(agent_name, dev_instructions, task, sandbox, files_hint, scoped_write):
    parts = []
    if dev_instructions:
        parts.append(dev_instructions)
    parts.append("请直接调用终端/文件工具访问工作区文件完成任务，不要等待外部贴出文件内容。")
    if files_hint:
        if scoped_write and sandbox == "workspace-write":
            parts.append("【严格修改范围】本次为并发写入任务，你只允许修改以下路径内的文件，禁止改动范围外文件：" + ", ".join(files_hint))
        else:
            parts.append("优先查看/负责路径：" + ", ".join(files_hint))
    parts.append(task.strip())
    return "\n\n".join(parts)


def make_one_line(text, limit=MAX_BATCH_LINE_CHARS):
    clean = re.sub(r"\s+", " ", text or "").strip()
    if len(clean) <= limit:
        return clean
    return clean[: limit - 1] + "…"


def run_task(
    workspace,
    task,
    agent="worker",
    sandbox=None,
    files_hint=None,
    verify_cmd=None,
    session_id=None,
    model=None,
    reasoning_effort=None,
    speed=None,
    timeout_seconds=300,
    collect_git=True,
    task_id=None,
    pre_claimed=False,
    scoped_write=False,
    deadline=None,
):
    receipt = {
        "executor": "Codex CLI",
        "agent": agent,
        "status": "failed",
        "verification_status": "unverified",
        "workspace": str(workspace),
        "sandbox": sandbox or "auto",
        "model": "未确认",
        "reasoning_effort": "未确认",
        "requested_speed": "继承 CLI",
        "cli_service_tier": "未确认",
    }
    if task_id is not None:
        receipt["id"] = task_id

    claim_id = None
    locked_sid = None
    try:
        ws = validate_workspace(workspace)
        ws_key = _norm_ws_key(ws)
        receipt["workspace"] = str(ws)

        if not isinstance(task, str) or not 0 < len(task.strip()) <= 12000:
            raise ValueError("task 必须是 1~12000 字符的非空字符串")
        if not isinstance(timeout_seconds, int) or not 30 <= timeout_seconds <= MAX_REQUEST_SECONDS:
            raise ValueError(f"timeout_seconds 必须是 30~{MAX_REQUEST_SECONDS} 之间的整数")

        eff_deadline = deadline if deadline is not None else (time.monotonic() + timeout_seconds)
        if eff_deadline - time.monotonic() <= 1:
            raise ValueError("超出共享请求截止时间，未启动 Codex")

        if files_hint is not None:
            if not isinstance(files_hint, list) or len(files_hint) > 20 or not all(isinstance(x, str) and x.strip() for x in files_hint):
                raise ValueError("files_hint 必须是最多 20 项的非空字符串列表")
            files_hint = [x.strip() for x in files_hint]
        if session_id is not None:
            if not isinstance(session_id, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", session_id.strip()):
                raise ValueError("session_id 格式无效")
            session_id = session_id.strip()

        flags, eff_speed, eff_sandbox, dev_instructions = resolve_execution_config(
            agent, sandbox, model, reasoning_effort, speed
        )
        receipt["sandbox"] = eff_sandbox
        receipt["requested_speed"] = eff_speed or "继承 CLI"

        verify_argv = validate_verify_cmd(verify_cmd, eff_sandbox)

        # Strict session_id check: unknown sessions are rejected
        if session_id:
            with STATE_LOCK:
                if session_id in ACTIVE_SESSIONS:
                    raise ValueError(f"会话冲突：session_id '{session_id}' 正在被另一个请求使用，禁止并发续写")
                meta = SESSION_REGISTRY.get(session_id)
                if not meta:
                    raise ValueError(f"未知会话 ID：'{session_id}' 未在当前服务中登记，拒绝续聊")
                if meta["workspace"] != ws_key or meta["agent"] != agent:
                    raise ValueError(
                        f"会话不匹配：session_id '{session_id}' 绑定于角色 '{meta['agent']}' 与原工作区，不能跨项目/跨角色续聊"
                    )
                ACTIVE_SESSIONS.add(session_id)
                locked_sid = session_id

        # Acquire absolute-path write lock unless already claimed by run_batch
        if eff_sandbox == "workspace-write" and not pre_claimed:
            claim_id = _acquire_write_claim(ws, files_hint, task_id or agent)

        cli = find_codex_cli()
        if not cli:
            raise ValueError("找不到本机 Codex CLI（codex.exe / codex.cmd）")

        is_git, before_git = git_snapshot(ws) if collect_git else (False, set())
        prompt = build_prompt(agent, dev_instructions, task, eff_sandbox, files_hint, scoped_write)

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            last_file = folder / "last.txt"

            if session_id:
                cmd = [
                    cli, "exec", "resume", *flags,
                    "-c", f"sandbox_mode={eff_sandbox}",
                    "--skip-git-repo-check",
                    "-o", str(last_file),
                    session_id,
                    "-",
                ]
                receipt["resumed"] = True
            else:
                cmd = [
                    cli, "exec", *flags,
                    "-C", str(ws),
                    "--sandbox", eff_sandbox,
                    "--skip-git-repo-check",
                    "--color", "never",
                    "-o", str(last_file),
                    "-",
                ]

            rem_for_codex = eff_deadline - time.monotonic()
            if rem_for_codex <= 1:
                raise ValueError("超出共享请求截止时间，未启动 Codex")

            with tempfile.TemporaryFile() as stderr_file:
                proc = subprocess.Popen(
                    cmd, cwd=ws, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=stderr_file,
                )
                try:
                    proc.communicate(input=prompt.encode("utf-8"), timeout=rem_for_codex)
                except subprocess.TimeoutExpired:
                    kill_process_tree(proc)
                    stderr_file.seek(0)
                    log = stderr_file.read(8000).decode("utf-8", "replace")
                    receipt["model"] = banner_value(log, "model")
                    receipt["reasoning_effort"] = banner_value(log, "reasoning effort")
                    receipt["cli_service_tier"] = banner_value(log, "service tier")
                    raise ValueError("Codex 超出共享请求截止时间，已终止子进程树")

                stderr_file.seek(0)
                log = stderr_file.read(8000).decode("utf-8", "replace")
                receipt["model"] = banner_value(log, "model")
                receipt["reasoning_effort"] = banner_value(log, "reasoning effort")
                receipt["cli_service_tier"] = banner_value(log, "service tier")
                sid = banner_value(log, "session id")
                if sid != "未确认":
                    receipt["session_id"] = sid
                    with STATE_LOCK:
                        SESSION_REGISTRY[sid] = {"workspace": ws_key, "agent": agent}
                receipt["cli_exit_code"] = proc.returncode
                if proc.returncode:
                    receipt["diagnostic"] = diagnostic(log)
                    raise ValueError("Codex 执行失败，请核对登录、额度、网络、会话 ID 或沙箱权限")

            if not last_file.is_file():
                raise ValueError("Codex 未生成最终回复文件")

            raw_reply = last_file.read_text(encoding="utf-8", errors="replace").strip()
            if not raw_reply:
                raise ValueError("Codex 返回空回复，视为执行失败")

            receipt["full_summary"] = raw_reply
            receipt["summary"] = (
                raw_reply[:MAX_SINGLE_SUMMARY_CHARS] + "\n...(truncated)"
                if len(raw_reply) > MAX_SINGLE_SUMMARY_CHARS
                else raw_reply
            )
            receipt["status"] = "blocked" if raw_reply.startswith("[BLOCKED]") else "completed"

            # Server-side verification using remaining shared deadline
            if verify_argv and receipt["status"] == "completed":
                rem_for_verify = eff_deadline - time.monotonic()
                v_status, v_code, v_out = run_verify_argv(ws, verify_argv, rem_for_verify)
                receipt["verification_status"] = v_status
                receipt["verify_exit_code"] = v_code
                if v_out:
                    receipt["verify_output"] = v_out
                if v_status == "verify_failed":
                    receipt["status"] = "failed"
                    receipt["error"] = f"verify_cmd 验收失败（退出码 {v_code}）"

            if is_git:
                obs_files, diff_stat = git_workspace_observation(ws, before_git)
                if obs_files:
                    receipt["workspace_git_changed_files"] = obs_files
                if diff_stat:
                    receipt["workspace_git_diff_stat"] = diff_stat
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        receipt["status"] = "failed"
        receipt["error"] = str(exc)
    finally:
        if locked_sid:
            with STATE_LOCK:
                ACTIVE_SESSIONS.discard(locked_sid)
        _release_write_claim(claim_id)

    return receipt


def run_batch(workspace, tasks, max_concurrency=None, timeout_seconds=480):
    t0 = time.monotonic()
    ws = validate_workspace(workspace)

    if not isinstance(tasks, list) or not 1 <= len(tasks) <= MAX_BATCH_TASKS:
        raise ValueError(f"tasks 必须是 1~{MAX_BATCH_TASKS} 项的列表")
    if not isinstance(timeout_seconds, int) or not 30 <= timeout_seconds <= MAX_REQUEST_SECONDS:
        raise ValueError(f"timeout_seconds 必须是 30~{MAX_REQUEST_SECONDS} 之间的整数")
    if max_concurrency is None:
        workers = len(tasks)
    elif isinstance(max_concurrency, int) and 1 <= max_concurrency <= MAX_BATCH_TASKS:
        workers = min(max_concurrency, len(tasks))
    else:
        raise ValueError(f"max_concurrency 必须是 1~{MAX_BATCH_TASKS} 之间的整数")

    batch_deadline = t0 + timeout_seconds
    serial_mode = workers == 1
    prepared = []
    write_items = []
    seen_ids = set()
    allowed_item_keys = set(TASK_COMMON_PROPS) | {"id"}

    for idx, item in enumerate(tasks):
        if not isinstance(item, dict) or set(item) - allowed_item_keys or "task" not in item:
            raise ValueError(f"第 {idx + 1} 个子任务参数无效")
        label = item.get("id") or f"task-{idx + 1}"
        if label in seen_ids:
            raise ValueError(f"批次包含重复的任务 id：'{label}'，派发前已拒绝")
        seen_ids.add(label)

        agent = item.get("agent", "worker")
        _, _, eff_sandbox, _ = resolve_execution_config(
            agent, item.get("sandbox"), item.get("model"), item.get("reasoning_effort"), item.get("speed")
        )
        validate_verify_cmd(item.get("verify_cmd"), eff_sandbox)

        hints = item.get("files_hint") or []
        if eff_sandbox == "workspace-write":
            write_items.append((idx, label, hints))
        prepared.append((idx, label, item, eff_sandbox, hints))

    parallel_writes = (not serial_mode) and len(write_items) >= 2
    if parallel_writes:
        for _, label, hints in write_items:
            if not hints:
                raise ValueError(
                    f"并发写入缺少边界：子任务 '{label}' 未指定 files_hint。多个写任务并发时必须各自指定互不重叠的 files_hint，或设 max_concurrency=1 串行执行"
                )

    claimed_ids = []
    try:
        if not serial_mode:
            for _, label, hints in write_items:
                claimed_ids.append(_acquire_write_claim(ws, hints, label))

        is_git, before_git = git_snapshot(ws)
        results = [None] * len(prepared)
        details_map = {}

        def _exec_one(entry):
            idx, label, item, _, _ = entry
            item_budget = item.get("timeout_seconds", timeout_seconds)
            item_deadline = min(batch_deadline, time.monotonic() + item_budget)
            rec = run_task(
                workspace=str(ws),
                task=item["task"],
                agent=item.get("agent", "worker"),
                sandbox=item.get("sandbox"),
                files_hint=item.get("files_hint"),
                verify_cmd=item.get("verify_cmd"),
                session_id=item.get("session_id"),
                model=item.get("model"),
                reasoning_effort=item.get("reasoning_effort"),
                speed=item.get("speed"),
                timeout_seconds=min(item_budget, MAX_REQUEST_SECONDS),
                collect_git=False,
                task_id=label,
                pre_claimed=not serial_mode,
                scoped_write=parallel_writes,
                deadline=item_deadline,
            )
            full_text = rec.pop("full_summary", "")
            compact = {
                "id": label,
                "agent": rec["agent"],
                "status": rec["status"],
                "verification_status": rec["verification_status"],
                "model": rec["model"],
                "reasoning_effort": rec["reasoning_effort"],
                "requested_speed": rec["requested_speed"],
                "summary": make_one_line(rec.get("summary", "") or rec.get("error", "")),
            }
            if "session_id" in rec:
                compact["session_id"] = rec["session_id"]
            if "error" in rec:
                compact["error"] = rec["error"]
            if "verify_exit_code" in rec:
                compact["verify_exit_code"] = rec["verify_exit_code"]

            # Store rich detail record (including failure & verification diagnostics) for progressive disclosure
            detail = {
                "status": rec["status"],
                "verification_status": rec["verification_status"],
                "full_summary": full_text,
            }
            for k in ("error", "diagnostic", "cli_exit_code", "verify_exit_code", "verify_output"):
                if k in rec:
                    detail[k] = rec[k]
            return idx, label, compact, detail

        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(_exec_one, entry) for entry in prepared]
            for fut in as_completed(futures):
                idx, label, compact, detail = fut.result()
                results[idx] = compact
                details_map[label] = detail
    finally:
        for cid in claimed_ids:
            _release_write_claim(cid)

    run_id = uuid.uuid4().hex[:10]
    _store_batch_details(run_id, details_map)

    failed = sum(1 for r in results if r["status"] == "failed")
    blocked = sum(1 for r in results if r["status"] == "blocked")
    overall = "failed" if failed == len(results) else ("partial" if (failed or blocked) else "completed")

    batch_receipt = {
        "executor": "Codex CLI (batch)",
        "run_id": run_id,
        "status": overall,
        "workspace": str(ws),
        "total": len(results),
        "concurrency": workers,
        "elapsed_seconds": round(time.monotonic() - t0, 2),
        "failed": failed,
        "blocked": blocked,
        "results": results,
        "detail_hint": "如需查看某子任务完整输出或失败诊断，请调用 codex_get_result(run_id, task_id)",
    }
    if is_git:
        obs_files, diff_stat = git_workspace_observation(ws, before_git)
        if obs_files:
            batch_receipt["workspace_git_changed_files"] = obs_files
        if diff_stat:
            batch_receipt["workspace_git_diff_stat"] = diff_stat
    return batch_receipt


def dispatch(method, params):
    if method == "initialize":
        versions = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
        requested = params.get("protocolVersion")
        return {
            "protocolVersion": requested if requested in versions else versions[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "codex-worker", "version": "1.3.1"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL_SINGLE_DEF, TOOL_BATCH_DEF, TOOL_GET_RESULT_DEF]}
    if method != "tools/call":
        raise LookupError()

    name = params.get("name")
    args = params.get("arguments", {})
    if not isinstance(args, dict):
        raise ValueError("Invalid arguments")

    if name == TOOL_SINGLE:
        allowed = set(TASK_COMMON_PROPS) | {"workspace"}
        if set(args) - allowed or "workspace" not in args or "task" not in args:
            raise ValueError("Invalid arguments for codex_run_task")
        receipt = run_task(
            workspace=args["workspace"],
            task=args["task"],
            agent=args.get("agent", "worker"),
            sandbox=args.get("sandbox"),
            files_hint=args.get("files_hint"),
            verify_cmd=args.get("verify_cmd"),
            session_id=args.get("session_id"),
            model=args.get("model"),
            reasoning_effort=args.get("reasoning_effort"),
            speed=args.get("speed"),
            timeout_seconds=args.get("timeout_seconds", 300),
        )
        receipt.pop("full_summary", None)
        return {
            "content": [{"type": "text", "text": json.dumps(receipt, ensure_ascii=False)}],
            "isError": receipt["status"] == "failed",
        }

    if name == TOOL_BATCH:
        allowed = {"workspace", "tasks", "max_concurrency", "timeout_seconds"}
        if set(args) - allowed or "workspace" not in args or "tasks" not in args:
            raise ValueError("Invalid arguments for codex_run_batch")
        try:
            receipt = run_batch(
                workspace=args["workspace"],
                tasks=args["tasks"],
                max_concurrency=args.get("max_concurrency"),
                timeout_seconds=args.get("timeout_seconds", 480),
            )
            is_err = receipt["status"] == "failed"
        except (OSError, ValueError, KeyError, TypeError) as exc:
            receipt = {"executor": "Codex CLI (batch)", "status": "failed", "error": str(exc)}
            is_err = True
        return {
            "content": [{"type": "text", "text": json.dumps(receipt, ensure_ascii=False)}],
            "isError": is_err,
        }

    if name == TOOL_GET_RESULT:
        if set(args) != {"run_id", "task_id"}:
            raise ValueError("Invalid arguments for codex_get_result")
        with STATE_LOCK:
            run_map = BATCH_STORE.get(args["run_id"])
            detail = run_map.get(args["task_id"]) if run_map else None
        if detail is None:
            payload = {"status": "not_found", "error": "找不到对应的 run_id 或 task_id（可能已过期或服务已重启）"}
            return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}], "isError": True}
        payload = {"run_id": args["run_id"], "task_id": args["task_id"], **detail}
        return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}], "isError": False}

    raise ValueError("Unknown tool")


def _write_response(rid, response):
    out = {"jsonrpc": "2.0", "id": rid, **response}
    payload = (json.dumps(out, ensure_ascii=False) + "\n").encode("utf-8")
    with STDOUT_LOCK:
        sys.stdout.buffer.write(payload)
        sys.stdout.buffer.flush()


def _handle_message(msg):
    rid = msg["id"]
    try:
        result = dispatch(msg["method"], msg.get("params", {}))
        response = {"result": result}
    except LookupError:
        response = {"error": {"code": -32601, "message": "Unknown method"}}
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        response = {"error": {"code": -32602, "message": str(exc)}}
    _write_response(rid, response)


def main():
    threads = []
    for line in sys.stdin.buffer:
        if not line.strip():
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            _write_response(None, {"error": {"code": -32700, "message": str(exc)}})
            continue
        if "id" not in msg:
            continue
        if msg.get("method") == "tools/call":
            t = threading.Thread(target=_handle_message, args=(msg,), daemon=False)
            t.start()
            threads.append(t)
        else:
            _handle_message(msg)
    for t in threads:
        t.join()


if __name__ == "__main__":
    main()
