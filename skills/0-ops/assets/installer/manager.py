#!/usr/bin/python3 -I
"""Standalone manager for a stateless Debian service. Render with installer.py."""
import argparse
import getpass
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import warnings
from contextlib import contextmanager
from pathlib import Path

APP = "@APP@"
REPO = "@REPO@"
PORT = int("@PORT@")
PIN = Path(__file__).resolve().with_name("release.pub")
_TOKEN = Path("/etc/deploy/github.token")


class InstallerError(Exception):
    """Only use for messages safe to display to the operator."""


class _AssetRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urllib.parse.urlsplit(newurl)
        if url.scheme != "https" or url.netloc not in {
            "release-assets.githubusercontent.com", "objects.githubusercontent.com"
        }:
            raise InstallerError("拒绝非 GitHub 发行文件重定向")
        return urllib.request.Request(newurl)


def _private_path(path, mode):
    info = path.lstat()
    if info.st_uid != 0 or info.st_mode != mode:
        raise InstallerError(f"请检查 {path} 的文件类型、root 属主和权限")


def _read_token():
    _TOKEN.parent.mkdir(mode=0o700, exist_ok=True)
    _private_path(_TOKEN.parent, stat.S_IFDIR | 0o700)
    try:
        _private_path(_TOKEN, stat.S_IFREG | 0o600)
    except FileNotFoundError:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            try:
                return getpass.getpass("GitHub read token: ").strip(), True
            except (getpass.GetPassWarning, EOFError, OSError):
                raise InstallerError("首次授权需在本机交互终端隐藏输入令牌") from None
    return _TOKEN.read_text().strip(), False


def _save_token(token):
    # Publish only a complete credential. A concurrent project may have won.
    with tempfile.NamedTemporaryFile(dir=_TOKEN.parent) as tmp:
        tmp.write(token.encode())
        tmp.flush()
        os.fsync(tmp.fileno())
        try:
            os.link(tmp.name, _TOKEN)
        except FileExistsError:
            raise InstallerError("共享授权已变化，请重新执行以复用现有令牌") from None


def verify_release(directory, tag):
    manifest = directory / "manifest.json"
    result = subprocess.run(
        ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", PIN, "-rawin",
         "-in", manifest, "-sigfile", directory / "manifest.sig"],
        capture_output=True, timeout=15, check=False)
    if result.returncode:
        raise InstallerError("发行清单验签失败")
    doc = json.loads(manifest.read_bytes())
    if not (doc["test"] is False and doc["repository"] == REPO
            and doc["platform"] == "linux-amd64" and doc["version"] == tag
            and re.fullmatch(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", tag)
            and re.fullmatch("[a-f0-9]{40}", doc["commit"])):
        raise InstallerError("发行清单与正式版本、仓库、平台或提交不匹配")
    with (directory / f"{APP}-linux-amd64").open("rb") as binary:
        if hashlib.file_digest(binary, "sha256").hexdigest() != doc["sha256"]:
            raise InstallerError("发行文件 SHA-256 校验失败")
    return doc


def fetch_release(directory: Path, current=None):
    try:
        token, fresh = _read_token()
        if not re.fullmatch("[a-zA-Z0-9_]+", token):
            raise InstallerError("GitHub 令牌为空或格式不正确")
        client = urllib.request.build_opener(_AssetRedirect())

        def get(path, media):
            req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/{path}",
                                         headers={"Accept": media})
            req.add_unredirected_header("Authorization", "Bearer " + token)
            return client.open(req, timeout=90)

        with get("latest", "application/vnd.github+json") as response:
            release = json.load(response)
        if release["draft"] is not False or release["prerelease"] is not False:
            raise InstallerError("只允许安装正式版")
        if current and not fresh and release["tag_name"] == current["version"]:
            return current
        for name in ("manifest.json", "manifest.sig", f"{APP}-linux-amd64"):
            ids = [a["id"] for a in release["assets"] if a["name"] == name and a["state"] == "uploaded"]
            if len(ids) != 1 or type(ids[0]) is not int:
                raise InstallerError(f"未找到唯一已上传文件 {name}")
            with (
                get(f"assets/{ids[0]}", "application/octet-stream") as response,
                (directory / name).open("xb") as stream,
            ):
                shutil.copyfileobj(response, stream)
        doc = verify_release(directory, release["tag_name"])
        if fresh:
            _save_token(token)
        return doc
    except InstallerError:
        raise
    except Exception:  # noqa: BLE001
        # Network exceptions may contain signed URLs. Do not surface them.
        raise InstallerError("获取发行包失败，请检查网络、仓库只读授权及发行文件") from None


