#!/usr/bin/python3 -I
"""Standalone private-path guard for Git prepare-commit-msg hooks and archive checks.

Depends only on Git and the Python standard library so it can run directly as a
0755 executable from ~/.local/share/agent-workstation/0/bin/git-guard.py.
"""

import os
import posixpath
import re
import stat
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

_PRIVATE = {
    ".ssh", ".gnupg", ".aws", ".azure", ".kube", "secrets", ".secrets", "private.md", "ssh.md",
    ".env", ".netrc", ".npmrc", "credentials", "credential", "secret", ".git-credentials",
    ".pypirc", ".htpasswd", ".passwd", ".s3cfg", ".password-store", "auth.json", "token.json",
    "application_default_credentials.json",
}
_BACKUP = re.compile(r"(?:\.(?:bak|backup|old|orig|save)(?:[.-]\d+)?|(?:\.~\d+)?~)\Z")
_TAR_SUFFIXES = (".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tbz2", ".tar.xz", ".txz", ".tar.zst", ".tzst")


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


def _validate_archive_entry(name: str, *, is_dir: bool, seen: set[str]) -> str:
    if not name or "\\" in name or ":" in name or name.startswith("/"):
        raise ValueError(f"归档包含非相对路径条目: {name}")
    parts = [p for p in name.split("/") if p]
    if not parts or any(p in (".", "..") for p in parts):
        raise ValueError(f"归档包含越界路径条目: {name}")
    norm = "/".join(parts)
    if not is_dir:
        folded = norm.casefold()
        if folded in seen:
            raise ValueError(f"归档包含大小写冲突条目: {name}")
        seen.add(folded)
    if private_path(norm):
        raise ValueError(f"归档包含私有资料路径: {name}")
    return norm


def _validate_link(name: str, link: str, *, hard: bool = False) -> None:
    if not link or "\0" in link or "\\" in link or ":" in link or link.startswith("/"):
        raise ValueError(f"归档链接包含非相对路径: {name}")
    base = "" if hard else posixpath.dirname(name)
    target = posixpath.normpath(posixpath.join(base, link))
    if target == ".." or target.startswith("../"):
        raise ValueError(f"归档链接越出根目录: {name}")
    if private_path(target):
        raise ValueError(f"归档链接指向私有资料路径: {name}")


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
            name = _validate_archive_entry(info.filename, is_dir=info.is_dir(), seen=seen)
            if stat.S_ISLNK(info.external_attr >> 16):
                # UNIX ZIP symlinks store the target in the member payload.
                if info.file_size > 65536:
                    raise ValueError(f"归档链接过长: {name}")
                _validate_link(name, os.fsdecode(zf.read(info)))
        bad = zf.testzip()
        if bad is not None:
            raise ValueError(f"归档损坏条目: {bad}")


def check_tar_archive(archive_path: Path) -> None:
    """Validate that a distributable POSIX tar archive contains safe entries, links, and no private paths."""
    if archive_path.is_symlink() or not archive_path.is_file():
        raise ValueError(f"无效的归档文件: {archive_path}")
    seen: set[str] = set()
    checked = 0
    with tarfile.open(archive_path, "r:*", stream=True) as tf:
        for member in tf:
            raw = member.name
            if member.isdir() and raw.rstrip("/") == ".":
                continue
            if not (member.isfile() or member.isdir() or member.issym() or member.islnk()):
                raise ValueError(f"归档包含特殊设备或管道条目: {raw}")
            clean = raw[2:] if raw.startswith("./") and not raw.startswith("./.") else raw
            norm = _validate_archive_entry(clean, is_dir=member.isdir(), seen=seen)
            checked += 1
            if member.issym() or member.islnk():
                _validate_link(norm, member.linkname, hard=member.islnk())
            elif member.isfile():
                stream = tf.extractfile(member)
                if stream is not None:
                    with stream:
                        while stream.read(65536):
                            pass
    if not checked:
        raise ValueError(f"归档为空: {archive_path}")


def check_archive(archive_path: Path) -> None:
    """Validate either a POSIX tar archive (.tar/.tar.gz/.tar.xz/...) or a .zip archive."""
    if archive_path.is_symlink() or not archive_path.is_file():
        raise ValueError(f"无效的归档文件: {archive_path}")
    lower = archive_path.name.lower()
    if lower.endswith(".zip"):
        check_zip_archive(archive_path)
    elif lower.endswith(_TAR_SUFFIXES) or tarfile.is_tarfile(archive_path):
        check_tar_archive(archive_path)
    elif zipfile.is_zipfile(archive_path):
        check_zip_archive(archive_path)
    else:
        raise ValueError(f"不支持或损坏的归档格式: {archive_path}")


def main(argv: list[str]) -> int:
    if argv[:1] in (["auto-commit"], ["commit"]):
        check_private_index(Path.cwd())
        return 0
    if len(argv) >= 2 and argv[0] in ("archive", "--archive"):
        for raw in argv[1:]:
            check_archive(Path(raw))
        return 0
    print("用法: git-guard.py <auto-commit | --archive PATH...>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, RuntimeError, tarfile.TarError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        sys.exit(f"FAIL {exc}")
