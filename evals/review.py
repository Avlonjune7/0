"""T-10 proof from one disposable Codex profile. Never search the user's session store."""
import json
from pathlib import Path
import shutil

if __package__:
    from . import evidence
else:
    import evidence


def prepare(profile, env):
    """Only link native sign-in and instructions. Codex ignores symlinks to role files."""
    original = Path(env.get("CODEX_HOME", Path.home() / ".codex")).resolve()
    if not profile.is_absolute() or profile.resolve() != profile or any(profile.iterdir()):
        raise ValueError("expected empty disposable profile")
    for name in ("auth.json", "AGENTS.md", "AGENTS.override.md"):
        source = original / name
        if source.exists():
            (profile / name).symlink_to(source)
    (profile / "agents").mkdir()
    for role in Path(__file__).resolve().parents[1].joinpath("agents").glob("*.toml"):
        path = Path("agents") / role.name
        source = original / path
        if source.exists():
            if not source.is_file() or source.resolve() != source:
                raise ValueError("expected ordinary installed role")
            shutil.copyfile(source, profile / path)
    return {**env, "CODEX_HOME": str(profile)}


def _expanded(text, profile):
    """Match the native user input block. A catalog entry or a model answer is insufficient."""
    header, _, body = text.replace("\r\n", "\n").partition("</path>\n")
    prefix = "<skill>\n<name>0-review</name>\n<path>"
    return (header.startswith(prefix)
            and Path(header[len(prefix):]) in {folder / "skills/0-review/SKILL.md"
                                                for folder in (profile, Path.home() / ".agents")}
            and body.startswith("---\nname: 0-review\n") and "\n# 0-review\n" in body
            and body.rstrip().endswith("</skill>"))


def _record(path, prompt, profile):
    """Keep only the identifiers, launch options and counters used by this trial."""
    meta, calls, tasks, usage = {}, {}, {}, {}
    permissions = []
    seen = complete = expanded = False
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            item = row["payload"]
            kind = item.get("type")
            if row["type"] == "session_meta":
                if meta:
                    raise ValueError("duplicate session metadata")
                meta = {k: item.get(k) for k in ("id", "parent_thread_id", "agent_path", "agent_role")}
            elif row["type"] == "turn_context":
                policy = item.get("sandbox_policy") or {}
                permissions.append(policy.get("type") == "read-only" and item.get("approval_policy") == "never")
            elif row["type"] == "response_item":
                if kind == "message" and item.get("role") == "user":
                    for part in item["content"]:
                        text = part.get("text", "")
                        seen |= prompt in text
                        if part.get("type") == "input_text" and text.startswith("<skill>"):
                            expanded |= _expanded(text, profile)
                elif kind == "function_call" and item.get("name") == "spawn_agent":
                    args = json.loads(item["arguments"])
                    calls[item["call_id"]] = (args.get("agent_type"), args.get("fork_turns"))
                elif kind == "function_call_output" and item.get("call_id") in calls:
                    options = calls.pop(item["call_id"])
                    try:
                        receipt = json.loads(item["output"])
                    except (TypeError, ValueError):
                        continue  # A failed spawn is not a task receipt.
                    if isinstance(receipt, dict) and (name := receipt.get("task_name")):
                        if name in tasks:
                            raise ValueError("ambiguous launch receipt")
                        tasks[name] = options
            elif row["type"] == "event_msg":
                if kind == "task_complete":
                    complete = bool((item.get("last_agent_message") or "").strip())
                elif kind in ("task_started", "turn_aborted"):
                    complete = False
                elif kind == "token_count" and item.get("info"):
                    usage = item["info"].get("total_token_usage") or {}
    if not meta.get("id"):
        raise ValueError("no session identity")
    evidence.validate_usage(usage)
    return dict(**meta, tasks=tasks, seen=seen, expanded=expanded, complete=complete, usage=usage,
                readonly=all(permissions) if permissions else None)


def _rollouts(folder, depth=3):
    # Refuse links and junctions before listing any directory outside this profile.
    if folder.resolve() != folder:
        raise ValueError("unexpected session path")
    if not folder.exists():
        return
    for path in folder.iterdir():
        if depth and path.name.isdigit():
            yield from _rollouts(path, depth - 1)
        elif not depth and path.match("rollout-*.jsonl"):
            if path.resolve() != path or not path.is_file() or path.stat().st_nlink != 1:
                raise ValueError("unexpected session path")
            yield path


def proof(profile, parent, children, prompt):
    """Join CLI receiver IDs to actual child runs and the parent's successful tool receipts."""
    records = {}
    for path in _rollouts(profile / "sessions"):
        record = _record(path, prompt, profile)
        if record["id"] in records:
            raise ValueError("duplicate session")
        records[record["id"]] = record
    unknown = dict.fromkeys(evidence.REVIEW_PROOF, "unknown")
    missing = dict.fromkeys(evidence.CHILD_TOKENS)
    root = records.pop(parent, None)
    if root and root["expanded"]:
        unknown["review_skill"] = "expanded"
    if not root or not children or not children.issubset(records):
        return unknown, missing
    paths = {r["agent_path"] for r in records.values()}
    if (not root["complete"] or root["parent_thread_id"] or set(records) != children or len(paths) != len(children)
            or any(r["parent_thread_id"] != parent or r["tasks"] for r in records.values())):
        return {**unknown, "linked_completion": "mismatch"}, missing

    def check(values, expected=True):
        if any(v is not None and v != expected for v in values):
            return "mismatch"
        return "confirmed" if all(v == expected for v in values) else "unknown"

    runs = list(records.values())
    counts = {"child_" + k: sum(r["usage"][k] for r in runs)
              if all(k in r["usage"] for r in runs) else None for k in evidence.TOKENS}
    details = dict(unknown, linked_completion=check([r["complete"] for r in runs]),
                   read_only=check([r["readonly"] for r in [root, *runs]]))
    if paths != root["tasks"].keys():
        return details, counts
    roles, forks = zip(*root["tasks"].values())
    details["reviewer_role"] = check([*roles, *(r["agent_role"] for r in runs)], "reviewer")
    details["fork_none"] = check(forks, "none") if root["seen"] else "unknown"
    if any(r["seen"] for r in runs):
        details["fork_none"] = "mismatch"
    return details, counts
