"""Run the repository gates: Ruff static check + full multi-core unittest suite.

Fails closed if test discovery is empty, any test_*.py module fails to execute at least one
passing test, or any test/loader error occurs.
"""
import io
import multiprocessing
import os
import shutil
import subprocess
import sys
import time
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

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


_HEAVY_MODULES = {
    "test_guard", "test_sync_and_audit", "test_behavior_delivery", "test_bootstrap",
    "test_installer", "test_installer_pull", "test_installer_cli", "test_review",
}


def _case_weight(case: unittest.TestCase) -> int:
    mod = case.__class__.__module__.removeprefix("tests.")
    return 4 if mod in _HEAVY_MODULES else 1


def split_suite(suite, max_buckets: int | None = None):
    """Split independent TestCases across workers using LPT weights while keeping class-fixture groups intact."""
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
    independent.sort(key=lambda c: (-_case_weight(c), c.id()))
    units: list[tuple[int, list]] = [
        *((6, cases) for _, cases in sorted(by_class_fixture.items(), key=lambda kv: (-len(kv[1]), kv[0]))),
        *((_case_weight(case), [case]) for case in independent),
    ]
    if custom or loader_errors:
        units.append((1, [*loader_errors, *custom]))
    if not units:
        return (unittest.TestSuite(),)
    limit = max_buckets or min(os.process_cpu_count() or 1, len(units))
    limit = max(1, min(limit, len(units)))
    buckets: list[tuple[int, unittest.TestSuite]] = [(0, unittest.TestSuite()) for _ in range(limit)]
    for weight, items in units:
        idx = min(range(limit), key=lambda i: buckets[i][0])
        load, target = buckets[idx]
        for item in items:
            target.addTest(item)
        buckets[idx] = (load + weight, target)
    return tuple(b for _, b in buckets if b.countTestCases() or len(list(b))) or (unittest.TestSuite(),)


def check_suite(suite, required, stream, *, parallel=False):
    start = time.perf_counter()
    if parallel:
        *workers, local = split_suite(suite)
        if workers:
            ctx = multiprocessing.get_context("fork") if "fork" in multiprocessing.get_all_start_methods() else None
            with ProcessPoolExecutor(max_workers=len(workers), mp_context=ctx) as pool:
                jobs = [pool.submit(run_suite, group) for group in workers]
                outcomes = [run_suite(local), *(job.result() for job in jobs)]
        else:
            outcomes = [run_suite(local)]
    else:
        outcomes = [run_suite(suite)]
    return summarize(outcomes, required, stream, time.perf_counter() - start)


def main() -> int:
    ruff_bin = shutil.which("ruff")
    rules = "E9,F,B,EXE,I,UP,PLW1510,C408,SIM102,SIM117,FURB167,FURB188"
    lint_cmd = (
        [ruff_bin, "check", "--isolated", "--no-cache", "--select", rules, "."]
        if ruff_bin
        else ["uvx", "ruff@0.17.7", "check", "--isolated", "--no-cache", "--select", rules, "."]
    )
    try:
        lint = subprocess.Popen(lint_cmd, cwd=ROOT)
    except FileNotFoundError:
        sys.exit("未找到 ruff（或 uvx），请先安装 ruff 或 uv。")
    os.chdir(ROOT)
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.path.insert(0, str(ROOT))
    mods = expected_modules()
    if not mods:
        lint.wait()
        print("FAIL 未发现任何测试模块", file=sys.stderr)
        return 1
    suite = unittest.TestLoader().discover(str(ROOT / "tests"))
    suite_rc = check_suite(suite, mods, sys.stderr, parallel=True)
    lint_rc = lint.wait()
    return lint_rc or suite_rc


if __name__ == "__main__":
    sys.exit(main())
