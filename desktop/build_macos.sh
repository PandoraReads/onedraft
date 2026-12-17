#!/usr/bin/env bash
# OneDraft macOS 应用版打包（Apple Silicon）。
#
# 打进可执行文件里的：Python 运行时 + 第三方库（PyInstaller）。
# 原样放进 Contents/Resources 的：OneDraft 自己的代码（workbench/ engine/ motion/ …）、ffmpeg、Chromium、转写模型、示例。
# 这样源码运行和应用版跑的是同一份代码；要改行为直接改仓库里的文件就行。
#
# 用法：bash desktop/build_macos.sh
#   产物：dist/OneDraft.app、dist/OneDraft-<版本>-arm64.dmg
# 可选环境变量：
#   ONEDRAFT_VERSION   版本号（默认按日期，如 2026.12.17）
#   BUILD_DIR          中间产物目录（默认 desktop/.build，已在 .gitignore 里）
#   MODELS_DIR         转写模型目录（默认 desktop/.build/models，没有就自动下载）
#   CODESIGN_IDENTITY  签名证书；默认 - （ad-hoc：没公证，第一次打开要右键 → 打开）
#   NOTARY_PROFILE     notarytool 的钥匙串凭证名；设了就提交公证并 staple
#   SKIP_DMG=1         只出 .app
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
BUILD="${BUILD_DIR:-$ROOT/desktop/.build}"; mkdir -p "$BUILD"
DIST="$ROOT/dist"; APP="$DIST/OneDraft.app"
VERSION="${ONEDRAFT_VERSION:-$(date +%Y.%m.%d)}"
VENV="$BUILD/venv"; PY="$VENV/bin/python"
RS="$BUILD/resources"

[ "$(uname -s)" = "Darwin" ] || { echo "只在 macOS 上打包"; exit 1; }
[ "$(uname -m)" = "arm64" ] || echo "⚠ 这台机器不是 Apple Silicon：打出来的包只能在 $(uname -m) 上跑"

echo "== 1/6 构建环境"
if [ ! -x "$PY" ]; then
  # 用 python.org 官方的 Python，不用 Homebrew 的：Homebrew 的 Python / openssl 按当前系统版本编译（minos 跟着系统走），
  # 打出来的应用在旧系统上打不开。已经装了别的 framework 版 Python 可以用环境变量 PYTHON 指定。
  PY3="${PYTHON:-$(bash desktop/fetch_python.sh "$BUILD/python")}"
  "$PY3" -c 'import sysconfig, sys; sys.exit(0 if sysconfig.get_config_var("PYTHONFRAMEWORK") else 1)' \
    || { echo "PyInstaller 的图形应用要用 framework 版的 Python（python.org 安装包）"; exit 1; }
  "$PY3" -m venv "$VENV"
fi
# 包里的 OpenSSL 不认系统钥匙串，默认证书路径还写死在 /Library/Frameworks（只有装过 python.org Python 的机器才有）。
# 构建时 pip 走 HTTPS、运行时调大模型 API 都要证书：构建用系统自带的那份，运行时用打进包里的那份（certifi）。
[ -f /etc/ssl/cert.pem ] && export SSL_CERT_FILE="${SSL_CERT_FILE:-/etc/ssl/cert.pem}"
"$PY" -m pip install -q -U pip wheel
"$PY" -m pip install -q -r requirements.txt certifi pyinstaller pywebview
export PLAYWRIGHT_BROWSERS_PATH="$BUILD/ms-playwright"   # Chromium 放在构建目录里，不动用户缓存
CHROME_REV="$("$PY" desktop/build_tools.py chromium-revision)"
if [ ! -d "$PLAYWRIGHT_BROWSERS_PATH/chromium-$CHROME_REV" ]; then "$PY" -m playwright install chromium; fi   # 只要完整版 Chromium，用不到无头壳

echo "== 2/6 资源"
rm -rf "$RS"; mkdir -p "$RS"
rsync -a --exclude '__pycache__' --exclude '.DS_Store' --exclude '*.bak*' --exclude 'renders/' --exclude '.build/' --exclude 'icon/' \
  workbench engine motion covers examples wbpipe tools desktop/launcher.py \
  onedraft.py AGENTS.md README.md THIRD_PARTY.md LICENSE "$RS/"
