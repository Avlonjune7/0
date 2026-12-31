"""Exercise the actual offline builder, verification gates and switch logic."""
import io
import json
import runpy
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, call, patch

TOOL = Path(__file__).resolve().parents[1] / "skills/0-ops/scripts/installer.py"


class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.tool = runpy.run_path(str(TOOL))
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.project = self.base / "project"
        self.project.mkdir()
        self.config = self.project / "installer.json"
        self.public = self.project / "entry"
        self.key = self.base / "key"
        self.pin = self.base / "release.pub"
        ssl = self.tool["openssl"]
        ssl("genpkey", "-algorithm", "Ed25519", "-out", self.key)
        ssl("pkey", "-in", self.key, "-pubout", "-out", self.pin)
        self.run_tool("init", "--app", "demo", "--repo", "org/demo", "--port", "8080",
                      "--public-key", self.pin)
        self.data = json.loads(self.config.read_bytes())

    def run_tool(self, *args):
        self.stderr = io.StringIO()
        with (patch("sys.argv", [str(TOOL), "--config", str(self.config), *map(str, args)]),
              redirect_stdout(io.StringIO()), redirect_stderr(self.stderr)):
            self.tool["main"]()

    def build(self):
        self.run_tool("build", "--out", self.public, "--key", self.key)
        self.assertEqual({p.name for p in self.public.iterdir()},
                         {"demo", "demo-manager.py", "demo-manager.sig"})
        return runpy.run_path(str(self.public / "demo-manager.py"))["installer_main"].__globals__

    def test_invalid_input_and_private_material(self):
        for field, value in [("app", "../bad"), ("repository", "org/$(foo)"),
                             ("port", True), ("public_key", "not a key"), ("token", "secret")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.tool["validate"]({**self.data, field: value})
        with self.assertRaises(SystemExit):
            self.run_tool("build", "--out", self.public, "--key", self.project / "inside")
        with self.assertRaises(SystemExit):
            self.run_tool("build", "--out", self.base / "missing/out", "--key", self.key)
        self.assertIn("输出父目录", self.stderr.getvalue())
        self.assertFalse(self.public.exists())
        self.build()
        with self.assertRaises(SystemExit):
            self.run_tool("build", "--out", self.public, "--key", self.key)

    def test_gateway_and_tamper(self):
        self.build()
        verify = self.tool["verify_entry"]
        verify(self.data, self.public, existing=True)
        with self.assertRaisesRegex(ValueError, "仓库绑定"):
            verify(dict(self.data, repository="org/renamed"), self.public, existing=True)
        original = subprocess.check_output

        def curl(cmd, **kwargs):
            if cmd[0] != "curl":
                return original(cmd, **kwargs)
            url = cmd[-1]
            self.assertTrue(url.startswith("https://get.ktkk.net/"))
            return (self.public / url.split("/")[-1]).read_bytes() + b"200"

        with patch("subprocess.check_output", side_effect=curl) as requests:
            verify(self.data, self.public, online=True)
            self.assertEqual(sum(c.args[0][0] == "curl" for c in requests.call_args_list), 3)
        for wrong in [b"<html>home</html>200", b"404", (self.public/"demo").read_bytes()+b"302"]:
            with patch("subprocess.check_output", side_effect=lambda cmd, wrong=wrong, **kw:
                       wrong if cmd[0] == "curl" else original(cmd, **kw)), self.assertRaises(ValueError):
                verify(self.data, self.public, online=True)
        (self.public/"demo-manager.py").write_bytes(b"tampered")
        with self.assertRaises(subprocess.CalledProcessError):
            verify(self.data, self.public)

    def test_private_package_interoperability(self):
        m = self.build()
        out = self.project / "private"
        binary = self.base / "server"
        binary.write_bytes(b"\x7fELF\x02\x01" + bytes(12) + b"\x3e\x00payload")
        self.run_tool("package", "--out", out, "--key", self.key, "--binary", binary,
                      "--version", "v2.0.1", "--commit", "a"*40)
        self.assertEqual({p.name for p in out.iterdir()},
                         {"demo-linux-amd64", "manifest.json", "manifest.sig"})
        m["PIN"] = self.pin
        run = subprocess.run
        exe = self.tool["OPENSSL"]
        with patch("subprocess.run", side_effect=lambda cmd, **kw: run([exe, *cmd[1:]], **kw)):
            self.assertEqual(m["verify_release"](out, "v2.0.1")["commit"], "a"*40)
            (out / "demo-linux-amd64").write_bytes(b"other")
            with self.assertRaisesRegex(m["InstallerError"], "SHA-256"):
                m["verify_release"](out, "v2.0.1")

    def test_revert_and_recheck_on_health_failure(self):
        m = self.build()
        old, new = self.base/"v1", self.base/"v2"
        m.update(CURRENT=Mock(), PREVIOUS=Mock(), installed=Mock(return_value="prior"),
                 ctl=Mock(), point=Mock(), healthy=Mock(side_effect=[ValueError(), None]))
        m["CURRENT"].resolve.return_value = old
        with self.assertRaisesRegex(m["InstallerError"], "恢复并验证"):
            m["activate"](new, "next")
        self.assertEqual(m["point"].call_args_list,
                         [call(m["CURRENT"], new), call(m["CURRENT"], old)])
        self.assertEqual(m["healthy"].call_args_list, [call("next", 20), call("prior", 20)])
        self.assertEqual(m["ctl"].call_args_list, [call("restart"), call("restart")])
