"""Read-only scan inputs for one invocation."""

from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import stat
import subprocess
from typing import NamedTuple

from .privacy import private_path


_INPUTS = frozenset((
    ".py .rs .go .js .ts .jsx .tsx .mjs .cjs .vue .svelte .java .kt .cs .swift .c .cpp .cc .h .hpp "
    ".rb .php .lua .scala .dart .sql .sh .ps1 .bash .zig .md .mdx .markdown .txt .rst .adoc "
    ".json .yaml .yml .toml .ini .xml .html .css .scss .cmake .mod .lock"
).split())


def _git(cwd, *args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "--no-lazy-fetch", "-c", "core.fsmonitor=false", *args],
        cwd=cwd, stderr=subprocess.PIPE,
    )


def root(cwd: Path) -> Path:
    return Path(os.fsdecode(_git(cwd, "rev-parse", "--show-toplevel").rstrip(b"\r\n"))).resolve(strict=True)


def _metadata(folder, name):
    path = folder
    for part in Path(name).parts:
        path /= part
        try:
            info = path.lstat()
        except (FileNotFoundError, NotADirectoryError):
            return None
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"不能沿链接验收：{name}")
    return info


class Inputs(NamedTuple):
    files: dict[str, bytes]
    index: bytes
    head: str | None


def capture(root, against_head=False):
    """Digest only scan inputs. Keep the snapshot in memory for the duration of one scan."""
    files = {}
    index = _git(root, "ls-files", "--stage", "-z")
    for record in index.split(b"\0"):
        if not record:
            continue
        info, raw = record.split(b"\t", 1)
        name = os.fsdecode(raw)
        if private_path(name):
            continue
        mode, _, stage = info.split()
        if stage != b"0" or mode not in (b"100644", b"100755"):
            raise ValueError(f"请单独核验冲突、链接或子模块：{name}")
        files[name] = None
    for raw in _git(root, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
        name = os.fsdecode(raw)
        if not name or private_path(name):
            continue
        path = Path(name)
        if path.suffix.lower() in _INPUTS or path.name.lower() in {"makefile", "dockerfile", "readme", "justfile"}:
            files[name] = None
    for name in list(files):
        info = _metadata(root, name)
        if info is None:
            del files[name]
            continue
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f"无法核验非普通文件：{name}")
        with (root / name).open("rb") as stream:
            files[name] = hashlib.file_digest(stream, "sha256").digest()
    head = _git(root, "rev-parse", "--verify", "HEAD").strip().decode("ascii") if against_head else None
    return Inputs(files, hashlib.sha256(index).digest(), head)


@contextmanager
def head_files(root, revision="HEAD"):
    """Stream ordinary, non-private HEAD blobs through one local Git process, without a checkout."""
    objects = {}
    for record in _git(root, "ls-tree", "-rz", revision).split(b"\0"):
        if not record:
            continue
        info, raw = record.split(b"\t", 1)
        mode, _, oid = info.split()
        name = os.fsdecode(raw)
        if not private_path(name) and mode in (b"100644", b"100755"):
            objects[name] = oid

    with subprocess.Popen(["git", "--no-lazy-fetch", "cat-file", "--batch"], cwd=root,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        def read(name):
            oid = objects[name]
            proc.stdin.write(oid + b"\n")
            proc.stdin.flush()
            fields = proc.stdout.readline().split()
            if len(fields) != 3 or fields[:2] != [oid, b"blob"]:
                raise RuntimeError(f"无法读取 HEAD 文件：{name}")
            data = proc.stdout.read(int(fields[2]))
            if proc.stdout.read(1) != b"\n":
                raise RuntimeError("Git 对象读取不完整")
            return data

        yield objects.keys(), read
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Git 对象读取失败")
