"""Install the global rules, Codex agent roles and the Git guard hook on this machine.

Default mode (non-destructive):
- Syncs AGENTS.md, agents/*.toml, rules/default.rules and hooks/git_guard.py to ~/.codex and ~/.gemini/config
- Syncs AGENTS.md to ~/.claude/CLAUDE.md when ~/.claude exists
- Adds the git_guard PreToolUse entry into hooks.json without removing user hooks

Optional --tune-codex mode:
- Tunes ~/.codex/config.toml (disables redundant plugins & auto-memories, enables multi_agent_v2 & powershell_shell_version, sets default subagent effort to medium)
- Strips global per-edit/stop Impeccable hooks from ~/.codex/hooks.json (preserving any other hooks in the same group)
- Always creates a .bak backup before modifying existing config.toml or hooks.json
"""
import argparse
import json
import re
import shutil
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOME = Path.home()
CODEX = HOME / ".codex"
AGY = HOME / ".gemini" / "config"
CLAUDE = HOME / ".claude"
GUARD = "git_guard.py"

DISABLE_PLUGINS = [
    "chrome@openai-bundled",
    "computer-use@openai-bundled",
    "documents@openai-primary-runtime",
    "pdf@openai-primary-runtime",
    "spreadsheets@openai-primary-runtime",
    "presentations@openai-primary-runtime",
    "template-creator@openai-primary-runtime",
]
FEATURES = {
    "memories": "false",
    "multi_agent_v2": "true",
    "powershell_shell_version": "true",
    "suppress_model_change_announcements": "true",
}
MEMORIES = {
    "generate_memories": "false",
    "use_memories": "false",
}
AGENTS_DEFAULTS = {
    "max_concurrent_threads_per_session": "6",
    "default_subagent_model": '"gpt-6.2-sol"',
    "default_subagent_reasoning_effort": '"medium"',
}


def norm(p: Path) -> bytes:
    return p.read_bytes().replace(b"\r\n", b"\n") if p.exists() else b""


def backup_once(path: Path, *, directory: Path | None = None) -> None:
    if path.is_file():
        bak = (directory or path.parent) / (path.name + ".bak")
        if not bak.exists():
            shutil.copyfile(path, bak)


def set_toml_section_keys(text: str, section: str, kv: dict[str, str]) -> str:
    eol = "\r\n" if "\r\n" in text else "\n"
    header = f"[{section}]"
    if header not in text:
        block = eol.join([header, *(f"{k} = {v}" for k, v in kv.items())])
        return text.rstrip() + eol + eol + block + eol
    lines = text.splitlines()
    out, in_sec, seen = [], False, set()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if in_sec:
                for k, v in kv.items():
                    if k not in seen:
                        out.append(f"{k} = {v}")
                in_sec = False
            if stripped == header:
                in_sec = True
        elif in_sec and "=" in stripped and not stripped.startswith("#"):
            key = stripped.split("=", 1)[0].strip()
            if key in kv:
                line = f"{key} = {kv[key]}"
                seen.add(key)
        out.append(line)
    if in_sec:
        for k, v in kv.items():
            if k not in seen:
                out.append(f"{k} = {v}")
    return eol.join(out) + eol


def tune_codex_config(text: str) -> str:
    for plug in DISABLE_PLUGINS:
        text = re.sub(
            rf'(\[plugins\."{re.escape(plug)}"\]\r?\n)enabled\s*=\s*true',
            r"\1enabled = false",
            text,
        )
    flat_features = {}
    for k, v in FEATURES.items():
        subtable = f"features.{k}"
        if f"[{subtable}]" in text:
            text = set_toml_section_keys(text, subtable, {"enabled": v})
        else:
            flat_features[k] = v
    if flat_features:
        text = set_toml_section_keys(text, "features", flat_features)
    text = set_toml_section_keys(text, "memories", MEMORIES)
    text = set_toml_section_keys(text, "agents", AGENTS_DEFAULTS)
    tomllib.loads(text)
    return text