# 转写模型
MODELS="${MODELS_DIR:-$BUILD/models}"
[ -f "$MODELS/asr/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09/model.int8.onnx" ] || bash tools/fetch_models.sh "$MODELS"
mkdir -p "$RS/models"; cp -R "$MODELS/asr" "$RS/models/asr"
# ffmpeg（带字幕滤镜的那份）+ 依赖库，引用改成包内相对路径
bash desktop/fetch_ffmpeg.sh "$BUILD/conda-ffmpeg"
"$PY" desktop/bundle_tools.py "$RS/bin" "$BUILD/conda-ffmpeg/bin/ffmpeg" "$BUILD/conda-ffmpeg/bin/ffprobe" --search "$BUILD/conda-ffmpeg/lib"
mkdir -p "$RS/licenses"
find "$BUILD/conda-ffmpeg/info/licenses" "$BUILD/conda-ffmpeg/share/licenses" -type f \( -iname 'COPYING*' -o -iname 'LICENSE*' \) -exec cp {} "$RS/licenses/" \; 2>/dev/null || true
# Chromium
CHROME_DIR="$PLAYWRIGHT_BROWSERS_PATH/chromium-$CHROME_REV"
[ -d "$CHROME_DIR" ] || { echo "✗ 没找到下载好的 Chromium：$CHROME_DIR"; exit 1; }
mkdir -p "$RS/chromium"; cp -R "$CHROME_DIR" "$RS/chromium/"
"$PY" desktop/make_icon.py "$BUILD/icon"
echo "   资源体积：$(du -sh "$RS" | cut -f1)"

echo "== 3/6 冻结脚本（PyInstaller）"
# ffmpeg、Chromium、模型不交给 PyInstaller：它会去分析数据目录里每个二进制的依赖并改写它们，Chromium 这种自带整套框架的会被弄坏。
# 这三样（连同根证书）在 PyInstaller 跑完后原样拷进 Contents/Resources。
RS_APP="$BUILD/resources-app"; rm -rf "$RS_APP"; mkdir -p "$RS_APP"
(cd "$RS" && for f in *; do case "$f" in bin|chromium|models|ssl) ;; *) cp -R "$f" "$RS_APP/";; esac; done)
# 根证书：应用里的 OpenSSL 用它校验 HTTPS（见 desktop/launcher.py 的 prepare）
mkdir -p "$RS/ssl"; cp "$("$PY" -c 'import certifi; print(certifi.where())')" "$RS/ssl/cert.pem"
# OneDraft 自己的模块不打进包（运行时从 Resources 里的源码加载），所以要把它们用到的标准库模块显式带上
HID=""; for m in $("$PY" desktop/build_tools.py stdlib-imports .); do HID="$HID --hidden-import $m"; done
"$VENV/bin/pyinstaller" --noconfirm --clean --windowed --onedir --name OneDraft \
  --icon "$BUILD/icon/OneDraft.icns" --osx-bundle-identifier dev.onedraft.app \
  --add-data "$RS_APP:." \
  --collect-all numpy --collect-all sherpa_onnx --collect-all pyJianYingDraft --collect-all playwright \
  --collect-all jieba --collect-all pymediainfo --collect-all webview --collect-all PIL \
  --hidden-import PIL.Image --hidden-import PIL.ImageDraw --hidden-import PIL.ImageFont --hidden-import PIL.ImageFilter --hidden-import PIL.features \
  $HID \
  --exclude-module tkinter --exclude-module matplotlib --exclude-module pytest --exclude-module IPython \
  --distpath "$DIST" --workpath "$BUILD/pyinstaller" --specpath "$BUILD" \
  desktop/launcher.py 2>&1 | tail -4

for d in bin chromium models ssl; do rm -rf "$APP/Contents/Resources/$d"; cp -R "$RS/$d" "$APP/Contents/Resources/"; done
# 整份标准库的源码兜底（去掉测试、IDLE、tk、pip 这些用不到的）。OneDraft 自己的代码不打进可执行文件，
# PyInstaller 不知道它 import 了什么；上面按 ast 扫出来的 hidden-import 难免有漏，漏掉的从这里加载。
STDLIB_SRC="$("$PY" -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')"
mkdir -p "$APP/Contents/Resources/stdlib"
rsync -a --prune-empty-dirs --exclude '__pycache__/' --exclude '*.pyc' --exclude 'site-packages/' --exclude 'test/' --exclude 'idlelib/' \
  --exclude 'tkinter/' --exclude 'turtledemo/' --exclude 'ensurepip/' --exclude 'lib2to3/' --exclude 'lib-dynload/' --exclude 'config-*/' \
  --include '*/' --include '*.py' --exclude '*' "$STDLIB_SRC/" "$APP/Contents/Resources/stdlib/"
