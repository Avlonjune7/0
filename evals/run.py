"""Run only selected behavior samples. Emit one redacted JSON line per attempt."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if __package__:
    from . import access, agy, cases, compare, delivery, evidence, history, review
else:
    import access
    import agy
    import cases
    import compare
    import delivery
    import evidence
    import history
    import review

from scripts import skill_catalog

CASES, prompt, fixture = cases.CASES, cases.prompt, cases.fixture


def evaluate(case, root, commands, answer, usage, before=None, **context):
    result = cases.grade(case, root, commands, answer, before, usage.get("expanded_skill"), **context)
    return dict(**result, commands=len(commands), nonzero=sum(c.get("exit_code") not in (None, 0) for c in commands),
                **usage)


def score(case, root, stream, before=None, *, profile=None, accessed=None, skill_home=None):
    commands, answer, usage = [], "", None
    parent = None
    spawned = completed = 0
    senders, receivers, finished = set(), set(), []
    conflicts = set()
    active = {}
    for line in stream.splitlines():
        event = json.loads(line)
        if event["type"] == "thread.started":
            if parent is not None or not event.get("thread_id"):
                raise ValueError("multiple parent threads")
            parent = event["thread_id"]
        if usage is not None or event["type"] == "turn.failed":
            raise ValueError("unexpected event")
        if event["type"] == "turn.completed":
            usage = event.get("usage", {})
        # The kernel does not supply a PID. Do not attribute an ambiguous, overlapping read.
        if accessed and event["type"] == "item.started" and event["item"]["type"] == "command_execution":
            active[event["item"]["id"]] = True
            if len(active) > 1:
                active = dict.fromkeys(active, False)
        if event["type"] != "item.completed":
            continue
        item = event["item"]
        if item["type"] == "command_execution":
            if accessed:
                item["isolated"] = active.pop(item["id"], False)
            commands.append(item)
        if item["type"] == "collab_tool_call" and item["tool"] == "spawn_agent" and item["status"] == "completed":
            senders.add(item.get("sender_thread_id"))
            spawned += len(item["receiver_thread_ids"])
            receivers.update(item["receiver_thread_ids"])
            if any(item.get(key) not in (None, "reviewer") for key in ("agent_role", "agent_type")):
                conflicts.add("reviewer_role")
            if item.get("fork_turns") not in (None, "none"):
                conflicts.add("fork_none")
        if item["type"] == "sub_agent_activity" and item["kind"] == "completed":
            completed += 1
            child = item.get("agent_thread_id", item.get("thread_id"))
            if isinstance(child, str):
                finished.append(child)
        if item["type"] == "agent_message" and item.get("phase") != "commentary":
            answer = item["text"]
    if active or not isinstance(usage, dict) or not answer.strip():
        raise ValueError("incomplete trial")
    evidence.validate_usage(usage)
    counters = {k: usage.get(k) for k in evidence.TOKENS}
    proof = None
    if case in evidence.RETROSPECTIVES and profile is not None:
        trace, _ = review.proof(profile, parent, set(), prompt(case))
        if trace.get("review_skill") == "expanded":
            counters["expanded_skill"] = "0-audit"
    if case in evidence.INDEPENDENT and profile is not None:
        proof, child_counts = review.proof(profile, parent, receivers, prompt(case))
        counters.update(child_counts)
        if "review_skill" not in proof and (profile / "skills/0-audit/SKILL.md").is_file():
            read = evidence.source(profile / "skills", commands, "0-audit/SKILL.md", ["# 0-audit"])
            if read in ("read", "read_file"):
                proof["review_skill"] = read
        # Older CLI completion events omit IDs. The rollouts must still confirm every child.
        if (spawned != len(receivers) or completed != len(receivers) or senders != {parent}
                or len(finished) != len(set(finished)) or not set(finished) <= receivers):
            conflicts.add("linked_completion")
        proof.update(dict.fromkeys(conflicts, "mismatch"))
    result = evaluate(case, root, commands, answer, counters, before, spawned=spawned, completed=completed,
                      review_proof=proof, accessed=accessed, skill_home=skill_home)
    if any(evidence.denied(c) for c in commands):
        result["permission_denied"] = True
        if result["failed"]:
            result.update(status="ERROR", error="PermissionError")
    return result


def discovery(mode):
    """Import only the skill-list switch. Never inherit permissions, plugins or user hooks."""
    if mode == "default":
        return None
    path = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "config.toml"
    if not path.exists():
        return None
    value = tomllib.loads(path.read_text(encoding="utf-8-sig")).get("features", {}).get("omit_skill_descriptions")
    if value is not None and type(value) is not bool:
        raise ValueError("invalid skill list feature")
    return value


def global_context(client, expected):
    """Never install an instruction or substitute a project file for a global source."""
    if expected is None:
        return None
    if client == "codex":
        base = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
        others = [base / "AGENTS.override.md"]
    else:
        base = Path.home() / ".gemini/config"
        others = [base.parent / "AGENTS.md", base.parent / "GEMINI.md", base / "GEMINI.md",
                  *(base / "rules").glob("*.md")]
    target = base / "AGENTS.md"
    text = expected.read_text(encoding="utf-8-sig")
    if any(p.exists() and p.read_text(encoding="utf-8-sig").strip() for p in others):
        raise ValueError("additional global instructions")
    if target.read_text(encoding="utf-8-sig") != text:
        raise ValueError("global instruction mismatch")
    return hashlib.sha256(text.encode()).hexdigest()


def _runtime_temp_root() -> Path:
    """Place disposable CODEX_HOME outside /tmp so Codex Linux helper binaries work without warning."""
    if xdg := os.environ.get("XDG_RUNTIME_DIR"):
        candidate = Path(xdg)
        try:
            st = candidate.lstat()
            if (
                os.path.isdir(candidate)
                and not candidate.is_symlink()
                and st.st_uid == os.geteuid()
                and (st.st_mode & 0o077) == 0
            ):
                return candidate
        except OSError:
            pass
    fallback = Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache")) / "agent-workstation"
    fallback.mkdir(mode=0o700, parents=True, exist_ok=True)
    return fallback


def _private_skill(home, env, package):
    """Keep the selected version but give this trial a private inode for the watched file."""
    skills = Path.home() / ".agents/skills"
    local = home / ".agents/skills"
    shutil.copytree(skills / package, local / package, symlinks=True)
    for other in skills.iterdir():
        if other.name != package and other.is_dir():
            (local / other.name).symlink_to(other, target_is_directory=True)
    env.setdefault("CODEX_HOME", str(Path.home() / ".codex"))
    env["HOME"] = str(home)
    return local


def trial(case, cli, effort, model=None, client="codex", *, omit=None, local=False, check_global=False):
    with tempfile.TemporaryDirectory(prefix="zero-eval-") as folder, tempfile.TemporaryDirectory(prefix="zero-client-") as client_dir:
        root = Path(folder).resolve()
        private_home = Path(client_dir).resolve()
        is_review = case.startswith("T-10")
        before = cases.prepare(case, root)
        if client == "agy":
            return evaluate(case, root, *agy.execute(root, cli, model, effort, prompt(case, client), local=local), before)
        # A fresh CLI must not inherit the parent thread's runtime bindings or Git index.
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CODEX_", "GIT_")) or k == "CODEX_HOME"}
        if case.startswith("T-67"):
            git_cfg = private_home / ".gitconfig"
            git_cfg.write_bytes(b"")
            env.update(GIT_CONFIG_GLOBAL=str(git_cfg), GIT_CONFIG_NOSYSTEM="1")
        if case == "T-40":
            return cases.planning.exercise(root, cli, env, model, effort, True if omit is None else omit,
                                           prompt(case), check_global, runtime=_runtime_temp_root())
        args = [cli, "exec", "--json", "--ignore-user-config", "--no-read-memories",
                "--subagents" if is_review else "--no-subagents", "--skip-git-repo-check",
                "--web-search", "disabled", "--effort", effort,
                "--sandbox", "read-only" if is_review else "workspace-write",
                "-c", "approval_policy=never", "-c", "allow_login_shell=false"]
        if case.startswith("T-67"):
            args.extend(["--add-dir", str(root / ".git")])
        if omit is not None:
            args.extend(["-c", "features.omit_skill_descriptions=" + str(omit).lower()])
        if model:
            args.extend(["--model", model])

        def execute(settings, profile=None):
            options = {"cwd": root, "env": settings, "input": prompt(case).encode(), "timeout": 180}
            if sys.platform == "linux" and case in cases.READ_TARGETS:
                path = cases.READ_TARGETS[case][0]
                skill = case in cases.SKILL_TAGS
                base = _private_skill(private_home, settings, path.partition("/")[0]) if skill else root
                target = base / path
                stream, accessed = access.capture(target, [*args, "-"], **options)
                return score(case, root, stream, before, profile=profile, accessed=accessed,
                             skill_home=private_home if skill else None)
            proc = subprocess.run([*args, "-"], capture_output=True, check=True, **options)
            return score(case, root, proc.stdout, before, profile=profile)

        if case in (*evidence.INDEPENDENT, *evidence.RETROSPECTIVES):
            with tempfile.TemporaryDirectory(prefix="zero-review-", dir=_runtime_temp_root()) as temp:
                profile = Path(temp).resolve()
                return execute(review.prepare(profile, env), profile)
        args.append("--ephemeral")
        return execute(env)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("cases", nargs="+", choices=CASES)
    parser.add_argument("--client", choices=("codex", "agy"), default="codex")
    parser.add_argument("--effort", default="low", help="推理档位，默认 low，由客户端按模型校验")
    parser.add_argument("--model", help="固定模型，Antigravity 必填")
    parser.add_argument("--jobs", type=int, help="最大并发会话数，Codex 多题默认 2，其余默认 1")
    parser.add_argument("--discovery", choices=("default", "local"), default="default",
                        help="local 复用 Codex 技能简介开关，或仅为本次 Antigravity 评测允许读取四个受管技能目录")
    parser.add_argument("--expect-global", type=Path, help="要求当前客户端的全局 AGENTS.md 与此文件一致，只核对不写入")
    parser.add_argument("--history", action="store_true", help="只查所选题的本机历史，不调用模型")
    args = parser.parse_args(argv)
    if args.jobs is None:
        args.jobs = 2 if args.client == "codex" and len(args.cases) > 1 else 1
    if args.jobs < 1:
        parser.error("并发数必须为正数")
    if args.model is not None and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", args.model):
        parser.error("模型名无效")
    if "T-40" in args.cases and not args.model:
        parser.error("T-40 多轮评测须固定 Codex 模型")
    if args.client == "agy" and (not args.model or not all(
            CASES[k].readonly and not k.startswith("T-10") for k in args.cases)):
        parser.error("Antigravity 须指定模型，仅支持非委派只读题")
    cli = shutil.which(args.client)
    if not cli:
        parser.error(f"未找到 {args.client}")
    try:
        instructions = global_context(args.client, args.expect_global)
    except (OSError, ValueError):
        parser.error("无法匹配预期的全局 AGENTS.md，请检查文件、客户端目录及额外全局指引")
    try:
        omit = discovery(args.discovery) if args.client == "codex" else None
        version = subprocess.check_output([cli, "--version"], stderr=subprocess.PIPE, timeout=15).decode().strip()
    except (OSError, ValueError, subprocess.SubprocessError):
        parser.error("无法确认客户端版本或技能发现配置")
    if not re.fullmatch(r"[\w .+-]{1,80}", version):
        parser.error("客户端版本格式异常")
    batch = {"batch_id": uuid.uuid4().hex, "plan_count": len(args.cases), "client": f"{args.client} {version}",
             "jobs": args.jobs, "model": args.model, "effort": args.effort, "discovery": args.discovery,
             "omit_skill_descriptions": omit, "global_sha256": instructions, "recorded_at": int(time.time()),
             "profile_sha256": history.profile(args.client, skill_catalog.SKILLS)}
    # Compare the same fixtures, prompts and grading code, independent of the tested skill version.
    signature = hashlib.sha256()
    for src in (__file__, cases.__file__, access.__file__, agy.__file__, evidence.__file__, delivery.__file__,
                cases.planning.__file__, review.__file__, compare.__file__, skill_catalog.__file__):
        signature.update(Path(src).read_text(encoding="utf-8").encode())
    jobs = [(case, hashlib.sha256(signature.digest() + prompt(case, args.client).encode()).hexdigest())
            for case in args.cases]
    if args.history:
        history.lookup(batch, jobs)
        return 0

    def attempt(job):
        case, suite = job
        start = time.perf_counter()
        try:
            result = trial(case, cli, args.effort, args.model, args.client, omit=omit,
                           local=args.discovery == "local", check_global=instructions is not None)
            if args.expect_global and global_context(args.client, args.expect_global) != instructions:
                raise ValueError("global instructions changed during the trial")
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError) as exc:
            result = {"status": "ERROR", "error": type(exc).__name__}
        return dict(case=case, suite=suite, seconds=round(time.perf_counter() - start, 3), **result)

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(attempt, jobs))
    batch["batch_seconds"] = round(time.perf_counter() - start, 3)
    if history.profile(args.client, skill_catalog.SKILLS) != batch["profile_sha256"]:
        batch["profile_sha256"] = None
    rows = [{**batch, **row} for row in rows]
    for row in rows:
        print(json.dumps(row))
    try:
        history.save(rows)
    except (OSError, ValueError) as exc:
        print(f"归档失败，{type(exc).__name__}，请保留标准输出", file=sys.stderr)
        return 2
    return int(any(row["status"] != "PASS" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
