"""Reject private commit paths. Run optional, stateless diagnostics only on request."""

from pathlib import Path
import subprocess
import sys

if sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery.privacy import check_private_index


def scan(argv):
    import argparse
    import json
    from delivery import checks, snapshot

    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("skills", nargs="*", metavar="SKILL", help="me-docs、me-ui、0-optimize，可组合")
    parser.add_argument("--archive", action="append", default=[], type=Path, help="检查仓库内 ZIP")
    parser.add_argument("--file", action="append", default=[], type=Path, help="非 Git 项目要检查的文件，可重复指定")
    parser.add_argument("--against-head", action="store_true", help="对照 HEAD 检查文档或源码变更")
    args = parser.parse_args(argv)
    skills = set(args.skills)
    if not (skills or args.archive) or not skills <= {"me-docs", "me-ui", "0-optimize"}:
        raise ValueError("请指定 me-docs、me-ui、0-optimize 或 --archive")
    if args.against_head and not skills & {"me-docs", "0-optimize"}:
        raise ValueError("--against-head 仅适用于文档和源码检查")
    cwd = Path.cwd().resolve(strict=True)
    if snapshot.has_git_metadata(cwd):
        if args.file:
            raise ValueError("Git 项目不支持 --file，不会自动扩大扫描范围")
        root = snapshot.root(cwd)
    else:
        if args.against_head or bool(skills) != bool(args.file):
            raise ValueError("非 Git 项目须为专项扫描指定 --file，不能使用 --against-head")
        root = cwd
    report = checks.inspect(root, skills, args.archive, args.against_head, args.file)
    print(json.dumps(report, ensure_ascii=False))
    return {"READY": 0, "FAIL": 1, "REVIEW": 2}[report["result"]]


def main(argv):
    if argv == ["hook"]:
        # Clients started before migration may still send events.
        print("{}")
    elif argv[:1] in (["auto-commit"], ["commit"]):
        # Also handle the hook installed by the former per-repository installer.
        check_private_index(Path.cwd())
    elif argv[:1] == ["scan"]:
        return scan(argv[1:])
    else:
        print("仅支持 scan 专项检查和 Git 私有路径保护。用 scan --help 查看参数。", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(f"FAIL {error}")
