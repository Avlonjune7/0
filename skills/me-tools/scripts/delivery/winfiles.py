"""Windows directory metadata and handle-bound operations on local NTFS."""
from contextlib import ExitStack, contextmanager
import ctypes as ct
from ctypes import wintypes as wt
import hashlib
from pathlib import Path
import stat
import struct
from typing import NamedTuple


kernel = ct.WinDLL("kernel32", use_last_error=True)
create = kernel.CreateFileW
create.argtypes = (wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE)
create.restype = wt.HANDLE
query = kernel.GetFileInformationByHandleEx
update = kernel.SetFileInformationByHandle
query.argtypes = update.argtypes = (wt.HANDLE, ct.c_int, wt.LPVOID, wt.DWORD)
kernel.CloseHandle.argtypes = (wt.HANDLE,)
kernel.ReadFile.argtypes = (wt.HANDLE, wt.LPVOID, wt.DWORD, ct.POINTER(wt.DWORD), wt.LPVOID)


def _check(ok):
    if not ok:
        raise ct.WinError(ct.get_last_error())


def _info(handle, kind, size):
    data = ct.create_string_buffer(size)
    _check(query(handle, kind, data, size))
    return data.raw


def identity(handle):
    data = _info(handle, 18, 24)  # FileIdInfo includes the volume serial.
    if not any(data[8:]):
        raise ValueError("文件身份未知")
    return data.hex()


@contextmanager
def opened(path: Path, *, directory=False, delete=False):
    # Never follow the last component. Ancestors stay open without FILE_SHARE_DELETE.
    access = (1 if directory else 0x80000000) | 0x80  # list directory / read file, attributes
    if delete:
        access |= 0x10000  # DELETE
    share = 0 if delete else (3 if directory else 1)
    handle = create("\\\\?\\" + str(path), access, share, None, 3, 0x02200000, None)
    if handle == wt.HANDLE(-1).value:
        raise ct.WinError(ct.get_last_error())
    try:
        attrs, _ = struct.unpack("<II", _info(handle, 9, 8))  # FileAttributeTagInfo
        if attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT or bool(attrs & stat.FILE_ATTRIBUTE_DIRECTORY) != directory:
            raise ValueError("拒绝链接、重解析点或类型变化")
        if delete:
            if attrs & (stat.FILE_ATTRIBUTE_READONLY | stat.FILE_ATTRIBUTE_SYSTEM | stat.FILE_ATTRIBUTE_OFFLINE):
                raise ValueError("受保护或离线")
            _no_extra_streams(handle, directory)
        yield handle
    finally:
        _check(kernel.CloseHandle(handle))


def _no_extra_streams(handle, directory):
    try:
        raw = _info(handle, 7, 1024)  # FileStreamInfo
    except OSError as exc:
        if directory and exc.winerror == 38:  # ERROR_HANDLE_EOF
            return
        raise
    next_offset, length = struct.unpack_from("<II", raw)
    if next_offset or raw[24:24 + length] != "::$DATA".encode("utf-16-le"):
        raise ValueError("存在额外数据流")


class Entry(NamedTuple):
    name: str
    file_id: int
    attributes: int
    size: int
    allocated: int
    changed: int

    @property
    def directory(self):
        return bool(self.attributes & stat.FILE_ATTRIBUTE_DIRECTORY)


# FILE_ID_EXTD_DIR_INFO. Read allocation, ID and name in batches, without opening files.
_HEADER = struct.Struct("<IIqqqqqqIIII16s")


def entries(handle):
    data = ct.create_string_buffer(64 * 1024)
    kind = 20  # FileIdExtdDirectoryRestartInfo
    while query(handle, kind, data, len(data)):
        kind = 19  # FileIdExtdDirectoryInfo
        offset = 0
        while True:
            step, _, _, _, _, changed, size, allocated, attrs, length, _, _, fid = _HEADER.unpack_from(data, offset)
            pos = offset + _HEADER.size
            name = data[pos:pos + length].decode("utf-16-le", errors="surrogatepass")
            if name not in (".", ".."):
                yield Entry(name, int.from_bytes(fid, "little"), attrs, size, allocated, changed)
            if not step:
                break
            offset += step
    if ct.get_last_error() != 18:  # ERROR_NO_MORE_FILES
        raise ct.WinError(ct.get_last_error())


class FileState(NamedTuple):
    identity: str
    size: int
    allocated: int
    created: int
    modified: int
    changed: int


def _standard(handle):
    return struct.unpack_from("<qqI??", _info(handle, 1, 24))


def file_state(handle):
    allocated, size, links, pending, directory = _standard(handle)
    if links != 1 or pending or directory:
        raise ValueError("存在硬链接、待删除或类型变化")
    created, _, modified, changed = struct.unpack_from("<qqqq", _info(handle, 0, 40))
    return FileState(identity(handle), size, allocated, created, modified, changed)


def digest(handle):
    # Only for locked rehearsal files, never for inventory.
    result = hashlib.sha256()
    data = ct.create_string_buffer(1024 * 1024)
    count = wt.DWORD()
    while True:
        _check(kernel.ReadFile(handle, data, len(data), ct.byref(count), None))
        if not count.value:
            return result.hexdigest()
        result.update(memoryview(data)[:count.value])


def _mark(handle, pending):
    _check(update(handle, 4, ct.byref(wt.BOOLEAN(pending)), 1))  # FileDispositionInfo


def dispose(*handles, verify=None):
    # The names remain recoverable until we close the handles. Undo every mark on error.
    with ExitStack() as undo:
        for handle in handles:
            _mark(handle, True)
            undo.callback(_mark, handle, False)
            # NTFS can add a hard link even while a file is exclusively open. Once
            # delete-pending, the current name no longer counts and cannot be linked.
            _, _, remaining, pending, directory = _standard(handle)
            if not pending or (not directory and remaining):
                raise ValueError("删除标记未生效或仍有硬链接")
            _no_extra_streams(handle, directory)
        if verify is not None:
            verify()
        undo.pop_all()
