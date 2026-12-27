"""Measure Windows direct child CPU and peak working set, excluding descendants.
The exit code belongs to the child. Check measurement_ok in the final stderr JSON.
"""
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
    return (system.value + user.value) / 10_000_000, counters.peak


def main(argv):
    if len(argv) < 2 or argv[0] != "--":
        print("usage: python measure.py -- PROGRAM [ARG ...]", file=sys.stderr)
        print(__doc__, file=sys.stderr)
        return 0 if argv == ["--help"] else 2
    start = time.perf_counter()
    try:
        process = subprocess.Popen(argv[1:])
    except OSError as exc:
        print(json.dumps({"launch_error": exc.strerror, "measurement_ok": False}), file=sys.stderr)
        return 127
    with process:
        code = process.wait()
        report = {"exit_code": code, "wall_sec": round(time.perf_counter() - start, 6),
                  "scope": "direct_child"}
        try:
            if sys.platform != "win32":
                raise OSError("CPU and peak working set measurement requires Windows")
            cpu, peak = windows_usage(process)
            report.update(cpu_sec=round(cpu, 7), peak_rss_bytes=peak, measurement_ok=True)
        except (OSError, AttributeError) as exc:
            report.update(measurement_ok=False, measurement_error=str(exc))
    # Child stderr is inherited. Frame the report even after unterminated output.
    print("\n" + json.dumps(report), file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
