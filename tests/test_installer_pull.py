import hashlib
import io
import json
import runpy
import subprocess
import tempfile
import types
import unittest
import urllib.request
from pathlib import Path
from unittest.mock import Mock, patch


class InstallerPullTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = Path(__file__).resolve().parents[1] / "skills/0-ops"
        src = self.skill / "assets/installer/manager.py"
        self.m = types.ModuleType("pull")
        self.m.__file__ = str(src)
        exec(compile(src.read_bytes().replace(b"@PORT@", b"8080"), str(src), "exec"), vars(self.m))  # noqa: S102
        self.m.APP, self.m.REPO = "demo", "owner/demo"
        self.m.PIN = self.root / "release.pub"
        self.m.InstallerError = RuntimeError
        self.m._TOKEN = self.root / "github.token"

    def test_redirect_never_forwards_token(self):
        req = urllib.request.Request("https://api.github.com/", headers={"Authorization": "secret"})
        redirect = self.m._AssetRedirect().redirect_request
        for url in ["https://objects.githubusercontent.com@evil.com/", "http://objects.githubusercontent.com/"]:
            with self.assertRaises(RuntimeError):
                redirect(req, None, 302, "", {}, url)
        target = redirect(req, None, 302, "", {}, "https://release-assets.githubusercontent.com/file")
        self.assertFalse(target.has_header("Authorization"))

    def test_no_echo_fallback_or_replacement(self):
        with (
            patch.object(self.m, "_private_path", side_effect=[None, FileNotFoundError()]),
            patch("getpass.getpass", side_effect=self.m.getpass.GetPassWarning),
            self.assertRaisesRegex(RuntimeError, "交互终端"),
        ):
            self.m._read_token()
        self.m._save_token("first")
        with self.assertRaises(RuntimeError):
            self.m._save_token("other")
        self.assertEqual(self.m._TOKEN.read_bytes(), b"first")

    def test_current_version_only_reads_metadata(self):
        self.m._read_token = lambda: ("existing", False)
        current = {"version": "v1.2.3"}
        release = {"draft": False, "prerelease": False, "tag_name": current["version"]}
        with patch("urllib.request.build_opener") as opener:
            client = opener.return_value
            client.open.return_value = io.BytesIO(json.dumps(release).encode())
            self.assertIs(self.m.fetch_release(self.root, current), current)
            client.open.assert_called_once()
            self.assertEqual(list(self.root.iterdir()), [])

    def test_rollback_distinguishes_missing_and_invalid_previous(self):
        self.m.PREVIOUS = self.root / "previous"
        self.m.activate = Mock()
        with self.assertRaisesRegex(RuntimeError, "没有可回滚"):
            self.m.ACTIONS["rollback"]()
        self.m.PREVIOUS.touch()
        with self.assertRaisesRegex(RuntimeError, "版本链接异常"):
            self.m.ACTIONS["rollback"]()
        self.m.activate.assert_not_called()

    def test_signed_release(self):
        exe = runpy.run_path(str(self.skill / "scripts/installer.py"))["OPENSSL"]

        def run_ssl(*args):
            subprocess.run([exe, *args], check=True, cwd=self.root, capture_output=True)

        run_ssl("genpkey", "-algorithm", "ED25519", "-out", "key")
        run_ssl("pkey", "-in", "key", "-pubout", "-out", "release.pub")
        binary = b"release"
        doc = {"repository": self.m.REPO, "platform": "linux-amd64", "test": False, "version": "v1.2.3",
                   "commit": "a" * 40, "sha256": hashlib.sha256(binary).hexdigest()}
        names = ["manifest.json", "manifest.sig", "demo-linux-amd64"]
        assets = [{"name": n, "id": i, "state": "uploaded"} for i, n in enumerate(names)]
        release = {"draft": False, "prerelease": False, "tag_name": doc["version"], "assets": assets}
        self.m._read_token = lambda: ("secret", True)
        self.m._save_token = Mock()
        real_run = subprocess.run

        def verify(cmd, **kwargs):
            return real_run([exe, *cmd[1:]], **kwargs)

        for i, changes in enumerate([{"test": True}, {"repository": "old/demo"},
                                     {"platform": "linux-arm64"}, {"version": "v0.0.1"},
                                     {"commit": "short"}, {"sha256": "bad"}, None, {}]):
            with self.subTest(changes=changes):
                manifest = json.dumps(dict(doc, **(changes or {}))).encode()
                (self.root / "manifest").write_bytes(manifest)
                run_ssl("pkeyutl", "-sign", "-inkey", "key", "-rawin", "-in", "manifest", "-out", "sig")
                sig = (self.root / "sig").read_bytes() if changes is not None else b"wrong"
                target = self.root / str(i)
                target.mkdir()
                responses = [json.dumps(release).encode(), manifest, sig, binary]
                with patch("urllib.request.build_opener") as opener, patch("subprocess.run", verify):
                    opener.return_value.open.side_effect = [io.BytesIO(data) for data in responses]
                    if changes == {}:
                        self.assertEqual(self.m.fetch_release(target), doc)
                        self.m._save_token.assert_called_once_with("secret")
                    else:
                        with self.assertRaises(RuntimeError):
                            self.m.fetch_release(target)
                        self.m._save_token.assert_not_called()
