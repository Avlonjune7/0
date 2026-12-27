"""The commit hook depends only on Git and the Python standard library."""

import os
from pathlib import Path
import subprocess


def private_path(name):
    path = Path(name.casefold())
    base = path.name
    return bool(set(path.parts) & {".ssh", ".gnupg", ".aws", ".azure", ".kube", "secrets", ".secrets"}) or (
        path.suffix in {".key", ".pem", ".pfx", ".p12"}
        or base.startswith(("id_rsa", "id_ed25519", "id_ecdsa", "id_dsa", "credentials.", "credential.",
                            "secrets.", "secret."))
        or base in {"private.md", "ssh.md", ".env"}
    ) or (
        base.startswith(".env.") and base not in {".env.example", ".env.sample", ".env.template"}
    )


def check_private_index(root):
    """Inspect only changed paths in Git's actual candidate index, including partial commits."""
    # Git supplies a temporary GIT_INDEX_FILE for partial commits.
    paths = subprocess.check_output([
        "git", "--no-optional-locks", "-c", "core.fsmonitor=false", "diff", "--cached",
        "--no-ext-diff", "--no-renames", "--name-only", "--diff-filter=d", "-z", "--",
    ], cwd=root)
    if any(private_path(os.fsdecode(path)) for path in paths.split(b"\0") if path):
        raise ValueError("提交包含私有资料路径，请从本次提交中排除")
