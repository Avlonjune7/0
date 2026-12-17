"""Read-only checks for this checkout of 0. Never commit, push or install."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from evals import run_replay
from scripts import deploy, install, sync


def git_status():
    lines = sync.git_lines(ROOT, ["-c", "core.quotePath=false", "status", "-sb"])[1]
    print("\n".join(lines[:30]))
    if len(lines) > 30:
        print(f"… 另有 {len(lines) - 30} 行，请查 git status -sb")


def remote_status():
    sync.checked_origin(ROOT)
    remote = sync.remote_main(ROOT)
    head = sync.git_lines(ROOT, ["rev-parse", "HEAD"])[1][0]
    print(f"origin/main {remote}\nHEAD        {head}")
    if remote == head:
        return
    if sync.run_git(ROOT, ["merge-base", "--is-ancestor", remote, head], (0, 1)).returncode:
        raise sync.SyncError("origin/main 含本地 HEAD 未包含的提交。")
    commits = sync.git_lines(ROOT, ["rev-list", "--reverse", f"{remote}..{head}"])[1]
    print(f"HEAD 相对 origin/main 多出 {len(commits)} 个提交，未推送")
    print("\n".join(commits))


def preview(args):
    code = deploy.deploy(args.target, check=True, skills=args.skill, verbose=args.verbose, drift_code=2)
    if code == 1:
        raise RuntimeError("技能预览失败，请核对目标目录及上方 ERROR 提示。")
    if not args.target and not args.skill:
        code |= install.run_install(check=True)
    if code:
        print("存在本机差异，未同步。写入前请加 --verbose 核对明细。" if not args.verbose else "存在本机差异，未同步。")


def verify():
    cases, _ = run_replay.suite()
    print(f"回放清单有效，共 {len(cases)} 项，未执行回放。", flush=True)
    subprocess.run([sys.executable, "-B", "scripts/verify.py"], cwd=ROOT, check=True)


def _format_error(stage: str, exc: Exception) -> str:
    if stage == "verify" and isinstance(exc, subprocess.CalledProcessError):
        return f"ERROR [verify]: 总验收未通过（退出码 {exc.returncode}）。请单独运行 python -B scripts/verify.py 查看详情。"
    if stage == "preview" and isinstance(exc, (AttributeError, TypeError, KeyError)):
        return f"ERROR [preview]: 请核对本机钩子配置结构（{type(exc).__name__}）。"
    if stage == "remote":
        return f"ERROR [remote]: {exc}（请确认 origin 远端配置及 main 分支状态）"
    return f"ERROR [{stage}]: {exc}"


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "默认并发执行工作区状态检查与本机同步预览（均只读）。\n"
            "退出码：0 表示检查均无错误（存在待同步差异仍返回 0）；1 表示检查失败，2 表示参数错误。\n"
            "示例：\n"
            "  python -B scripts/maintain.py\n"
            "  python -B scripts/maintain.py --verify --remote\n"
            "  python -B scripts/maintain.py --skill me-docs --verbose"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        allow_abbrev=False,
    )
    ap.add_argument("--verify", action="store_true", help="also run the repository gates and validate the replay manifest")
    ap.add_argument("--remote", action="store_true", help="query origin/main and list local commits without fetching")
    ap.add_argument("--skill", action="append", choices=deploy.SKILLS, help="limit the preview to named skills (repeatable)")
    ap.add_argument("--target", action="append", type=Path, help="preview an explicit local skills directory (repeatable)")
    ap.add_argument("--verbose", action="store_true", help="list every deployment difference")
    args = ap.parse_args(argv)
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks = [
            ("git_status", pool.submit(git_status)),
            ("preview", pool.submit(preview, args)),
        ]
        if args.remote:
            tasks.append(("remote", pool.submit(remote_status)))
        if args.verify:
            tasks.append(("verify", pool.submit(verify)))
        failed = False
        for stage, task in tasks:
            try:
                task.result()
            except Exception as exc:  # Report each failed task without hiding other results.
                print(_format_error(stage, exc), file=sys.stderr)
                failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