def copies(codex_dir: Path = CODEX, agy_dir: Path = AGY, claude_dir: Path = CLAUDE) -> list[tuple[Path, Path]]:
    pairs = [(REPO / "AGENTS.md", codex_dir / "AGENTS.md"), (REPO / "AGENTS.md", agy_dir / "AGENTS.md")]
    if claude_dir.is_dir():
        pairs.append((REPO / "AGENTS.md", claude_dir / "CLAUDE.md"))
    pairs += [(p, codex_dir / "agents" / p.name) for p in sorted((REPO / "agents").glob("*.toml"))]
    pairs += [(REPO / "hooks" / GUARD, codex_dir / "hooks" / GUARD), (REPO / "hooks" / GUARD, agy_dir / "hooks" / GUARD)]
    pairs += [(REPO / "rules" / "default.rules", codex_dir / "rules" / "default.rules")]
    plugin_src = REPO / "plugins" / "codex-worker"
    if plugin_src.is_dir():
        for p in sorted(plugin_src.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc" and p.name != "mcp_config.json":
                pairs.append((p, agy_dir / "plugins" / "codex-worker" / p.relative_to(plugin_src)))
    return pairs


def codex_worker_mcp_config(agy_dir: Path, python_exe: str | None = None) -> str:
    server_path = agy_dir.resolve() / "plugins" / "codex-worker" / "server" / "codex_worker_mcp.py"
    payload = {
        "mcpServers": {
            "codex-worker": {
                "command": python_exe or sys.executable,
                "args": ["-B", str(server_path)],
                "timeoutSeconds": 600,
            }
        }
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def codex_hooks(data: dict, codex_dir: Path = CODEX, strip_impeccable: bool = False) -> bool:
    hooks = data.setdefault("hooks", {})
    changed = False
    if strip_impeccable:
        for evt in ("PostToolUse", "Stop"):
            if evt in hooks:
                new_groups = []
                for g in hooks[evt]:
                    inner = g.get("hooks", [])
                    kept_inner = [
                        h for h in inner
                        if "impeccable" not in (h.get("command", "") + h.get("commandWindows", "")).lower()
                    ]
                    if len(kept_inner) != len(inner):
                        changed = True
                    if kept_inner:
                        new_groups.append({**g, "hooks": kept_inner})
                if new_groups:
                    hooks[evt] = new_groups
                else:
                    del hooks[evt]
    groups = hooks.setdefault("PreToolUse", [])
    wanted_matcher = "Bash|shell|exec_command|local_shell|exec|code_mode_exec"
    for g in groups:
        for h in g.get("hooks", []):
            if GUARD in h.get("command", "") + h.get("commandWindows", ""):
                if g.get("matcher") != wanted_matcher:
                    g["matcher"] = wanted_matcher
                    return True
                return changed
    script = codex_dir / "hooks" / GUARD
    groups.append({
        "matcher": wanted_matcher,
        "hooks": [{
            "type": "command",
            "command": f"python '{script.as_posix()}'",
            "commandWindows": f'python "{script}"',
            "timeout": 5,
            "statusMessage": "Git guard",
        }],
    })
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
            updated = {**hook, **handler}
            hooks = list(entry["hooks"])
            if entry.get("matcher") == matcher:
                hooks[hook_index] = updated
                groups[group_index] = {**entry, "hooks": hooks}
            else:
                hooks.pop(hook_index)
                repaired = {**entry, "matcher": matcher, "hooks": [updated]}
                groups[group_index:group_index + 1] = (
                    [{**entry, "hooks": hooks}, repaired] if hooks else [repaired]
                )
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


def retire_scan_hook(data: dict) -> bool:
    group = data.get("codex-worker-scan", {})
    entries = group.get("PreToolUse", [])
    remaining = []
    for entry in entries:
        hooks = entry.get("hooks", [])
        kept = [h for h in hooks if h.get("command") != "python -B ./server/scan_guard.py"]
        if kept == hooks:
            remaining.append(entry)
        elif kept:
            remaining.append({**entry, "hooks": kept})
    if remaining == entries:
        return False
    if remaining:
        group["PreToolUse"] = remaining
    else:
        del group["PreToolUse"]
        if not group:
            del data["codex-worker-scan"]
    return True


def run_install(codex_dir: Path = CODEX, agy_dir: Path = AGY, claude_dir: Path = CLAUDE, check: bool = False, tune_codex: bool = False) -> int:
    dirty = False
    for src, dst in copies(codex_dir, agy_dir, claude_dir):
        if norm(src) != norm(dst):
            dirty = True
            print(f"~ {dst}")
            if not check:
                dst.parent.mkdir(parents=True, exist_ok=True)
                # Antigravity treats even .bak files under plugin rules/ as active rules.
                rule_dir = agy_dir / "plugins" / "codex-worker" / "rules"
                backup_once(dst, directory=rule_dir.parent if dst.parent == rule_dir else None)
                shutil.copyfile(src, dst)

    if (REPO / "plugins" / "codex-worker").is_dir():
        # Older installations registered the retired routing hook in this plugin.
        manifest = agy_dir / "plugins" / "codex-worker" / "hooks.json"
        if manifest.is_file():
            data = json.loads(manifest.read_text(encoding="utf-8-sig"))
            if retire_scan_hook(data):
                dirty = True
                print(f"- retired scan hook in {manifest}")
                if not check:
                    backup_once(manifest)
                    if data:
                        manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    else:
                        manifest.unlink()
        mcp_cfg = agy_dir / "plugins" / "codex-worker" / "mcp_config.json"
        expected_mcp = codex_worker_mcp_config(agy_dir).encode("utf-8")
        if norm(mcp_cfg) != expected_mcp:
            dirty = True
            print(f"~ {mcp_cfg}")
            if not check:
                mcp_cfg.parent.mkdir(parents=True, exist_ok=True)
                backup_once(mcp_cfg)
                mcp_cfg.write_bytes(expected_mcp)

    hook_targets = [
        (codex_dir / "hooks.json", lambda d: codex_hooks(d, codex_dir=codex_dir, strip_impeccable=tune_codex)),
        (agy_dir / "hooks.json", lambda d: agy_hooks(d, agy_dir=agy_dir)),
    ]
    for path, merge in hook_targets:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        if merge(data):
            dirty = True
            print(f"+ updated {path}")
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                backup_once(path)
                path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    cfg = codex_dir / "config.toml"
    if tune_codex and cfg.exists():
        before = cfg.read_text(encoding="utf-8")
        after = tune_codex_config(before)
        if before.replace("\r\n", "\n") != after.replace("\r\n", "\n"):
            dirty = True
            print(f"~ {cfg}")
            if not check:
                backup_once(cfg)
                cfg.write_text(after, encoding="utf-8")

    if not dirty:
        print("local install matches the repository")
    return 1 if (dirty and check) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="report drift only; exit 1 when anything differs")
    ap.add_argument("--tune-codex", action="store_true", help="also apply opinionated Codex config.toml & Impeccable hook tuning")
    args = ap.parse_args()
    return run_install(check=args.check, tune_codex=args.tune_codex)


if __name__ == "__main__":
    sys.exit(main())
