"""Read-only snapshots of the Git worktree and the exact index used by Git hooks."""

import hashlib
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess


_INPUTS = frozenset((
    ".py .rs .go .js .ts .jsx .tsx .mjs .cjs .vue .svelte .java .kt .cs .swift .c .cpp .cc .h .hpp "
    ".rb .php .lua .scala .dart .sql .sh .ps1 .bash .zig .md .mdx .markdown .txt .rst .adoc "
    ".json .yaml .yml .toml .ini .xml .html .css .scss .cmake .mod .lock"
).split())


def _git(cwd, *args, missing_ok=False, index_file=None):
    # A partial commit runs hooks with a temporary index. Always bind the
    # worktree snapshot to the persistent index, then check the candidate separately.
    env = os.environ.copy()
    env.pop("GIT_INDEX_FILE", None)
    if index_file is not None:
        env["GIT_INDEX_FILE"] = os.fspath(index_file)
    result = subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args],
        cwd=cwd, capture_output=True, env=env,
    )
    if missing_ok and result.returncode == 1:
        return b""
    if result.returncode:
        raise ValueError(f"git {args[0]} 失败：{result.stderr.decode('utf-8', 'replace').strip()}")
    return result.stdout


def root(cwd: Path) -> Path:
    return Path(os.fsdecode(_git(cwd, "rev-parse", "--show-toplevel").rstrip(b"\r\n"))).resolve(strict=True)


def _entries(data, *, index):
    result = {}
    for record in data.split(b"\0"):
        if not record:
            continue
        info, path = record.split(b"\t", 1)
        mode, second, third = info.decode("ascii").split()
        if index and third != "0":
            raise ValueError(f"索引存在未解决冲突：{os.fsdecode(path)}")
        result[os.fsdecode(path)] = [mode, second if index else third]
    return result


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
    paths = _git(root, "diff", "--cached", "--no-ext-diff", "--no-renames", "--name-only",
                 "--diff-filter=d", "-z", "--", index_file=os.environ.get("GIT_INDEX_FILE"))
    if any(private_path(os.fsdecode(path)) for path in paths.split(b"\0") if path):
        raise ValueError("提交包含私有资料路径，请从本次提交中排除")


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


def changed(left, right):
    return {name for name in left.keys() | right.keys() if left.get(name) != right.get(name)}


def normalize_scope(paths: list[str]) -> list[str]:
    if not isinstance(paths, list):
        raise ValueError("写入范围须为路径列表")
    result = set()
    for value in paths:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("写入范围须为非空路径")
        path = PurePosixPath(value.replace("\\", "/"))
        if (path.is_absolute() or not path.parts
                or any(c in '<>:"|?*' or ord(c) < 32 for c in value)
                or any(part.endswith((".", " ")) or part.casefold() == ".git" for part in path.parts)):
            raise ValueError(f"写入范围须为仓库内的相对文件或目录路径：{value!r}")
        result.add(str(path))
    return sorted(result)


def scope_errors(before: dict, tested: dict, scope: list[str]) -> list[str]:
    allowed = normalize_scope(scope)
    if not allowed:
        return []
    names = set()
    for key in ("files", "modes", "untracked", "index_entries"):
        names.update(changed(before[key], tested[key]))
    prefixes = tuple(path + "/" for path in allowed)
    outside = sorted(name for name in names - set(allowed) if not name.startswith(prefixes))
    return [f"超出写入范围：{'、'.join(outside)}"] if outside else []


def _git_hash(data, length):
    digest = hashlib.sha1() if length == 40 else hashlib.sha256()
    digest.update(f"blob {len(data)}\0".encode())
    digest.update(data)
    return digest.hexdigest()


