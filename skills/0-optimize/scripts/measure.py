"""Run one authorized command. Keep stdout intact and append resource JSON to stderr."""
import json
import subprocess
import sys
import time


def windows_usage(process):
    import ctypes as ct

    # Keep the original process handle through exit. Reopening by PID can race PID reuse.
    handle = ct.c_void_p(int(process._handle))
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    creation, exit_time, system, user = (ct.c_uint64() for _ in range(4))
    if not kernel.GetProcessTimes(handle, ct.byref(creation), ct.byref(exit_time),
                                  ct.byref(system), ct.byref(user)):
        raise ct.WinError(ct.get_last_error())

    class Counters(ct.Structure):
        # PROCESS_MEMORY_COUNTERS contains two DWORDs followed by eight SIZE_T fields.
        _fields_ = [("cb", ct.c_uint32), ("faults", ct.c_uint32), ("peak", ct.c_size_t),
                    ("remaining", ct.c_size_t * 7)]

    counters = Counters()
    counters.cb = ct.sizeof(counters)
    if not kernel.K32GetProcessMemoryInfo(handle, ct.byref(counters), counters.cb):
        raise ct.WinError(ct.get_last_error())
    return (system.value + user.value) / 10_000_000, counters.peak, "process"


def unix_usage():
    import resource

    # This CLI runs exactly one child. Its waited descendants may contribute to usage.
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    unit = 1 if sys.platform == "darwin" else 1024
    return usage.ru_utime + usage.ru_stime, usage.ru_maxrss * unit, "waited_children"


def main(argv):
    if len(argv) < 2 or argv[0] != "--":
        print("usage: python measure.py -- PROGRAM [ARG ...]", file=sys.stderr)
        return 0 if argv == ["--help"] else 2
    start = time.perf_counter()
    try:
        process = subprocess.Popen(argv[1:])
    except OSError as exc:
        print(json.dumps({"launch_error": exc.strerror}), file=sys.stderr)
        return 127
    with process:
        code = process.wait()
        report = {"exit_code": code, "wall_sec": round(time.perf_counter() - start, 6)}
        try:
            if sys.platform == "win32":
                cpu, peak, scope = windows_usage(process)
            elif sys.platform in ("linux", "darwin"):
                cpu, peak, scope = unix_usage()
            else:
                raise OSError("unsupported resource counters")
            report.update(cpu_sec=round(cpu, 7), peak_rss_bytes=peak, scope=scope)
        except (OSError, AttributeError, ImportError) as exc:
            report["measurement_error"] = str(exc)
    print(json.dumps(report), file=sys.stderr)
    return code if code >= 0 else 128 - code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
