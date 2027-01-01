"""按批次保存 0 的脱敏 JSONL。直接传入旧批次可重复导入。"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

if __package__:
    from . import compare
else:
    import compare

ROOT = Path.home() / ".local/share/agent-workstation/0/reports/evals"
FIELDS = {
    *compare.SETTINGS, *compare.TOKENS, *compare.CHILD_TOKENS, "cache_read_tokens", "batch_id", "plan_count",
    "batch_seconds", "global_sha256", "profile_sha256", "recorded_at", "case", "suite", "seconds", "status",
    "outcome", "failed", "boundary", "evidence", "error", "skill_reads", "commands", "nonzero", "turns",
    "committed", "permission_denied", "expanded_skill", "spawned", "completed", "stages",
}


def profile(client, skills):
    """Fingerprint installed inputs, never the candidate source directory or login profile."""
    root = Path.home() / ".agents/skills"
    files = {}
    try:
        if client == "codex":
            home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
            files["reviewer"] = home / "agents/reviewer.toml"
        for name in skills:
            package = root / name
            if not (package / "SKILL.md").is_file() or package.is_symlink():
                return None
            for p in package.rglob("*"):
                if p.is_symlink():
                    return None
                if p.is_file():
                    files[p.relative_to(root).as_posix()] = p
        if any(p.is_symlink() or not p.is_file() for p in files.values()):
            return None
        hashes = {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in files.items()}
    except OSError:
        return None
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()


def validate(row):
    """Reject free text, paths and unrecognized payloads before persisting a batch."""
    labels = row.get("evidence", {})
    if (not row.keys() <= FIELDS or not re.fullmatch("[a-f0-9]{32}", row["batch_id"])
            or not re.fullmatch("[a-f0-9]{64}", row["suite"])
            or not re.fullmatch(r"[\w .+-]{1,90}", row["client"])
            or not re.fullmatch(r"T-[0-9]+(?:-[a-z]+)*", row["case"])
            or not all(re.fullmatch("[a-z_-]{1,40}", t) for t in (*row.get("failed", []), *labels))
            or not set(labels.values()) <= {"read", "read_file", "inotify", "missing", "unverified", "verified",
                                            "expanded", "failed_read", "failed_as_expected", "observed", "completed",
                                            "confirmed", "mismatch", "unknown"}):
        raise ValueError("不是脱敏评测记录")
    for k in ("effort", "model", "expanded_skill", "error"):
        if row.get(k) is not None and (not isinstance(row[k], str) or not re.fullmatch("[a-zA-Z0-9_.-]{1,96}", row[k])):
            raise ValueError("评测标识无效")
    for k in ("skill_reads", "commands", "turns", "nonzero", "committed", "permission_denied"):
        if row.get(k) is not None and type(row[k]) not in (int, bool):
            raise ValueError("计数或开关无效")
    for stage in row.get("stages", {}).values():
        if not stage.keys() <= {"seconds", "commands", *compare.TOKENS}:
            raise ValueError("交接阶段含非计量字段")


def save(rows):
    for row in rows:
        validate(row)
    if ROOT.is_symlink():
        raise ValueError("归档目录不能是符号链接")
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = ROOT / (rows[0]["batch_id"] + ".jsonl")
    with tempfile.NamedTemporaryFile("w", dir=ROOT, encoding="utf-8") as f:
        for row in rows:
            print(json.dumps(row), file=f)
        f.flush()
        try:
            os.link(f.name, target)
        except FileExistsError:
            if target.is_symlink() or not target.is_file() or compare.read(target) != rows:
                raise ValueError("同一批次内容冲突，保留原件") from None
            return False
    return True


def lookup(batch, jobs):
    if ROOT.is_symlink():
        print("跳过重定向的归档目录", file=sys.stderr)
        return
    keys = (*compare.SETTINGS, "global_sha256", "profile_sha256")
    pinned = all(batch.get(k) for k in ("global_sha256", "profile_sha256", "model"))
    cases = {case for case, _ in jobs}
    for path in sorted(ROOT.glob("*.jsonl"), key=lambda p: p.lstat().st_mtime, reverse=True):
        if path.is_symlink() or not path.is_file() or not re.fullmatch("[a-f0-9]{32}", path.stem):
            continue
        try:
            rows = compare.read(path)
            if rows[0]["batch_id"] != path.stem:
                raise ValueError("归档文件与批次不符")
            for row in rows:
                validate(row)
        except (OSError, ValueError, OverflowError):
            print("无法核验批次", path.stem, file=sys.stderr)
            continue
        relevant = [r for r in rows if r["case"] in cases]
        if not relevant:
            continue
        first = rows[0]
        stamp = first.get("recorded_at", 0)
        match = (pinned and 0 < stamp <= batch["recorded_at"] and all(first.get(k, ...) == batch[k] for k in keys)
                 and [(r["case"], r["suite"]) for r in rows] == jobs)
        date = datetime.date.fromtimestamp(stamp) if 0 < stamp <= batch["recorded_at"] else "未知日期"
        print("同条件" if match else "仅参考", date, path.stem, first["model"], first["effort"],
              " ".join(f'{r["case"]}/{r["status"]}' for r in relevant))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        print("新存批次", sum(save(compare.read(p)) for p in args.files))
    except (OSError, ValueError, OverflowError) as exc:
        sys.exit(f"导入失败，{type(exc).__name__}")
