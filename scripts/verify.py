"""Run the local lint and test checks from any working directory."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    try:
        lint = subprocess.run(
            ["uvx", "ruff@0.17.7", "check", "--no-cache", "--select", "F811,F821", "."],
            cwd=ROOT, check=False,
        )
    except FileNotFoundError:
        sys.exit("未找到 uvx，请先安装 uv。")
    if lint.returncode:
        return lint.returncode
    return subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-b"],
        cwd=ROOT, env={**os.environ, "PYTHONUTF8": "1"}, check=False,
    ).returncode


if __name__ == "__main__":
    sys.exit(main())
