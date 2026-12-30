#!/bin/bash
set -euo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

fail() {
    printf '安装中止：%s\n' "$1" >&2
    exit 1
}

[[ $(id -u) == 0 ]] || fail '请使用 root 运行。'
[[ -r /etc/os-release ]] || fail '无法识别操作系统。'
# shellcheck source=/dev/null
. /etc/os-release
[[ ${ID:-} == debian && ${VERSION_ID:-} =~ ^(12|13)$ ]] || fail '仅支持 Debian 12/13。'
[[ $(uname -m) == x86_64 ]] || fail '仅支持 amd64 架构。'
[[ -d /run/systemd/system ]] || fail '需要正在运行的 systemd。'
printf '正在准备 @APP@ 安装环境（Debian %s amd64）\n' "$VERSION_ID"

missing=()
for tool in python3 openssl curl; do
    command -v "$tool" >/dev/null || missing+=("$tool")
done
[[ -s /etc/ssl/certs/ca-certificates.crt ]] || missing+=(ca-certificates)
if (( ${#missing[@]} )); then
    apt-get update || fail '更新软件源失败，请检查网络和 APT 配置。'
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${missing[@]}" || fail '安装基础依赖失败。'
fi

umask 077
work=$(mktemp -d /tmp/@APP@.XXXXXXXX) || fail '无法创建临时目录。'
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cat >release.pub <<'KEY'
@PUBLIC_KEY@
KEY
for asset in @APP@-manager.py @APP@-manager.sig; do
    curl -q -fsS --proto '=https' --connect-timeout 10 --max-time 60 --retry 2 \
        "https://get.ktkk.net/$asset" -o "$asset" || fail "下载 $asset 失败，请检查网络和安装入口。"
done
openssl pkeyutl -verify -pubin -inkey release.pub -rawin -in @APP@-manager.py \
    -sigfile @APP@-manager.sig >/dev/null || fail '管理器签名验证失败，请核对发布文件。'
printf '管理器签名验证通过，开始安装 @APP@。\n'
python3 -I @APP@-manager.py install
