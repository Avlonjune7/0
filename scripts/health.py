"""只读巡检。静默表示通过，异常只报告定位与复查方法。"""
import argparse
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
PYTHON = (sys.executable, "-B")
VERIFY = (*PYTHON, "-c", "import sys; from scripts.deploy import verify_revision; verify_revision(sys.argv[1])")


def run(*args):
    return subprocess.run(args, cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True)


def revision():
    result = run("git", "rev-parse", "--verify", "HEAD^{commit}")
    value = result.stdout.strip()
    if result.returncode or not re.fullmatch(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?", value):
        raise ValueError("无法解析 HEAD，请检查 Git 仓库")
    return value.decode("ascii")


def failures(result):
    # Return only unittest identifiers, never assertion payloads or command output.
    ids = re.findall(rb"^(?:ERROR|FAIL): (test_\w+) \(([\w.]+)\)", result.stderr, re.MULTILINE)
    return sorted({(path if path.endswith(b"." + name) else path + b"." + name).decode("ascii")
                   for name, path in ids})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--verify", action="store_true", help="在临时检出目录总验收当前提交")
    parser.add_argument("--recheck", action="store_true", help="包含 --verify，首次失败时对原提交再验一次")
    args = parser.parse_args(argv)
    errors = []
    try:
        head = revision()
        checks = (
            ("工作树技能与链接", "scripts/audit_skills.py"),
            ("安装与提交的一致性", "scripts/deploy.py", "--revision", head, "--check", "--verbose"),
            ("提交保护与旧钩子残留", "scripts/delivery_hooks.py", "--check"),
        )
        for label, *command in checks:
            code = run(*PYTHON, *command).returncode
            if code:
                errors.append(f"{label}异常（退出 {code}），复查 python -B {' '.join(command)}")
        if args.verify or args.recheck:
            first = run(*VERIFY, head)
            if first.returncode:
                outcome = "失败"
                if args.recheck:
                    second = run(*VERIFY, head)
                    outcome = (f"连续失败（复测退出 {second.returncode}）" if second.returncode
                               else "首次失败、复测通过，检查环境和不稳定测试")
                errors.append(f"{head[:12]} 总验收{outcome}（首次退出 {first.returncode}），在该提交复查 python -B scripts/verify.py")
                if names := failures(first):
                    errors.append("首次失败用例 " + "、".join(names))
                if args.recheck and second.returncode and (names := failures(second)):
                    errors.append("复测失败用例 " + "、".join(names))
        if revision() != head:
            errors.append("巡检期间 HEAD 已改变，请重新巡检")
    except (OSError, ValueError):
        errors.append("巡检无法执行，请核对 Git、HEAD 和 Python 环境")
    for message in errors:
        print(message, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
