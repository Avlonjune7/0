"""Inventory one Windows worktree. Reclaim only a closed package rehearsal by its inventory ID."""
import argparse
from collections import Counter
from contextlib import ExitStack, contextmanager
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
from typing import NamedTuple
import uuid

if sys.flags.isolated:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery import snapshot, winfiles
from delivery.privacy import private_path


EXCLUDED = {".git", "archive", "archives", "归档"}
PROTECTED = EXCLUDED | {".artifacts", ".local", ".tmp", "dist", ".next", "target", "node_modules",
                         "backup", "backups", "备份", "data", "cache", ".cache"}
DRILL = re.compile(r"zip-drill-[0-9a-f]{32}")
PACKAGE = re.compile(r"[\w-][\w.-]*\.zip")
DONE = "completed.sha256"


class Project(NamedTuple):
    root: Path
    identity: str
    git_id: tuple[int, int]


def _blocked(name):
    return name in {"", ".", ".."} or name.casefold() in EXCLUDED or os.path.isreserved(name) or private_path(name)


def _nested(path):
    for part in (".git", "HEAD"):
        try:
            (path / part).lstat()
        except FileNotFoundError:
            continue
        if part == ".git" or all(snapshot.metadata(path, p) for p in ("objects", "refs")):
            return True
    return False


