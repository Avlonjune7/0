"""Linux file access evidence for one private fixture during one Codex invocation."""
import ctypes
import os
import struct
import subprocess

# <sys/inotify.h>. A watch on a regular file has no trailing filename.
IN_ACCESS = 0x0001
IN_MODIFY, IN_ATTRIB, IN_DELETE_SELF, IN_MOVE_SELF = 0x0002, 0x0004, 0x0400, 0x0800
EVENT = struct.Struct("iIII")


def capture(path, argv, **options):
    """Observe one isolated file for the lifetime of the CLI, never during grading."""
    if not path.is_file() or path.resolve() != path or path.stat().st_nlink != 1:
        raise ValueError("expected private regular file")
    libc = ctypes.CDLL(None, use_errno=True)
    fd = libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
    if fd < 0:
        raise OSError(ctypes.get_errno(), "inotify_init1")
    with os.fdopen(fd, "rb", buffering=0) as watch:
        mask = IN_ACCESS | IN_MODIFY | IN_ATTRIB | IN_DELETE_SELF | IN_MOVE_SELF
        wd = libc.inotify_add_watch(fd, os.fsencode(path), mask)
        if wd < 0:
            raise OSError(ctypes.get_errno(), "inotify_add_watch")

        proc = subprocess.run(argv, capture_output=True, check=True, **options)
        # Identical unread events can coalesce. Require access, never infer a command count.
        seen = False
        while data := watch.read(65536):
            for descriptor, event, _, _ in EVENT.iter_unpack(data):
                if descriptor != wd or event != IN_ACCESS:
                    # Modification, replacement, watch loss or queue overflow invalidates the proof.
                    return proc.stdout, False
                seen = True
        return proc.stdout, seen