def capture(root: Path) -> dict:
    branch = _git(root, "branch", "--show-current").decode().strip()
    head = _git(root, "rev-parse", "--verify", "--quiet", "--end-of-options", "HEAD", missing_ok=True).decode().strip()
    tree = _entries(_git(root, "ls-tree", "-rz", head), index=False) if head else {}
    raw = _git(root, "ls-files", "--stage", "-z")
    entries = _entries(raw, index=True)
    modes, files, untracked = {}, {}, {}
    staged = changed(entries, tree)
    unstaged = set()
    excluded = {name for name in tree.keys() | entries.keys() if private_path(name)}
    # A cached deletion can leave an ignored copy on disk. Tests would still see it.
    for name in tree.keys() - entries.keys() - excluded:
        if _metadata(root, name) is not None:
            unstaged.add(name)
    check_eol = []
    for name, (mode, oid) in entries.items():
        if name in excluded:
            continue
        if mode not in {"100644", "100755"}:
            raise ValueError(f"需要单独核验链接或子模块：{name}")
        info = _metadata(root, name)
        if info is None:
            unstaged.add(name)
            continue
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f"无法核验非普通文件：{name}")
        modes[name] = info.st_mode
        data = (root / name).read_bytes()
        files[name] = hashlib.sha256(data).hexdigest()
        if os.name != "nt" and bool(info.st_mode & stat.S_IXUSR) != (mode == "100755"):
            unstaged.add(name)
        if _git_hash(data, len(oid)) != oid:
            if b"\r\n" in data and _git_hash(data.replace(b"\r\n", b"\n"), len(oid)) == oid:
                check_eol.append(name)
            else:
                unstaged.add(name)

    # Confirm text normalization with Git only for eligible, explicitly filtered paths.
    while check_eol:
        batch = []
        length = 0
        while check_eol and length < 15000:
            name = check_eol.pop()
            batch.append(name)
            length += len(name) + 3
        attributes = _git(root, "check-attr", "-z", "filter", "--", *batch).split(b"\0")
        if any(value not in {b"unspecified", b"unset"} for value in attributes[2::3]):
            raise ValueError("换行归一化涉及自定义 Git 过滤器，需单独核验")
        hashes = _git(root, "hash-object", "--", *batch).decode().splitlines()
        for name, actual in zip(batch, hashes, strict=True):
            if actual != entries[name][1]:
                unstaged.add(name)

    for value in _git(root, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
        if not value:
            continue
        name = os.fsdecode(value)
        if private_path(name):
            continue
        info = _metadata(root, name)
        if info is None or not stat.S_ISREG(info.st_mode):
            raise ValueError(f"无法核验未跟踪文件：{name}")
        untracked[name] = [info.st_mode, info.st_size, info.st_mtime_ns, info.st_ino]
        path = root / name
        if path.suffix.lower() in _INPUTS or path.name.lower() in {"makefile", "dockerfile", "readme", "justfile"}:
            with path.open("rb") as stream:
                files[name] = hashlib.file_digest(stream, "sha256").hexdigest()
            modes[name] = info.st_mode
            # The gate also compares untracked independently of the scan inputs.
            untracked[name].append(files[name])
    return {
        "head": head, "branch": branch, "index": hashlib.sha256(raw).hexdigest(),
        "index_entries": entries,
        "files": files, "modes": modes, "untracked": untracked, "excluded": sorted(excluded),
        "dirty": sorted(staged | unstaged), "staged": sorted(staged), "unstaged": sorted(unstaged),
    }


def commit_errors(before: dict, tested: dict, *, isolate=False) -> list[str]:
    errors = []
    staged = set(tested["staged"])
    if isolate:
        keep = set(before["staged"])
        staged -= keep
        altered = keep & changed(before["index_entries"], tested["index_entries"])
        if altered:
            errors.append(f"原有暂存内容变化：{'、'.join(sorted(altered))}")
    if not tested["branch"] or any(before[k] != tested[k] for k in ("branch", "head")):
        errors.append("分支或 HEAD 已变更，或当前未在分支上")
    if not staged:
        errors.append("没有待提交的改动")
    old = set(before["dirty"]) | before["untracked"].keys()
    work = changed(before["files"], tested["files"]) | changed(before["modes"], tested["modes"])
    loose = changed(before["untracked"], tested["untracked"])
    for message, names in (
        ("原有暂存状态丢失", set(before["staged"]) - set(tested["staged"])),
        ("待提交范围含已有改动", staged & old),
        ("待提交范围含私有资料", staged & set(tested["excluded"])),
        ("索引与验收工作区不一致", staged & (set(tested["unstaged"]) | tested["untracked"].keys())),
        ("本次改动未暂存或原有文件状态变化", (work | loose) - staged),
    ):
        if names:
            errors.append(f"{message}：{'、'.join(sorted(names))}")
    return errors


def _candidate(root, tested, keep):
    entries = tested["index_entries"]
    if not keep:
        return entries
    base = _entries(_git(root, "ls-tree", "-rz", tested["head"]), index=False) if tested["head"] else {}
    return {name: value for name, value in entries.items() if name not in keep} | {
        name: base[name] for name in keep if name in base
    }


def check_commit_index(root, tested, keep):
    active = os.environ.get("GIT_INDEX_FILE")
    raw = _git(root, "ls-files", "--stage", "-z", index_file=active)
    if _entries(raw, index=True) != _candidate(root, tested, keep):
        raise ValueError("提交索引与本次验收范围不一致，请仅提交本次已验收路径")
    if keep:
        # Git --only prepares both a commit index and the future persistent index.
        git_dir = Path(os.fsdecode(_git(root, "rev-parse", "--absolute-git-dir").rstrip(b"\r\n")))
        lock = git_dir / "index.lock"
        if not lock.is_file():
            raise ValueError("无法确认提交后保留原有暂存状态")
        pending = _git(root, "ls-files", "--stage", "-z", index_file=lock)
        if hashlib.sha256(pending).hexdigest() != tested["index"]:
            raise ValueError("无法确认提交后保留原有暂存状态")


def is_committed(root: Path, tested: dict, current: dict, keep=()) -> bool:
    if not set(tested["staged"]) - set(keep) or set(current["staged"]) != set(keep) or not current["head"]:
        return False
    if any(tested[k] != current[k] for k in ("branch", "index", "files", "modes", "unstaged", "untracked")):
        return False
    lineage = _git(root, "rev-list", "--parents", "-n", "1", current["head"]).decode().split()
    if lineage != [current["head"], *tested["head"].split()]:
        return False
    tree = _entries(_git(root, "ls-tree", "-rz", current["head"]), index=False)
    return tree == _candidate(root, tested, keep)