def _git_id(root):
    if any(k in os.environ for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE")):
        raise ValueError("拒绝重定向的 Git 上下文")
    dot = snapshot.metadata(root, ".git")
    if not dot or not stat.S_ISDIR(dot.st_mode) or snapshot.root(root) != root:
        raise ValueError("请在当前项目的实体 Git 根目录执行，不接受上级仓库或外接工作树")
    return dot.st_dev, dot.st_ino


@contextmanager
def boundary(scope):
    root = Path.cwd()
    if root.anchor.startswith("\\") or root.parent == root or root.resolve(strict=True) != root:
        raise ValueError("仅支持本地实体项目根目录")
    if scope.anchor or any(_blocked(p) for p in scope.parts):
        raise ValueError("范围须为项目内的普通相对目录")
    with ExitStack() as stack:
        folder = stack.enter_context(winfiles.opened(root, directory=True))
        project = Project(root, winfiles.identity(folder), _git_id(root))
        path = root
        for part in scope.parts:
            path /= part
            folder = stack.enter_context(winfiles.opened(path, directory=True))
            if path.resolve(strict=True) != path or _nested(path):
                raise ValueError("范围穿过独立仓库、别名或工作树")
        yield project, path, folder


def _hash(*values):
    return hashlib.sha256(json.dumps(values, default=str).encode()).hexdigest()


def _lineage(project, relative):
    # Ancestors are already pinned. Recheck membership as a new .git can appear in place.
    path = project.root
    ids = []
    for part in relative.parent.parts:
        info = snapshot.metadata(path, part)
        path /= part
        if not info or not info.st_ino or not stat.S_ISDIR(info.st_mode) or _nested(path):
            raise ValueError("演练路径身份不明或已进入其他仓库")
        ids.append((info.st_dev, info.st_ino))
    return ids


def _ticket(project, scope, relative, folder, items):
    return _hash(project, scope.as_posix(), relative.as_posix(), _lineage(project, relative),
                 winfiles.identity(folder), sorted(items))


def _slot(relative, scope):
    base = relative.parent.parent
    return (not relative.anchor and relative.parent.name == ".local" and DRILL.fullmatch(relative.name)
            and base.is_relative_to(scope) and not any(_blocked(p) or p.casefold() in PROTECTED for p in base.parts))


def inventory(scope):
    seen = set()
    sizes, counts, skipped = Counter(), Counter(), Counter()
    errors, probes = [], []

    def visit(path, folder, relative):
        items = winfiles.entries(folder)
        if _slot(relative, scope):
            items = list(items)
            if any(item.name == DONE for item in items):
                probes.append({"path": relative.as_posix(), "id": _ticket(project, scope, relative, folder, items)})
            else:
                skipped["unfinished"] += 1
        group = relative.relative_to(scope).parts
        key = group[0] if group else "."
        for item in items:
            if item.attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                skipped["link"] += 1
            elif _blocked(item.name):
                skipped["excluded"] += 1
            elif item.directory:
                child = path / item.name
                try:
                    with winfiles.opened(child, directory=True) as opened:
                        if _nested(child):
                            skipped["repository"] += 1
                        else:
                            visit(child, opened, relative / item.name)
                except (OSError, ValueError) as exc:
                    errors.append([child.relative_to(project.root).as_posix(), str(exc)])
            elif not item.file_id or item.allocated < 0:
                errors.append([relative.as_posix(), "文件身份或分配大小未知"])
            elif item.file_id in seen:
                skipped["duplicate"] += 1
            else:
                seen.add(item.file_id)
                sizes[key] += item.allocated
                counts[key] += 1

    with boundary(scope) as (project, path, folder):
        visit(path, folder, scope)
    return dict(scope=scope.as_posix(), allocated_bytes=sizes.total(), files=len(seen),
                directories=[dict(path=k, allocated_bytes=v, files=counts[k]) for k, v in sizes.most_common()],
                skipped=skipped, errors=errors, probes=probes)


def _untracked_ignored(root, relative, name):
    # --with-tree also protects a staged deletion. Literal, case-insensitive even on a mixed index.
    path = relative.as_posix()
    if snapshot.git(root, "--no-replace-objects", "--no-literal-pathspecs", "ls-files", "--cached", "--with-tree=HEAD",
                    "-z", "--", ":(icase,literal)" + path):
        raise ValueError("HEAD 或暂存区仍引用演练目录")
    files = [path, path + "/" + DONE, path + "/" + name]
    try:
        ignored = snapshot.git(root, "-c", "core.quotePath=false", "check-ignore", "--", *files)
    except subprocess.CalledProcessError as exc:
        if exc.returncode != 1:
            raise
        ignored = b""
    if ignored.decode().splitlines() != files:
        raise ValueError("未完整忽略演练目录和文件")


def _seal(project, relative, folder, name, original, copy, receipt_id):
    if original.size != copy.size or original.identity == copy.identity:
        raise ValueError("副本与保留包不匹配")
    return _hash("zip-drill-v1", project, relative.as_posix(), _lineage(project, relative),
                 winfiles.identity(folder), name, original, copy, receipt_id)


def _parents(stack, root, parts):
    path = root
    for part in parts:
        path /= part
        stack.enter_context(winfiles.opened(path, directory=True))
        if _nested(path):
            raise ValueError("路径进入独立仓库或工作树")
    return path


def _remove(project, scope, relative, ticket):
    root = project.root
    if not _slot(relative, scope):
        raise ValueError("不属于范围内的演练目录")
    with ExitStack() as stack:
        base = _parents(stack, root, relative.parent.parent.parts)
        originals = _parents(stack, base, [".artifacts"])
        local = _parents(stack, base, [".local"])
        target = local / relative.name
        with winfiles.opened(target, directory=True, delete=True) as folder:
            items = list(winfiles.entries(folder))
            if _ticket(project, scope, relative, folder, items) != ticket:
                raise ValueError("演练目录或文件自统计后发生变化")
            names = {entry.name for entry in items}
            if len(items) != 2 or DONE not in names or any(entry.directory for entry in items):
                raise ValueError("演练目录未结束或包含其他文件")
            name = (names - {DONE}).pop()
            if not PACKAGE.fullmatch(name) or _blocked(name):
                raise ValueError("不支持的演练包路径")
            _untracked_ignored(root, relative, name)
            with (winfiles.opened(originals / name) as original, winfiles.opened(target / name, delete=True) as copy,
                  winfiles.opened(target / DONE, delete=True) as receipt):
                source, payload, proof = map(winfiles.file_state, (original, copy, receipt))
                seal = _seal(project, relative, folder, name, source, payload, proof.identity)
                if proof.size != 64 or winfiles.digest(receipt) != hashlib.sha256(seal.encode()).hexdigest():
                    raise ValueError("缺少匹配的完成凭据，或文件身份已变化")
                if winfiles.digest(original) != winfiles.digest(copy):
                    raise ValueError("无法从现存交付包逐字节重建")
                if tuple(map(winfiles.file_state, (original, copy, receipt))) != (source, payload, proof):
                    raise ValueError("演练文件已变化")

                def verify():
                    # An exclusive directory handle does not prevent new children on NTFS.
                    _untracked_ignored(root, relative, name)
                    if (_git_id(root) != project.git_id or _nested(originals)
                            or winfiles.file_state(original) != source
                            or _ticket(project, scope, relative, folder, winfiles.entries(folder)) != ticket):
                        raise ValueError("项目、目录或文件自统计后发生变化")

                winfiles.dispose(copy, receipt, verify=verify)
            winfiles.dispose(folder)
        try:
            target.lstat()
        except FileNotFoundError:
            return dict(removed=relative.as_posix(), removed_allocated_bytes=payload.allocated + proof.allocated,
                        rebuild_copy_bytes=source.size)
        raise ValueError("未能确认回收完成，释放量未知")


def reclaim(scope, ticket):
    if not re.fullmatch("[0-9a-f]{64}", ticket):
        raise ValueError("仅接受同范围统计返回的演练 ID，禁止传入路径")
    with boundary(scope) as (project, _, _):
        report = inventory(scope)
        for probe in report["probes"]:
            if probe["id"] == ticket:
                return _remove(project, scope, Path(probe["path"]), ticket)
        raise ValueError("无匹配演练，范围、身份或访问状态已变化，请重新统计")


@contextmanager
def _local(base):
    path = base / ".local"
    try:
        path.mkdir()
        created = True
    except FileExistsError:
        created = False
    with winfiles.opened(path, directory=True) as handle:
        if _nested(path):
            raise ValueError("演练目录属于其他仓库")
        original = winfiles.identity(handle)
        yield
    if created:
        with winfiles.opened(path, directory=True, delete=True) as handle:
            if winfiles.identity(handle) == original and not any(winfiles.entries(handle)):
                winfiles.dispose(handle)


@contextmanager
def rehearsal(package: Path):
    """Stage a fresh disposable copy of a retained ZIP, never adopt an existing file."""
    if (package.anchor or package.parent.name != ".artifacts"
            or not PACKAGE.fullmatch(package.name) or _blocked(package.name)):
        raise ValueError("演练须使用项目内 .artifacts 下保留的 ZIP")
    base = package.parent.parent
    relative = base / ".local" / ("zip-drill-" + uuid.uuid4().hex)
    if not _slot(relative, base):
        raise ValueError("禁止在受保护目录内暂存")
    with boundary(base) as (project, path, _), ExitStack() as stack:
        root = project.root
        _untracked_ignored(root, relative, package.name)
        _parents(stack, path, [".artifacts"])
        original = stack.enter_context(winfiles.opened(root / package))
        source = winfiles.file_state(original)
        stack.enter_context(_local(path))
        target = root / relative
        target.mkdir()
        copy = target / package.name
        with winfiles.opened(target, directory=True) as folder:
            with (root / package).open("rb") as src, copy.open("xb") as dest:
                shutil.copyfileobj(src, dest)
            with winfiles.opened(copy) as payload:
                state = winfiles.file_state(payload)
                yield copy
            with (target / DONE).open("xb") as stream:
                receipt_id = winfiles.identity(msvcrt.get_osfhandle(stream.fileno()))
                seal = _seal(project, relative, folder, package.name, source, state, receipt_id)
                stream.write(seal.encode())
            ticket = _ticket(project, base, relative, folder, winfiles.entries(folder))
        _remove(project, base, relative, ticket)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--scope", default=".", help="仓根相对目录，默认当前项目")
    parser.add_argument("--reclaim", metavar="ID", help="仅复核并回收同一范围内的已结束演练")
    args = parser.parse_args(argv)
    try:
        if not args.scope.strip():
            raise ValueError("范围不能为空")
        scope = Path(args.scope)
        result = inventory(scope) if args.reclaim is None else reclaim(scope, args.reclaim)
    except subprocess.CalledProcessError as exc:
        print(f"拒绝：无法核实 Git 工作树、HEAD、暂存区或忽略规则（退出码 {exc.returncode}）", file=sys.stderr)
        return 1
    except (ValueError, OSError) as exc:
        print(f"拒绝：{exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 2 if result.get("errors") else 0


if __name__ == "__main__":
    sys.exit(main())
