#!/usr/bin/env bash
# 取一份 python.org 官方的 Python（framework 版），解包到指定目录，不动系统里已有的 Python。最后打印解释器的路径。
#
# 为什么不用 Homebrew 的：Homebrew 的 Python 和 openssl 是按「当前系统版本」编译的（minos 跟着系统走），
# 在新系统上打出来的应用拿到旧系统就打不开。python.org 的安装包一直支持到 macOS 11，sqlite3 是静态链接的，
# openssl 的库就带在框架里，拿到别的 Mac 上依赖最少。
#
# 用法：bash desktop/fetch_python.sh <目录> [版本]      默认 3.12.10（3.12 系列最后一个带 macOS 安装包的版本）
#       python.org 下载慢的话换镜像：PYTHON_MIRROR=https://mirrors.huaweicloud.com/python bash desktop/fetch_python.sh <目录>
set -euo pipefail
DEST="${1:?用法：bash desktop/fetch_python.sh <目录> [版本]}"
VER="${2:-3.12.10}"
MIRROR="${PYTHON_MIRROR:-https://www.python.org/ftp/python}"
FWDEST="$DEST/Library/Frameworks/Python.framework"
FWROOT="$FWDEST/Versions/${VER%.*}"
PY="$FWROOT/bin/python3"
if [ -x "$PY" ] && [ -f "$DEST/.relocated" ]; then echo "$PY"; exit 0; fi
WORK="$(mktemp -d)"
OK=0
trap 'rm -rf "$WORK"; [ "$OK" = 1 ] || rm -rf "$FWDEST"' EXIT

echo "→ 下载 Python ${VER}（${MIRROR}）" >&2
curl -L --fail -s --retry 3 --connect-timeout 20 -o "$WORK/py.pkg" "$MIRROR/$VER/python-$VER-macos11.pkg"
SIZE="$(stat -f%z "$WORK/py.pkg" 2>/dev/null || stat -c%s "$WORK/py.pkg")"
[ "$SIZE" -gt 20000000 ] || { echo "✗ 安装包没下完整（${SIZE} 字节），换个网络或镜像再试" >&2; exit 1; }
pkgutil --expand-full "$WORK/py.pkg" "$WORK/x"
# 安装包里的 Payload 目录本身就是框架内容（里面没有再套一层 Python.framework）
PAYLOAD="$WORK/x/Python_Framework.pkg/Payload"
[ -d "$PAYLOAD/Versions" ] || { echo "✗ 安装包里没找到 Python.framework" >&2; exit 1; }
mkdir -p "$DEST/Library/Frameworks"
rm -rf "$FWDEST"
cp -a "$PAYLOAD" "$FWDEST"
chmod -R u+w "$FWDEST" 2>/dev/null || true

# python.org 的框架是按「装在 /Library/Frameworks」编译的：启动器和 _ssl 这类模块都用绝对路径找库，
# 挪了地方就起不来。把这些绝对路径改成相对各自的路径（@loader_path），这份拷贝放在哪都能用。
ORIG="/Library/Frameworks/Python.framework/Versions/${VER%.*}"
FIXED=0
while IFS= read -r -d '' f; do
  DEPS="$(otool -L "$f" 2>/dev/null | awk -v old="$ORIG/" 'index($1, old) == 1 { print $1 }' | sort -u)"
  [ -n "$DEPS" ] || continue
  UPS="$(printf '%s' "${f#"$FWROOT"}" | awk -F/ '{ for (i = 2; i < NF; i++) printf "../" }')"
  ARGS=()
  while IFS= read -r dep; do
    ARGS+=(-change "$dep" "@loader_path/$UPS${dep#"$ORIG/"}")
  done <<< "$DEPS"
  install_name_tool "${ARGS[@]}" "$f" 2>/dev/null
  codesign -f -s - "$f" 2>/dev/null
  FIXED=$((FIXED + 1))
done < <(find "$FWROOT" -type f \( -path "$FWROOT/bin/*" -o -name '*.so' -o -name '*.dylib' -o -name 'Python' \) -not -path '*/Headers/*' -print0)

"$PY" -c 'import hashlib, sqlite3, ssl, sysconfig, sys; ssl.create_default_context(); sys.exit(0 if sysconfig.get_config_var("PYTHONFRAMEWORK") else 1)' \
  || { echo "✗ 解包出来的 Python 跑不起来（修了 ${FIXED} 个文件）" >&2; exit 1; }
touch "$DEST/.relocated"
OK=1
echo "   修了 ${FIXED} 个二进制文件的库路径" >&2
echo "$PY"