BASE = Path("/opt") / APP
UNIT = Path("/etc/systemd/system") / (APP + ".service")
COMMAND = Path("/usr/local/bin") / APP
CURRENT = BASE / "current"
PREVIOUS = BASE / "previous"
BINARY = APP + "-linux-amd64"
URL = f"http://127.0.0.1:{PORT}"
SERVICE = f"""[Unit]
Description={APP}
After=network.target

[Service]
DynamicUser=yes
Environment=LISTEN=127.0.0.1:{PORT}
ExecStart={CURRENT / BINARY}
Restart=on-failure
RestartSec=3
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes

[Install]
WantedBy=multi-user.target
"""


def ctl(action):
    cmd = ["systemctl", action]
    if action != "daemon-reload":
        cmd.append(UNIT.name)
    if action == "is-active":
        cmd.append("--quiet")
    subprocess.run(cmd, check=True, timeout=120)


def installed(link=None):
    if link is None:
        link = CURRENT
    if not link.is_symlink() or link.resolve().parent != BASE:
        raise InstallerError("未安装或版本链接异常，请检查安装目录。")
    return verify_release(link, link.resolve().name)


class _LocalOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise InstallerError("拒绝健康检查重定向。")


def healthy(doc, attempts=1):
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}), _LocalOnly())
    for attempt in range(attempts):
        try:
            ctl("is-active")
            with client.open(URL + "/api/version", timeout=2) as response:
                data = json.loads(response.read(16384))
                if (response.status == 200 and response.url == URL + "/api/version"
                        and data["version"] == doc["version"] and data["commit"] == doc["commit"]):
                    print(f"{APP} {doc['version']} 运行正常  {URL}")
                    return
        except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
            pass
        if attempt + 1 < attempts:
            time.sleep(1)
    raise InstallerError(f"服务未就绪或运行版本不符，请执行 {APP} logs。")


def point(link, target):
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        new = Path(tmp) / "link"
        new.symlink_to(target)
        new.replace(link)


def activate(target, doc):
    old = CURRENT.resolve() if CURRENT.is_symlink() else None
    if old:
        prior = installed()
    point(CURRENT, target)
    try:
        ctl("restart")
        healthy(doc, 20)
    except (Exception, KeyboardInterrupt) as failure:
        if old:
            point(CURRENT, old)
            ctl("restart")
            healthy(prior, 20)
            raise InstallerError("切换失败，已恢复并验证原版本。") from failure
        ctl("stop")
        CURRENT.unlink()
        raise InstallerError("首装验活失败，服务已停止，请检查日志后重试。") from failure
    if old:
        point(PREVIOUS, old)


def deploy(first=False):
    prior = None if first else installed()
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        stage = Path(tmp)
        doc = fetch_release(stage, prior)
        target = BASE / doc["version"]
        if not first:
            if prior["version"] == doc["version"]:
                if prior != doc:
                    raise InstallerError("同版本清单发生变化，拒绝覆盖。")
                return healthy(prior)
            if tuple(map(int, target.name[1:].split("."))) < tuple(map(int, prior["version"][1:].split("."))):
                raise InstallerError("拒绝降级，请使用 rollback。")
        if target.exists():
            if target.is_symlink() or verify_release(target, target.name) != doc:
                raise InstallerError("已有版本目录与发行包不符。")
        else:
            (stage / BINARY).chmod(0o755)
            stage.chmod(0o755)
            stage.rename(target)
    activate(target, doc)


def check_layout(detached=False):
    if (BASE.is_symlink() or BASE.stat().st_uid != 0 or BASE.stat().st_mode & 0o022
            or (BASE / "release.pub").read_bytes() != PIN.read_bytes()
            or (not detached and (not COMMAND.is_symlink() or COMMAND.readlink() != BASE / "manager.py"
                                  or UNIT.is_symlink() or UNIT.read_text() != SERVICE))):
        raise InstallerError("安装归属或服务定义不匹配，请核对后再操作。")
    if (BASE / "manager.py").read_bytes() != Path(__file__).read_bytes():
        if detached:
            raise InstallerError(f"{BASE} 中的管理器与下载版本不一致，拒绝覆盖。"
                                 "确认是本项目卸载残留后，将整个目录移至安全位置备份，再重新运行引导。")
        raise InstallerError("在用管理器不匹配，拒绝覆盖。")


