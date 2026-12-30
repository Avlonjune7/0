"""The commit hook depends only on Git and the Python standard library."""

import os
from pathlib import Path
import re
import subprocess


_PRIVATE = {
    ".ssh", ".gnupg", ".aws", ".azure", ".kube", "secrets", ".secrets", "private.md", "ssh.md",
    ".env", ".netrc", "_netrc", ".npmrc", "credentials", "credential", "secret", ".git-credentials",
    ".pypirc", ".htpasswd", ".passwd", ".s3cfg", ".password-store", "auth.json", "token.json",
    "application_default_credentials.json",
}
_BACKUP = re.compile(r"(?:\.(?:bak|backup|old|orig|save)(?:[.-]\d+)?|(?:\.~\d+)?~)\Z")


def _originals(part):
    """Recognize editor copies only when the original name is private."""
    yield part
    if part.startswith("#") and part.endswith("#"):
        yield part[1:-1]
    if part.endswith((".swp", ".swo", ".swn")):
        yield part[:-4]
        yield part[:-4].removeprefix(".")
    if match := _BACKUP.search(part):
        yield part[:match.start()]


def private_path(name):
    """Use the same full relative path for Git, worktree scans and ZIP entries."""
    parts = Path(name.casefold().replace("\\", "/")).parts
    for i, part in enumerate(parts):
        for base in _originals(part):
            if (base in _PRIVATE
                    or (base == "config.json" and i > 0 and parts[i - 1] == ".docker")
                    or base.endswith((".key", ".pem", ".pfx", ".p12", ".kdbx", ".ppk", ".jks", ".keystore"))
                    or base.startswith(("id_rsa", "id_ed25519", "id_ecdsa", "id_dsa", "credentials.", "credential.",
                                        "secrets.", "secret."))
                    or base.startswith(".env.") and base not in {".env.example", ".env.sample", ".env.template"}):
                return True
    return False


def check_private_index(root):
    """Inspect only changed paths in Git's actual candidate index, including partial commits."""
    # Git supplies a temporary GIT_INDEX_FILE for partial commits.
    paths = subprocess.check_output([
        "git", "--no-optional-locks", "-c", "core.fsmonitor=false", "diff", "--cached",
        "--no-ext-diff", "--no-renames", "--name-only", "--diff-filter=d", "-z", "--",
    ], cwd=root)
    if any(private_path(os.fsdecode(path)) for path in paths.split(b"\0") if path):
        raise ValueError("提交包含私有资料路径，请从本次提交中排除")