echo "== 4/6 收尾：Info.plist、许可"
PLIST="$APP/Contents/Info.plist"
MIN_MACOS="${MIN_MACOS:-$("$PY" desktop/build_tools.py min-macos "$APP")}"
echo "   最低系统版本：macOS $MIN_MACOS"
plutil -replace LSMinimumSystemVersion -string "$MIN_MACOS" "$PLIST"
plutil -replace CFBundleShortVersionString -string "$VERSION" "$PLIST"
plutil -replace CFBundleVersion -string "$VERSION" "$PLIST"
plutil -replace CFBundleDisplayName -string "OneDraft" "$PLIST"
plutil -replace CFBundleName -string "OneDraft" "$PLIST"
plutil -replace LSApplicationCategoryType -string "public.app-category.productivity" "$PLIST"
plutil -replace NSHumanReadableCopyright -string "Copyright © 2026 Rae Pam（潘多拉）· MIT License · 微信 PandoraReads" "$PLIST"
LIC="$APP/Contents/Resources/licenses"; mkdir -p "$LIC"
cp THIRD_PARTY.md LICENSE "$LIC/"
"$PY" desktop/collect_licenses.py "$VENV" "$LIC"

echo "== 5/6 签名"
codesign --force --deep --sign "${CODESIGN_IDENTITY:--}" "$APP"
codesign --verify --deep --strict "$APP"
if [ -n "${NOTARY_PROFILE:-}" ]; then
  echo "   提交公证（${NOTARY_PROFILE}）…"
  xcrun notarytool submit "$APP" --keychain-profile "$NOTARY_PROFILE" --wait
  xcrun stapler staple "$APP"
fi
echo "   产物：${APP}（$(du -sh "$APP" | cut -f1)）"

echo "== 6/7 自检：在纯净环境里把打好的包跑一遍（没有 Homebrew、没有用户配置）"
rm -rf "$BUILD/selfcheck-home"; mkdir -p "$BUILD/selfcheck-home/drafts"   # 每次都从干净的数据目录开始（上一次打包留下的状态不算数）
# 环境变量清空、HOME 指到临时目录：这台机器上装过的东西一样都用不上，缺什么都会暴露出来。任何一项不过就终止打包。
STD_MODS="$("$PY" desktop/build_tools.py stdlib-imports .)"
THIRD_MODS="$("$PY" desktop/build_tools.py thirdparty-imports .)"
env -i HOME="$BUILD/selfcheck-home" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" OC_DRAFTS="$BUILD/selfcheck-home/drafts" OC_NO_BROWSER=1 \
  "$APP/Contents/MacOS/OneDraft" desktop/selfcheck.py "$STD_MODS" "$THIRD_MODS" || { echo "✗ 应用包自检没过，打包终止（产物不可用）"; exit 1; }
# 用户和 agent 在应用包里跑的命令行入口：体检要能过（服务启动和体检共用的那几步在这里真跑一遍）
DOC="$(env -i HOME="$BUILD/selfcheck-home" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" OC_DRAFTS="$BUILD/selfcheck-home/drafts" \
  "$APP/Contents/MacOS/OneDraft" onedraft.py doctor 2>&1)" || { echo "$DOC" | tail -12; echo "✗ 应用包里的 onedraft.py doctor 没过，打包终止"; exit 1; }
echo "   onedraft.py doctor：$(echo "$DOC" | grep -c '^✓') 项 ✓"
# 示例项目整条跑一遍并推送一份草稿，再验签名：运行中只要有代码往应用包里写过文件（缓存、刷新出来的目录……），签名就会坏
env -i HOME="$BUILD/selfcheck-home" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" OC_DRAFTS="$BUILD/selfcheck-home/drafts" OC_NO_BROWSER=1 \
  "$APP/Contents/MacOS/OneDraft" desktop/smoke.py || { echo "✗ 应用包里跑示例项目没过，打包终止"; exit 1; }
CS_OUT="$( { codesign --verify --deep --strict "$APP" 2>&1 || true; } | head -5 )"   # 完好时 codesign 没有输出（别用管道 grep：空输出会让它在 pipefail 下返回 1）
if ! codesign --verify --deep --strict "$APP" >/dev/null 2>&1; then echo "$CS_OUT"; echo "✗ 跑过示例项目之后签名坏了（有代码往应用包里写文件），打包终止"; exit 1; fi
echo "   示例项目跑通、推送出草稿，跑过之后签名仍然完整"

[ "${SKIP_DMG:-0}" = "1" ] && exit 0
echo "== 7/7 DMG"
STAGE="$BUILD/dmg"; rm -rf "$STAGE"; mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"; ln -s /Applications "$STAGE/Applications"
hdiutil create -quiet -volname "OneDraft" -srcfolder "$STAGE" -ov -format UDZO "$DIST/OneDraft-$VERSION-arm64.dmg"
echo "   产物：$DIST/OneDraft-$VERSION-arm64.dmg（$(du -sh "$DIST/OneDraft-$VERSION-arm64.dmg" | cut -f1)）"
