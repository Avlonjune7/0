"""Exercise the rendered entry without contacting a host or invoking a package manager."""
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "skills/0-ops/scripts/installer.py"


class BootstrapTest(unittest.TestCase):
    def test_entry(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        tool = runpy.run_path(str(TOOL))
        tool["openssl"]("genpkey", "-algorithm", "Ed25519", "-out", root / "key")
        public = tool["openssl"]("pkey", "-in", root / "key", "-pubout").decode("ascii").replace("\r\n", "\n").strip()
        render = tool["render"]
        render.__globals__["SITE"] = "https://mirror.invalid/release/"
        entry, _ = render({"app": "demo", "repository": "org/demo", "port": 8080, "public_key": public})
        script = entry.decode()
        script = (script.replace("/etc/os-release", "./os-release")
                  .replace("/run/systemd/system", ".")
                  .replace("/etc/ssl/certs/ca-certificates.crt", "./ca.crt")
                  .replace("/tmp/demo.", "$PWD/demo."))
        fixture = r"""
set -eu
echo ID=debian >os-release
echo VERSION_ID=13 >>os-release
id() { echo 0; }
uname() { echo x86_64; }
unset DEBIAN_FRONTEND
apt-get() {
    [[ ! -e ca.crt ]] || exit 44
    if [[ $1 == update ]]; then return; fi
    [[ ${DEBIAN_FRONTEND:-} == noninteractive && "$*" == "install -y --no-install-recommends ca-certificates" ]] || exit 44
    echo installed >ca.crt
}
python3() {
    [[ -s "$base/ca.crt" && -z ${DEBIAN_FRONTEND:-} ]] || exit 44
    [[ "$*" == "-I demo-manager.py install" && -s release.pub ]] || exit 45
    read -r answer
    printf 'ran %s\n' "$answer"
}
base=$PWD
curl() {
    local url=${@: -3:1} name=${!#}
    [[ "$url" == "https://mirror.invalid/release/$name" ]] || exit 46
    cp "$base/$name" "$name"
}
echo test >demo-manager.py
openssl pkeyutl -sign -inkey key -rawin -in demo-manager.py -out demo-manager.sig
run() { ( . ./entry ) <<<interactive; }
run
echo tampered >>demo-manager.py
set +e
run
[[ $? == 1 ]] || exit 47
rm demo-manager.sig
run
[[ $? == 1 ]] || exit 48
echo VERSION_ID=11 >>os-release
run
[[ $? == 1 ]] || exit 49
! compgen -G 'demo.*'
"""
        (root / "entry").write_text(script, encoding="utf-8", newline="\n")
        result = subprocess.run(["bash", "-c", fixture], cwd=root, timeout=30,
                                capture_output=True, encoding="utf-8", errors="replace", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("ran interactive"), 1)
        for message in ("签名验证失败", "下载 demo-manager.sig 失败", "仅支持 Debian"):
            self.assertIn(message, result.stderr)
