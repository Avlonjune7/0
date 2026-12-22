"""Project template. Copy to scripts/verify.py and fill CHECKS with verified commands."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CHECKS = [
    # ("unit", [sys.executable, "-m", "pytest", "-q"]),
    # ("build", ["npm", "run", "build"]),
]


def main():
    if not CHECKS:
        sys.exit("No verification checks configured.")
    os.chdir(ROOT)
    for label, command in CHECKS:
        executable = shutil.which(command[0]) if command else None
        if not executable:
            sys.exit(f"{label}: missing command or executable")
        result = subprocess.run([executable, *command[1:]])
        if result.returncode:
            print(f"{label}: failed (exit {result.returncode})", file=sys.stderr)
            return result.returncode
    print(f"Passed {len(CHECKS)} checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
