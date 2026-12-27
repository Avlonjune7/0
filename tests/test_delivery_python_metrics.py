import json
from pathlib import Path
import runpy
import unittest


MODULE = runpy.run_path(Path(__file__).resolve().parents[1] / "skills/me-tools/scripts/delivery/python_metrics.py")
analyze, compare = MODULE["analyze"], MODULE["compare"]


class PythonMetricsTest(unittest.TestCase):
    def test_strict_helper_evidence_excludes_nested_or_unreachable_assertions(self):
        result = analyze("""
def nested(x):
    def unused(): assert x
def dead(x):
    return
    assert x
def check(x): assert x
def test_api():
    nested(x)
    dead(x)
    check(x)
""", strict=True)
        self.assertEqual(result["helpers"], ["check"])
        self.assertEqual(result["helper_calls"], [[0, "", "check"]])

    def test_assertions_and_skips_use_syntax(self):
        result = analyze("""
# assert value; pytest.skip()
text = "self.assertEqual(x, y); pytest.xfail()"
@pytest.mark.skip
@unittest.skipIf(flag, 'reason')
def test_value(self):
    assert True
    assert 1 == 1
    assert value or True
    self.assertTrue(True)
    self.assertEqual(1, 1)
    assert value
    self.assertEqual(actual, expected)
    with pytest.raises(ValueError):
        load()
    self.skipTest('reason')
""")
        self.assertEqual((result["assertions"], result["skips"]), (3, 3))

    def test_hoist_and_partial_reduction(self):
        before = analyze("def f(xs, /, *, rows):\n for row in rows:\n  list(xs)\n  sum(xs)")
        before = json.loads(json.dumps(before))
        for body in [" list(xs)\n for row in rows: pass", " for row in rows: sum(xs)"]:
            after = analyze("def f(xs, /, *, rows):\n" + body)
            risk, = compare(before, after)
            self.assertIn("3、4", risk)
            self.assertIn("f(xs)", risk)
            self.assertIn("一次性迭代器", risk)
            self.assertEqual(compare(after, before), [])

    def test_comprehensions_async_and_while(self):
        code = """
class C:
    async def f(self, rows, xs):
        async for row in rows:
            yield {k: sum(xs) for k in row if any(xs)}
        while next(xs, None):
            pass
"""
        self.assertEqual(analyze(code)["iterations"], {"C.f(xs)": [5, 5, 6]})
        self.assertEqual(compare(analyze(code), analyze("\n" + code)), [])

    def test_once_only_shadowed_or_unrelated(self):
        result = analyze("""
def f(xs, rows):
    for row in list(xs):
        def nested():
            return list(xs)
        min(xs, rows)
        obj.sum(xs)
    else:
        list(xs)
    return [list(xs) for xs in sorted(xs)]
""")
        self.assertEqual(result["iterations"], {})

    def test_invalid_input_is_explicit_and_not_a_removal(self):
        bad = analyze("def broken(")
        self.assertTrue(bad["syntax_error"])
        self.assertEqual(compare(analyze("def f(xs):\n while True: sum(xs)"), bad), [])

    def test_original_contract_distinguishes_materialized_inputs_from_iterators(self):
        hoisted = analyze("def f(xs: list[int], ys):\n s = sum(xs)\n return [s*y for y in ys]")
        for annotation in ("list[int]", "tuple[int, ...]", "set", "range", "frozenset[int]"):
            original = analyze(f"def f(xs: {annotation}, ys): return [sum(xs)*y for y in ys]")
            self.assertEqual(compare(original, hoisted), [])
        for annotation in ("Iterable[int]", "Iterator[int]", "T", "list[int] | Iterator[int]"):
            original = analyze(f"def f(xs: {annotation}, ys): return [sum(xs)*y for y in ys]")
            self.assertTrue(compare(original, hoisted))
