import io
import unittest
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

CLI = Path(__file__).resolve().parents[1] / "skills/0-ops/assets/installer/manager.py"


class InstallerCliTest(unittest.TestCase):
    def setUp(self):
        self.actions = {name: Mock() for name in
                        ["install", "status", "version", "update", "doctor", "stop", "rollback", "restore", "uninstall"]}
        self.ns = {"__name__": "manager", "__file__": str(CLI)}
        exec(compile(CLI.read_bytes().replace(b"@PORT@", b"8080"), str(CLI), "exec"), self.ns)  # noqa: S102
        self.ns.update(APP="demo", ACTIONS=self.actions)
        self.ns["_installer_lock"] = Mock(side_effect=nullcontext)

    def invoke(self, *args, tty=False, answers=(), uid=0):
        self.output = io.StringIO()
        with (patch("os.geteuid", return_value=uid, create=True), patch("os.umask"), patch("os.environ", {}),
              patch("sys.stdin.isatty", return_value=tty), redirect_stdout(self.output),
              patch.object(self.output, "isatty", return_value=tty), redirect_stderr(self.output),
              patch("builtins.input", side_effect=answers)):
            return self.ns["installer_main"](args)

    def test_redirected_status_install_and_version(self):
        for args, action in [((), "status"), (("install",), "install"), (("--version",), "version")]:
            self.assertEqual(self.invoke(*args), 0)
            self.actions[action].assert_called_once_with()

    def test_detached_manager_mismatch_requires_manual_recovery(self):
        base = Mock()
        base.is_symlink.return_value = False
        base.stat.return_value = Mock(st_uid=0, st_mode=0o755)
        pin, manager = Mock(), Mock()
        base.__truediv__ = Mock(side_effect={"release.pub": pin, "manager.py": manager}.__getitem__)
        manager.read_bytes.return_value = b"old"
        self.ns.update(BASE=base, PIN=pin)
        check = self.ns["check_layout"]
        with self.assertRaisesRegex(self.ns["InstallerError"], "拒绝覆盖.*备份"):
            check(detached=True)
        manager.write_bytes.assert_not_called()
        manager.read_bytes.return_value = CLI.read_bytes()
        check(detached=True)
        self.ns["PIN"] = Mock()
        with self.assertRaisesRegex(self.ns["InstallerError"], "安装归属"):
            check(detached=True)

    def test_menu_lists_only_supported_commands(self):
        self.assertEqual(self.invoke(tty=True, answers=["99", "1"]), 0)
        self.actions["status"].assert_called_once_with()
        self.assertIn("demo doctor", self.output.getvalue())
        self.assertNotIn("demo restart", self.output.getvalue())
        self.assertEqual(self.invoke(tty=True, answers=["0"]), 0)
        self.ns["_installer_lock"].assert_called_once()

    def test_confirmation_and_noninteractive_refusal(self):
        for action in ("stop", "restore", "rollback", "uninstall"):
            self.assertNotEqual(self.invoke(action), 0)
            self.assertNotEqual(self.invoke(action, tty=True, answers=[""]), 0)
            self.actions[action].assert_not_called()
            self.assertEqual(self.invoke(action, "--yes"), 0)
            self.actions[action].assert_called_once_with()
        with self.assertRaises(SystemExit):
            self.invoke("--yes", tty=True)

    def test_failure_does_not_leak_details(self):
        self.actions["update"].side_effect = RuntimeError("secret")
        self.assertEqual(self.invoke("update"), 1)
        self.assertNotIn("secret", self.output.getvalue())
        self.assertEqual(self.invoke("install", uid=1000), 1)
        self.ns["_installer_lock"].side_effect = self.ns["InstallerError"]("busy")
        self.assertEqual(self.invoke("install"), 1)
        self.assertIn("busy", self.output.getvalue())
        self.actions["install"].assert_not_called()
