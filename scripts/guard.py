"""Standalone private-path guard for Git prepare-commit-msg hooks and archive checks.

Depends only on Git and the Python standard library so it can run isolated (-I -B)
from ~/.local/share/agent-workstation/0/bin/git-guard.py without repository imports.
"""

import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile


_PRIVATE = {
    ".ssh", ".gnupg", ".aws", ".azure", ".kube", "secrets", ".secrets", "private.md", "ssh.md",
    ".env", ".netrc", "_netrc", ".npmrc", "credentials", "credential", "secret", ".git-credentials",
    ".pypirc", ".htpasswd", ".passwd", ".s3cfg", ".password-store", "auth.json", "token.json",
    "application_default_credentials.json",
}
_BACKUP = re.compile(r"(?:\.(?:bak|backup|old|orig|save)(?:[.-]\d+)?|(?:\.~\d+)?~)\Z")


def _originals(part: str):
    """Recognize editor backup/swap copies only when the underlying name is private."""
    yield part
    if part.startswith("#") and part.endswith("#") and len(part) > 2:
        yield part[1:-1]
    if part.endswith((".swp", ".swo", ".swn")):
        yield part[:-4]
        yield part[:-4].removeprefix(".")
    if match := _BACKUP.search(part):
        yield part[:match.start()]


def private_path(name: str) -> bool:
    """Return True if a relative path (Git index, worktree, or archive entry) is private."""
    parts = Path(name.casefold().replace("\\", "/")).parts
    for i, part in enumerate(parts):
        for base in _originals(part):
            if (base in _PRIVATE
                    or (base == "config.json" and i > 0 and parts[i - 1] == ".docker")
                    or base.endswith((".key", ".pem", ".pfx", ".p12", ".kdbx", ".ppk", ".jks", ".keystore"))
                    or base.startswith(("id_rsa", "id_ed25519", "id_ecdsa", "id_dsa", "credentials.", "credential.",
                                        "secrets.", "secret."))
                    or (base.startswith(".env.") and base not in {".env.example", ".env.sample", ".env.template"})):
                return True
    return False


def check_private_index(root: Path) -> None:
    """Inspect changed paths in Git's candidate index (respecting temporary GIT_INDEX_FILE)."""
    paths = subprocess.check_output([
        "git", "--no-optional-locks", "-c", "core.fsmonitor=false", "diff", "--cached",
        "--no-ext-diff", "--no-renames", "--name-only", "--diff-filter=d", "-z", "--",
    ], cwd=root)
    if any(private_path(os.fsdecode(path)) for path in paths.split(b"\0") if path):
        raise ValueError("提交包含私有资料路径，请从本次提交中排除")


def check_zip_archive(archive_path: Path) -> None:
    """Validate that a distributable ZIP contains safe relative paths and no private entries."""
    if archive_path.is_symlink() or not archive_path.is_file():
        raise ValueError(f"无效的归档文件: {archive_path}")
    seen: set[str] = set()
    with zipfile.ZipFile(archive_path, "r") as zf:
        infos = zf.infolist()
        if not infos:
            raise ValueError(f"归档为空: {archive_path}")
        for info in infos:
            name = info.filename
            if not name or "\\" in name or ":" in name or name.startswith("/"):
                raise ValueError(f"归档包含非相对路径条目: {name}")
            parts = [p for p in name.split("/") if p]
            if not parts or any(p in (".", "..") or (os.name == "nt" and os.path.isreserved(p)) for p in parts):
                raise ValueError(f"归档包含越界或保留路径条目: {name}")
            if not info.is_dir():
                folded = "/".join(parts).casefold()
                if folded in seen:
                    raise ValueError(f"归档包含大小写冲突条目: {name}")
                seen.add(folded)
            if private_path("/".join(parts)):
                raise ValueError(f"归档包含私有资料路径: {name}")
        bad = zf.testzip()
        if bad is not None:
            raise ValueError(f"归档损坏条目: {bad}")


def main(argv: list[str]) -> int:
    if argv == ["hook"]:
        # Inert response for any pre-migration client session still invoking legacy hooks.
        print("{}")
        return 0
    if argv[:1] in (["auto-commit"], ["commit"]):
        check_private_index(Path.cwd())
        return 0
    if len(argv) >= 2 and argv[0] in ("archive", "--archive"):
        for raw in argv[1:]:
            check_zip_archive(Path(raw))
        return 0
    print("用法: python -I -B git-guard.py <auto-commit | --archive PATH...>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        sys.exit(f"FAIL {exc}")
