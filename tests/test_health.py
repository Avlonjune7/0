from contextlib import redirect_stderr, redirect_stdout
import io
import subprocess
import unittest
from unittest.mock import patch

from scripts import health


class HealthTest(unittest.TestCase):
    def inspect(self, *args, codes=(), end=b"a" * 40, start=b"a" * 40):
        # Never recursively invoke the repository suite from itself.
        heads = iter([start, end])
        results = iter(codes)

        def fake(command, **kwargs):
            if command[0] == "git":
                return subprocess.CompletedProcess(command, 0, next(heads) + b"\n")
            return subprocess.CompletedProcess(command, next(results, 0), b"secret", b"secret")

        out = io.StringIO()
        with patch.object(subprocess, "run", side_effect=fake) as calls, redirect_stdout(out), redirect_stderr(out):
            code = health.main(args)
        self.assertNotIn("secret", out.getvalue())
        return code, out.getvalue(), [call.args[0] for call in calls.call_args_list]

    def test_default_readonly_silent_and_pinned(self):
        code, output, commands = self.inspect()
        self.assertEqual((code, output), (0, ""))
        self.assertEqual([cmd[2:] for cmd in commands[1:-1]], [
            ("scripts/audit_skills.py",),
            ("scripts/deploy.py", "--revision", "a" * 40, "--check", "--verbose"),
            ("scripts/delivery_hooks.py", "--check"),
        ])

    def test_failures_are_reported_together_without_logs(self):
        code, output, _ = self.inspect(codes=[1, 2, 3])
        self.assertEqual(code, 1)
        for script in ("audit_skills", "deploy", "delivery_hooks"):
            self.assertIn(f"{script}.py", output)

    def test_missing_or_changed_revision_never_passes(self):
        code, _, commands = self.inspect(start=b"bad")
        self.assertEqual((code, len(commands)), (1, 1))
        self.assertEqual(self.inspect(end=b"b" * 40)[0], 1)

    def test_recheck_keeps_first_failure_and_only_retries_failures(self):
        for flags, codes, attempts, message in (
            (["--verify"], [1], 1, "失败"),
            (["--recheck"], [0], 1, ""),
            (["--recheck"], [1, 0], 2, "复测通过"),
            (["--recheck"], [1, 1], 2, "连续失败"),
        ):
            with self.subTest(codes=codes):
                code, output, commands = self.inspect(*flags, codes=[0, 0, 0, *codes])
                self.assertEqual(code, codes[0])
                self.assertIn(message, output)
                self.assertEqual(commands[4:-1], [(*health.VERIFY, "a" * 40)] * attempts)

    def test_sanitized_unittest_identifiers(self):
        result = subprocess.CompletedProcess([], 1, stderr=(
            b"FAIL: test_payment (test_order.Payments.test_payment)\n"
            b"ERROR: test_cart (test_web.Cart) (input='private')\n"
            b"AssertionError: private content\n"))
        self.assertEqual(health.failures(result), ["test_order.Payments.test_payment", "test_web.Cart.test_cart"])
