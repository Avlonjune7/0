"""Generate and check get.ktkk.net entries. Never publish or execute downloaded files."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ASSETS = Path(__file__).resolve().parents[1] / "assets/installer"
SITE = "https://get.ktkk.net/"
OPENSSL = (
    Path(r"D:\code\cli\git\ucrt64\bin\openssl.exe")
    if os.name == "nt"
    else Path(shutil.which("openssl") or "/usr/bin/openssl")
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def openssl(*args):
    # Keep passphrase prompts visible for encrypted signing keys.
    stderr = subprocess.PIPE if "-verify" in args else None
    return subprocess.check_output([OPENSSL, *args], timeout=30, stderr=stderr)


def validate(config):
    require(isinstance(config, dict) and set(config) == {"app", "repository", "port", "public_key"},
            "配置仅允许 app、repository、port、public_key")
    app, repo, port, public = (config[k] for k in ("app", "repository", "port", "public_key"))
    require(isinstance(app, str) and re.fullmatch("[a-z][a-z0-9-]{0,30}", app), "项目名不合法")
    require(isinstance(repo, str) and re.fullmatch("[A-Za-z0-9-]+/[A-Za-z0-9_-][A-Za-z0-9_.-]*", repo),
            "仓库应为 OWNER/REPO")
    require(type(port) is int and 1024 <= port <= 65535, "端口应为 1024–65535")
    require(isinstance(public, str) and re.fullmatch(
        r"-----BEGIN PUBLIC KEY-----\nMCowBQYDK2VwAyEA[A-Za-z0-9+/]{43}=\n-----END PUBLIC KEY-----",
        public), "需要 Ed25519 公钥 PEM")
    return config


def render(config):
    app, repo = config["app"], config["repository"]
    template = (ASSETS / "manager.py").read_text(encoding="utf-8")
    manager = (template.replace("@APP@", app).replace("@REPO@", repo)
               .replace("@PORT@", str(config["port"])).encode())
    compile(manager, app + "-manager.py", "exec")
    script = (ASSETS / "bootstrap.sh").read_text(encoding="utf-8")
    return script.replace("@APP@", app).replace("@PUBLIC_KEY@", config["public_key"]).encode(), manager


def sign(key, file, signature):
    openssl("pkeyutl", "-sign", "-inkey", key, "-rawin", "-in", file, "-out", signature)


def check_signature(public, file, signature):
    with tempfile.TemporaryDirectory() as tmp:
        pin = Path(tmp) / "release.pub"
        pin.write_bytes(public.encode() + b"\n")
        openssl("pkeyutl", "-verify", "-pubin", "-inkey", pin, "-rawin",
                "-in", file, "-sigfile", signature)


def verify_entry(config, directory, online=False, existing=False):
    app = config["app"]
    names = (app, app + "-manager.py", app + "-manager.sig")
    paths = [directory / name for name in names]
    for path in paths:
        require(not path.is_symlink() and path.is_file() and 0 < path.stat().st_size <= 2**20,
                f"缺失或异常文件 {path.name}")
    entry, manager, signature = paths
    check_signature(config["public_key"], manager, signature)
    if existing:
        # Only accept previously reviewed, local reference files. Never execute them.
        script = entry.read_bytes()
        require(script.startswith(b"#!/bin/bash\n") and config["public_key"].encode() in script
                and SITE.encode() in script and all(name.encode() in script for name in names[1:]),
                "引导地址、资产名或公钥不匹配")
        bindings = [ast.literal_eval(node.value) for node in ast.parse(manager.read_bytes()).body
                    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "REPO"
                                                            for t in node.targets)]
        require(bindings == [config["repository"]], "管理器仓库绑定不匹配")
    else:
        require((entry.read_bytes(), manager.read_bytes()) == render(config),
                "文件与本版骨架或项目配置不符，复用已审查旧版请指定 --existing")
    if online:
        for path in paths:
            url = SITE + path.name
            response = subprocess.check_output(
                ["curl", "-qfsS", "--proto", "=https", "--max-time", "30", "--retry", "2",
                 "--max-filesize", "1048576", "--write-out", "%{http_code}", url], timeout=100)
            require(response == path.read_bytes() + b"200", f"{url} 状态或内容不符")
        print("公网三文件与本地一致，未执行安装")
    print(f"{app} 本地入口、仓库绑定与管理器签名通过")


def package(config, args, out):
    require(re.fullmatch(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", args.version)
            and re.fullmatch("[0-9a-f]{40}", args.commit), "需要 vX.Y.Z 和完整提交哈希")
    binary = out / (config["app"] + "-linux-amd64")
    shutil.copyfile(args.binary, binary)
    with binary.open("rb") as stream:
        header = stream.read(20)
        require(header[:6] == b"\x7fELF\x02\x01" and header[18:] == b"\x3e\x00",
                "需要 Linux amd64 ELF 文件")
        stream.seek(0)
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    doc = dict(repository=config["repository"], version=args.version, commit=args.commit,
               platform="linux-amd64", sha256=digest, test=False)
    manifest, sig = out / "manifest.json", out / "manifest.sig"
    manifest.write_bytes(json.dumps(doc, sort_keys=True).encode())
    sign(args.key, manifest, sig)
    check_signature(config["public_key"], manifest, sig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("installer.json"))
    modes = parser.add_subparsers(dest="mode", required=True)
    init = modes.add_parser("init", help="生成无凭据的项目定义")
    init.add_argument("--app", required=True)
    init.add_argument("--repo", required=True)
    init.add_argument("--port", type=int, required=True)
    init.add_argument("--public-key", type=Path, required=True)
    entry = modes.add_parser("build", help="生成公开三文件")
    private = modes.add_parser("package", help="生成私有发行包")
    for build in (entry, private):
        build.add_argument("--out", type=Path, required=True, help="必须是新目录")
        build.add_argument("--key", type=Path, required=True, help="仓库外 Ed25519 私钥")
    private.add_argument("--binary", type=Path, required=True)
    private.add_argument("--version", required=True)
    private.add_argument("--commit", required=True)
    verify = modes.add_parser("verify", help="只读核对入口")
    verify.add_argument("--directory", required=True, type=Path)
    verify.add_argument("--online", action="store_true", help="逐文件回读 get.ktkk.net")
    verify.add_argument("--existing", action="store_true", help="使用已审查的兼容入口作为比对基准")
    args = parser.parse_args()
    try:
        if args.mode == "init":
            data = validate(dict(app=args.app, repository=args.repo, port=args.port,
                                 public_key=args.public_key.read_text(encoding="ascii").strip()))
            with args.config.open("x", encoding="utf-8", newline="\n") as file:
                print(json.dumps(data, indent=2), file=file)
            return
        config = validate(json.loads(args.config.read_bytes()))
        if args.mode == "verify":
            return verify_entry(config, args.directory, args.online, args.existing)
        require(args.out.parent.is_dir(), f"请先创建有效的输出父目录：{args.out.parent}")
        require(not os.path.lexists(args.out), "输出目录已存在，拒绝覆盖")
        root = args.config.resolve().parent
        repo = next((p for p in (root, *root.parents)
                     if (p / ".git/HEAD").is_file() or (p / ".git").is_file()), root)
        require(not args.key.resolve().is_relative_to(repo), "签名私钥必须放在项目外")
        public = openssl("pkey", "-in", args.key, "-pubout").decode("ascii").replace("\r\n", "\n")
        require(public.strip() == config["public_key"],
                "私钥与项目公钥不匹配")
        with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
            out = Path(tmp) / args.mode
            out.mkdir()
            if args.mode == "build":
                entry, tool = render(config)
                app = config["app"]
                (out / app).write_bytes(entry)
                manager = out / (app + "-manager.py")
                manager.write_bytes(tool)
                sign(args.key, manager, out / (app + "-manager.sig"))
                verify_entry(config, out)
            else:
                package(config, args, out)
            out.rename(args.out)
        print(f"{args.mode} 完成：{args.out}，未发布")
    except (ValueError, OSError, SyntaxError, subprocess.SubprocessError) as error:
        parser.exit(1, f"检查失败：{error}\n")


if __name__ == "__main__":
    main()