def install():
    import pwd

    detached = not os.path.lexists(COMMAND) and not os.path.lexists(UNIT)
    if BASE.exists() or BASE.is_symlink():
        check_layout(detached)
    elif not detached:
        raise InstallerError("已有同名命令或服务，拒绝接管。")
    if detached:
        try:
            pwd.getpwnam(APP)
        except KeyError:
            pass
        else:
            raise InstallerError("已有同名用户，拒绝复用。")
        if (shutil.which(APP)
                or subprocess.check_output(["systemctl", "show", "-p", "LoadState", "--value",
                                            UNIT.name], text=True).strip() != "not-found"):
            raise InstallerError("已有同名命令或服务，拒绝接管。")
        if not BASE.exists():
            with tempfile.TemporaryDirectory(dir=BASE.parent) as tmp:
                stage = Path(tmp) / APP
                stage.mkdir()
                stage.chmod(0o755)
                shutil.copyfile(PIN, stage / "release.pub")
                shutil.copyfile(__file__, stage / "manager.py")
                (stage / "manager.py").chmod(0o700)
                stage.rename(BASE)
        COMMAND.symlink_to(BASE / "manager.py")
        try:
            with UNIT.open("x") as unit:
                unit.write(SERVICE)
        except Exception:
            COMMAND.unlink()
            raise
        UNIT.chmod(0o644)
    ctl("daemon-reload")
    if CURRENT.is_symlink():
        doc = installed()
        ctl("start")
        healthy(doc, 20)
    else:
        deploy(first=True)
    ctl("enable")
    print(f"管理命令：{APP}")


def uninstall():
    check_layout()
    ctl("stop")
    ctl("disable")
    UNIT.unlink()
    ctl("daemon-reload")
    COMMAND.unlink()
    print(f"已移除服务和命令，保留 {BASE}、业务数据与共享授权。")


def doctor():
    check_layout()
    print("服务定义和管理命令正常")
    doc = installed()
    print("已安装版本签名和摘要正常")
    healthy(doc)
    ctl("is-enabled")


def start_service(action):
    doc = installed()
    ctl(action)
    healthy(doc, 20)


def rollback():
    if not os.path.lexists(PREVIOUS):
        raise InstallerError("没有可回滚的上个版本。")
    activate(PREVIOUS.resolve(), installed(PREVIOUS))


ACTIONS = {
    "install": install, "status": lambda: healthy(installed()), "doctor": doctor,
    "version": lambda: print(installed()["version"]), "update": deploy,
    "rollback": rollback,
    "start": lambda: start_service("start"), "restart": lambda: start_service("restart"),
    "stop": lambda: ctl("stop"), "uninstall": uninstall,
    "logs": lambda: subprocess.run(["journalctl", "-u", UNIT.name, "-n", "80", "--no-pager"], check=True),
}


_LABELS = {
    "status": "查看状态", "version": "查看版本", "doctor": "故障诊断",
    "start": "启动服务", "stop": "停止服务", "restart": "重启服务",
    "logs": "查看日志", "update": "更新版本", "rollback": "回滚版本",
    "backup": "备份数据", "restore": "恢复数据", "uninstall": "卸载服务",
}
_CONFIRM = {"stop", "restart", "rollback", "restore", "uninstall"}


@contextmanager
def _installer_lock():
    import fcntl

    # /run is root-owned. Keep the inode in place across invocations.
    fd = os.open(f"/run/{APP}-manager.lock", os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise InstallerError("已有管理任务正在执行，请稍后重试。") from None
        yield


def _installer_menu():
    commands = [name for name in _LABELS if name in ACTIONS]
    print(f"\n  {APP} 管理菜单\n")
    for index, name in enumerate(commands, 1):
        print(f"  {index:2}. {_LABELS[name]}    {APP} {name}")
    print("   0. 退出")
    while True:
        choice = input("请选择操作编号 [0] ").strip()
        if choice in ("", "0"):
            return None
        if choice in map(str, range(1, len(commands) + 1)):
            return commands[int(choice) - 1]
        print("请输入列表中的编号。")


def installer_main(argv=None):
    parser = argparse.ArgumentParser(prog=APP, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("action", nargs="?", choices=sorted(ACTIONS))
    mode.add_argument("--version", action="store_true")
    parser.add_argument("--yes", action="store_true", help="确认指定操作")
    args = parser.parse_args(argv)
    if args.yes and not args.action:
        parser.error("--yes 需要指定操作")
    try:
        if os.geteuid() != 0:
            raise InstallerError("请使用 root 运行管理命令。")
        os.environ["PATH"] = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
        os.umask(0o077)
        interactive = sys.stdin.isatty() and sys.stdout.isatty()
        action = "version" if args.version else args.action
        if not action:
            action = _installer_menu() if interactive else "status"
        if action is None:
            return 0
        if action in _CONFIRM and not args.yes:
            if not interactive:
                raise InstallerError(f"确认{_LABELS[action]}请显式指定 --yes。")
            if input(f"确认对 {APP} 执行{_LABELS[action]}？[y/N] ").strip().lower() != "y":
                print("已取消。")
                return 1
        with _installer_lock():
            ACTIONS[action]()
        return 0
    except InstallerError as error:
        print(error, file=sys.stderr)
    except (EOFError, KeyboardInterrupt):
        print("操作中断，请检查服务状态。", file=sys.stderr)
        return 130
    except Exception as error:  # noqa: BLE001
        # Exceptions may contain private URLs, headers or subprocess arguments.
        print(f"操作失败（{type(error).__name__}），请检查权限和服务日志。", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(installer_main())
