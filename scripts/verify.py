"""Run the repository gates: Ruff static check + full multi-core unittest suite.

Fails closed if test discovery is empty, any test_*.py module fails to execute at least one
passing test, or any test/loader error occurs.
"""
from concurrent.futures import ProcessPoolExecutor
import io
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import NamedTuple
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GateResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(test.id())


class Outcome(NamedTuple):
    passed: set[str]
    count: int
    skipped: int
    failure: str


def expected_modules(tests_dir: Path | None = None) -> set[str]:
    folder = (ROOT / "tests") if tests_dir is None else tests_dir
    return {p.stem for p in folder.glob("test_*.py") if p.is_file()}


def run_suite(suite):
    report = io.StringIO()
    result = unittest.TextTestRunner(
        stream=report, verbosity=0, buffer=True, resultclass=GateResult,
    ).run(suite)
    return Outcome(result.passed, result.testsRun, len(result.skipped),
                   "" if result.wasSuccessful() else report.getvalue())


def _satisfied(passed: set[str], required: set[str]) -> list[str]:
    # Direct invocation adds the tests package. Discovery starts inside it.
    cases = {test_id.removeprefix("tests.") for test_id in passed}
    modules = {case.partition(".")[0] for case in cases}
    covered = cases | modules
    return sorted(req for req in required if req.removeprefix("tests.") not in covered)


def summarize(outcomes, required, stream, elapsed):
    passed = set().union(*(o.passed for o in outcomes)) if outcomes else set()
    missing = _satisfied(passed, required)
    for outcome in outcomes:
        if outcome.failure:
            stream.write(outcome.failure)
    if not passed or missing:
        print("FAIL 未通过必验项：" + (", ".join(missing) or "没有实际通过的测试"), file=stream)
        return 1
    if any(o.failure for o in outcomes):
        return 1
    skipped = sum(o.skipped for o in outcomes)
    print(f"Ran {sum(o.count for o in outcomes)} tests in {elapsed:.3f}s", file=stream)
    print(f"OK (skipped={skipped})" if skipped else "OK", file=stream)
    return 0


def _has_class_fixture(cls: type) -> bool:
    for attr in ("setUpClass", "tearDownClass"):
        method = getattr(cls, attr, None)
        base = getattr(unittest.TestCase, attr, None)
        if getattr(method, "__func__", method) is not getattr(base, "__func__", base):
            return True
    return False


def split_suite(suite, max_buckets: int | None = None):
    """Split independent TestCases across workers while keeping class-fixture groups and custom suites intact."""
    by_class_fixture: dict[tuple[str, str], list[unittest.TestCase]] = {}
    independent: list[unittest.TestCase] = []
    custom: list[unittest.TestSuite] = []
    loader_errors: list[unittest.TestCase] = []

    def collect(node):
        if type(node) is unittest.TestSuite:
            for child in node:
                collect(child)
        elif isinstance(node, unittest.TestSuite):
            custom.append(node)
        elif node.__class__.__module__ == "unittest.loader":
            loader_errors.append(node)
        elif _has_class_fixture(node.__class__):
            key = (node.__class__.__module__, node.__class__.__qualname__)
            by_class_fixture.setdefault(key, []).append(node)
        else:
            independent.append(node)

    collect(suite)
    units: list[list] = [
        *(cases for _, cases in sorted(by_class_fixture.items(), key=lambda kv: (-len(kv[1]), kv[0]))),
        *([case] for case in independent),
    ]
    if custom or loader_errors:
        units.append([*loader_errors, *custom])
    if not units:
        return (unittest.TestSuite(),)
    limit = max_buckets or min(12, os.process_cpu_count() or 1, len(units))
    limit = max(1, min(limit, len(units)))
    buckets: list[tuple[int, unittest.TestSuite]] = [(0, unittest.TestSuite()) for _ in range(limit)]
    for items in units:
        idx = min(range(limit), key=lambda i: buckets[i][0])
        count, target = buckets[idx]
        for item in items:
            target.addTest(item)
            count += item.countTestCases()
        buckets[idx] = (count, target)
    return tuple(b for _, b in buckets if b.countTestCases() or len(list(b))) or (unittest.TestSuite(),)


def check_suite(suite, required, stream, *, parallel=False):
    start = time.perf_counter()
    if parallel:
        *workers, local = split_suite(suite)
        if workers:
            with ProcessPoolExecutor(max_workers=len(workers)) as pool:
                jobs = [pool.submit(run_suite, group) for group in workers]
                outcomes = [run_suite(local), *(job.result() for job in jobs)]
        else:
            outcomes = [run_suite(local)]
    else:
        outcomes = [run_suite(suite)]
    return summarize(outcomes, required, stream, time.perf_counter() - start)


def main() -> int:
    try:
        lint = subprocess.run(
            ["uvx", "ruff@0.17.7", "check", "--no-cache", "--select", "E9,F", "."],
            cwd=ROOT, check=False,
        )
    except FileNotFoundError:
        sys.exit("未找到 uvx，请先安装 uv。")
    if lint.returncode:
        return lint.returncode
    os.chdir(ROOT)
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.path.insert(0, str(ROOT))
    mods = expected_modules()
    if not mods:
        print("FAIL 未发现任何测试模块", file=sys.stderr)
        return 1
    suite = unittest.TestLoader().discover(str(ROOT / "tests"))
    return check_suite(suite, mods, sys.stderr, parallel=True)


if __name__ == "__main__":
    sys.exit(main())
