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
#   ONEDRAFT_VERSION   版本号（如 0.2.0 或 v0.2.0，开头的 v 会自动去掉；默认按日期，如 2026.12.17）
#   BUILD_DIR          中间产物目录（默认 desktop/.build，已在 .gitignore 里）
#   MODELS_DIR         转写模型目录（默认 desktop/.build/models，没有就自动下载）
#   CODESIGN_IDENTITY  签名证书；默认 - （ad-hoc：没公证，第一次打开要右键 → 打开）
#   NOTARY_PROFILE     notarytool 的钥匙串凭证名；设了就提交公证并 staple
#   SKIP_DMG=1         只出 .app
set -euo pipefail

# 连续给几百个二进制签名时，codesign 偶发报 "Input/output error"：重试几次再判失败
cs() {
  local n=0
  until codesign "$@"; do
    n=$((n + 1))
    if [ "$n" -ge 4 ]; then echo "✗ codesign 连续失败：$*" >&2; return 1; fi
    sleep 1
  done
}

# 大文件传苹果公证 S3 偶发 abortedUpload（分片上传中断、还没进入扫描）：重试最多 3 次
notarize() {
  local n=0
  until xcrun notarytool submit "$1" --keychain-profile "$NOTARY_PROFILE" --wait; do
    n=$((n + 1))
    if [ "$n" -ge 3 ]; then echo "✗ 公证提交连续失败：$1" >&2; return 1; fi
    echo "   公证上传中断，10 秒后重试（第 $n 次）…"
    sleep 10
  done
}

ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
BUILD="${BUILD_DIR:-$ROOT/desktop/.build}"; mkdir -p "$BUILD"
DIST="$ROOT/dist"; APP="$DIST/OneDraft.app"
VERSION="${ONEDRAFT_VERSION:-$(date +%Y.%m.%d)}"; VERSION="${VERSION#v}"   # git 标签用 v0.2.0，包内版本号和 DMG 文件名用 0.2.0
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
# ffmpeg 和它依赖的每个库自带的许可全文（ffmpeg 是 GPL 许可的构建，发布时必须随包带上）。MAMBA_ROOT_PREFIX 告诉它包缓存在哪
# （fetch_ffmpeg.sh 里 export 的那个出不了它自己的进程；包目录被清掉时它要靠这个去缓存里找包档案）
mkdir -p "$RS/licenses"
MAMBA_ROOT_PREFIX="$BUILD/mamba" "$PY" desktop/collect_conda_licenses.py "$BUILD/conda-ffmpeg" "$RS/licenses/conda-ffmpeg" --micromamba "$BUILD/mm/bin/micromamba"
# Chromium
CHROME_DIR="$PLAYWRIGHT_BROWSERS_PATH/chromium-$CHROME_REV"
[ -d "$CHROME_DIR" ] || { echo "✗ 没找到下载好的 Chromium：$CHROME_DIR"; exit 1; }
mkdir -p "$RS/chromium"; cp -R "$CHROME_DIR" "$RS/chromium/"
"$PY" desktop/make_icon.py "$BUILD/icon"
echo "   资源体积：$(du -sh "$RS" | cut -f1)"

echo "→ 下载 yt-dlp（B 站等视频站下载用，约 3 MB 的 zipapp）"
mkdir -p "$RS/bin"
curl -L --fail -s -o "$RS/bin/yt-dlp.py" "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp" || { echo "✗ yt-dlp 下载失败"; exit 1; }
"$BUILD/venv/bin/python" -c "import zipfile,sys; zipfile.ZipFile('$RS/bin/yt-dlp.py').testzip() is None or sys.exit(1)" && echo "   yt-dlp 就绪"

echo "== 3/6 冻结脚本（PyInstaller）"
# ffmpeg、Chromium、模型不交给 PyInstaller：它会去分析数据目录里每个二进制的依赖并改写它们，Chromium 这种自带整套框架的会被弄坏。
# 这三样（连同根证书）在 PyInstaller 跑完后原样拷进 Contents/Resources。
RS_APP="$BUILD/resources-app"; rm -rf "$RS_APP"; mkdir -p "$RS_APP"
(cd "$RS" && for f in *; do case "$f" in bin|chromium|models|ssl) ;; *) cp -R "$f" "$RS_APP/";; esac; done)
# 根证书：应用里的 OpenSSL 用它校验 HTTPS（见 desktop/launcher.py 的 prepare）
mkdir -p "$RS/ssl"; cp "$("$PY" -c 'import certifi; print(certifi.where())')" "$RS/ssl/cert.pem"
# OneDraft 自己的模块不打进包（运行时从 Resources 里的源码加载），所以要把它们用到的标准库模块显式带上
HID=""; for m in $("$PY" desktop/build_tools.py stdlib-imports .); do HID="$HID --hidden-import $m"; done
# codesign-identity 传空串：关掉 PyInstaller 自己的 ad-hoc 深度签名——它会在随机文件上报 Input/output error，
# 而且是重复劳动：我们后面用自己的证书把每个二进制逐个重签（公证要求 hardened runtime + 时间戳）
"$VENV/bin/pyinstaller" --noconfirm --clean --windowed --onedir --name OneDraft --codesign-identity "" \
  --icon "$BUILD/icon/OneDraft.icns" --osx-bundle-identifier dev.onedraft.app \
  --add-data "$RS_APP:." \
  --collect-all numpy --collect-all sherpa_onnx --collect-all onnxruntime --collect-all pyJianYingDraft --collect-all playwright \
  --collect-all jieba --collect-all pymediainfo --collect-all webview --collect-all PIL \
  --hidden-import PIL.Image --hidden-import PIL.ImageDraw --hidden-import PIL.ImageFont --hidden-import PIL.ImageFilter --hidden-import PIL.features \
  --collect-submodules html --collect-submodules xml --hidden-import netrc --hidden-import mimetypes \
  --hidden-import http.cookies --hidden-import http.client --hidden-import email.utils \
  $HID \
  --exclude-module tkinter --exclude-module matplotlib --exclude-module pytest --exclude-module IPython \
  --distpath "$DIST" --workpath "$BUILD/pyinstaller" --specpath "$BUILD" \
  desktop/launcher.py 2>&1 | tail -4

for d in bin chromium models ssl; do rm -rf "$APP/Contents/Resources/$d"; cp -R "$RS/$d" "$APP/Contents/Resources/"; done
# 整份标准库的源码兜底（去掉测试、IDLE、tk、pip 这些用不到的）。OneDraft 自己的代码不打进可执行文件，
# PyInstaller 不知道它 import 了什么；上面按 ast 扫出来的 hidden-import 难免有漏，漏掉的从这里加载。
STDLIB_SRC="$("$PY" -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')"
mkdir -p "$APP/Contents/Resources/stdlib"
# 注意 --prune-empty-dirs 不能少 -m/--files-from 之外的递归依赖：这里靠 -a 自带 -r 递归整棵树，
# 再用 --include/--exclude 过滤内容（之前少了递归，包目录 html/ xml/ email/ 整个没进来，yt-dlp 这类
# 依赖大量标准库的脚本在包内 Python 上跑不起来）
rsync -a --prune-empty-dirs --exclude '__pycache__/' --exclude '*.pyc' --exclude 'site-packages/' --exclude 'test/' --exclude 'idlelib/' \
  --exclude 'tkinter/' --exclude 'turtledemo/' --exclude 'ensurepip/' --exclude 'lib2to3/' --exclude 'lib-dynload/' --exclude 'config-*/' \
  --include '*/' --include '*.py' --exclude '*' "$STDLIB_SRC/" "$APP/Contents/Resources/stdlib/"
echo "== 4/6 收尾：Info.plist、图标、许可"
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
# 应用图标：macOS 26 起，旧格式的 .icns 如果图案里有半透明的地方（以前两根白柱就是半透明的），系统会把它缩小后
# 垫在一块银灰色玻璃底板上（这圈边是系统加的）。新格式的 OneDraft.icon 系统按原样渲染，圆角也是新系统的形状：
# 用 Xcode 的 actool 编译成 Assets.car 放进应用，Info.plist 里用 CFBundleIconName 指向它。
# PyInstaller 放进去的 OneDraft.icns 原样留着，给 macOS 15 及更早的系统用（图案已是不透明的，新系统读它也不垫底板）。
# 没有能编译新格式的 Xcode（比如 CI 的 runner）就只有 .icns，打包照常进行。
ICON="$BUILD/icon"; rm -rf "$ICON/car" "$ICON/actool.log"; mkdir -p "$ICON/car"   # 上一次打包留下的日志别混进这次的提示里
if xcode-select -p >/dev/null 2>&1 && xcrun --find actool >/dev/null 2>&1 && xcrun actool "$ICON/OneDraft.icon" --compile "$ICON/car" \
     --platform macosx --minimum-deployment-target "$MIN_MACOS" --app-icon OneDraft \
     --output-partial-info-plist "$ICON/car/partial.plist" --output-format human-readable-text >"$ICON/actool.log" 2>&1 \
     && [ -f "$ICON/car/Assets.car" ]; then   # actool 在部分 Xcode（如 CI runner）上返回 0 却不产出 Assets.car：只有真编出来了才用
  cp "$ICON/car/Assets.car" "$APP/Contents/Resources/Assets.car"
  plutil -replace CFBundleIconName -string OneDraft "$PLIST"
  echo "   图标：新格式（新系统按原样渲染）+ .icns（旧系统用）"
else
  echo "   ⚠ 没编成新格式图标，只用 .icns：新系统上按旧图标的圆角显示"
  grep -m 3 -i "error" "$ICON/actool.log" 2>/dev/null || echo "     （这台机器上没有带 actool 的 Xcode）"
fi
LIC="$APP/Contents/Resources/licenses"; mkdir -p "$LIC"
cp THIRD_PARTY.md LICENSE "$LIC/"
"$PY" desktop/collect_licenses.py "$VENV" "$LIC"

echo "== 5/6 签名"
# ad-hoc（默认）：没公证，用户第一次打开要右键 → 打开（macOS 15 起还要去「系统设置 → 隐私与安全性」点「仍要打开」）。
# 公证：设 CODESIGN_IDENTITY（Developer ID Application 证书）+ NOTARY_PROFILE（xcrun notarytool store-credentials 存的凭证名），
#   所有我们带的二进制逐个用证书签（--options runtime，公证强制要求）；chromium/ 除外——里面是 Google 签好名的 Chrome for Testing，别动它。
#   自检和示例冒烟跑完、确认包没被写坏之后，先把公证票据 staple 到 .app，再打 DMG，最后把 DMG 也提交公证并 staple。
SIGN_OPTS=(--force --sign "${CODESIGN_IDENTITY:--}")
if [ -n "${CODESIGN_IDENTITY:-}" ]; then
  SIGN_OPTS+=(--options runtime --timestamp)   # 公证要求安全时间戳
  [ -n "${ENTITLEMENTS:-}" ] && SIGN_OPTS+=(--entitlements "$ENTITLEMENTS")
fi
if [ -n "${CODESIGN_IDENTITY:-}" ]; then
  # 包里的 Chromium（Playwright 构建）是 ad-hoc 签名，公证要求每个可执行文件都是 Developer ID + hardened runtime：
  # 用同一张证书 deep-sign 整个浏览器 .app（helper 一起），浏览器要 JIT，授权文件单独给
  while IFS= read -r -d '' capp; do
    echo "   重签 ${capp#$APP/}（chromium，deep）"
    codesign --force --deep --sign "$CODESIGN_IDENTITY" --options runtime --timestamp \
      --entitlements "$ROOT/desktop/entitlements-chrome.plist" "$capp" || exit 1
  done < <(find "$APP/Contents/Resources/chromium" -name "*.app" -type d -print0 2>/dev/null | sort -r)
  echo "   用「${CODESIGN_IDENTITY}」逐个签名（hardened runtime；chromium 已整体重签）"
  N=0
  TEAM="${CODESIGN_IDENTITY##*(}"
  TEAM="${TEAM%%)*}"   # 从证书名里取 Team ID（括号里那段）
  while IFS= read -r -d '' f; do
    case "$f" in
      *"/chromium/"*)   # deep-sign 已覆盖大部分；漏网的裸 dylib（如 Framework Libraries/ 下）在这里补签
        if codesign -dv "$f" 2>&1 | grep -q "TeamIdentifier=${TEAM}"; then continue; fi
        codesign "${SIGN_OPTS[@]}" --entitlements "$ROOT/desktop/entitlements-chrome.plist" "$f" || exit 1 ;;
      *"/playwright/driver/node")   # V8 要 JIT：hardened runtime 下必须给这个二进制开 allow-jit，否则启动即崩
        codesign "${SIGN_OPTS[@]}" --entitlements "$ROOT/desktop/entitlements-node.plist" "$f" || exit 1 ;;
      *) codesign "${SIGN_OPTS[@]}" "$f" || exit 1 ;;
    esac
    N=$((N + 1))
  done < <(find "$APP" -type f -print0 | while IFS= read -r -d '' f; do
    file -b "$f" | grep -q "^Mach-O" || continue
    printf '%s\0' "$f"
  done)
  echo "   已签 $N 个二进制"
  codesign "${SIGN_OPTS[@]}" "$APP" || exit 1
else
  codesign --force --deep --sign - "$APP"
fi
codesign --verify --deep --strict "$APP"
echo "   产物：${APP}（$(du -sh "$APP" | cut -f1)）"

echo "== 6/7 自检：在纯净环境里把打好的包跑一遍（没有 Homebrew、没有用户配置）"
rm -rf "$BUILD/selfcheck-home"; mkdir -p "$BUILD/selfcheck-home/drafts"   # 每次都从干净的数据目录开始（上一次打包留下的状态不算数）
# 环境变量清空、HOME 指到临时目录：这台机器上装过的东西一样都用不上，缺什么都会暴露出来。任何一项不过就终止打包。
STD_MODS="$("$PY" desktop/build_tools.py stdlib-imports .)"
THIRD_MODS="$("$PY" desktop/build_tools.py thirdparty-imports .)"
# yt_dlp 不作为模块打进包里（应用版带 bin/yt-dlp.py，zipapp 跑在包内 Python 上），自检清单里排除，改由 selfcheck 真跑一次验证
THIRD_MODS="$(printf '%s\n' $THIRD_MODS | grep -vx "yt_dlp" | paste -sd " " -)"
env -i HOME="$BUILD/selfcheck-home" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" OC_DRAFTS="$BUILD/selfcheck-home/drafts" OC_NO_BROWSER=1 \
  "$APP/Contents/MacOS/OneDraft" desktop/selfcheck.py "$STD_MODS" "$THIRD_MODS" || { echo "✗ 应用包自检没过，打包终止（产物不可用）"; exit 1; }
# 用户和 agent 在应用包里跑的命令行入口：体检要能过（服务启动和体检共用的那几步在这里真跑一遍）
DOC="$(env -i HOME="$BUILD/selfcheck-home" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" OC_DRAFTS="$BUILD/selfcheck-home/drafts" \
  "$APP/Contents/MacOS/OneDraft" "$ROOT/dist/OneDraft.app/Contents/Resources/onedraft.py" doctor 2>&1)" || { echo "$DOC" | tail -12; echo "✗ 应用包里的 onedraft.py doctor 没过，打包终止"; exit 1; }
echo "   onedraft.py doctor：$(echo "$DOC" | grep -c '^✓') 项 ✓"
# 示例项目整条跑一遍并推送一份草稿，再验签名：运行中只要有代码往应用包里写过文件（缓存、刷新出来的目录……），签名就会坏
env -i HOME="$BUILD/selfcheck-home" PATH=/usr/bin:/bin TMPDIR="${TMPDIR:-/tmp}" OC_DRAFTS="$BUILD/selfcheck-home/drafts" OC_NO_BROWSER=1 \
  "$APP/Contents/MacOS/OneDraft" "$ROOT/desktop/smoke.py" || { echo "✗ 应用包里跑示例项目没过，打包终止"; exit 1; }
CS_OUT="$( { codesign --verify --deep --strict "$APP" 2>&1 || true; } | head -5 )"   # 完好时 codesign 没有输出（别用管道 grep：空输出会让它在 pipefail 下返回 1）
if ! codesign --verify --deep --strict "$APP" >/dev/null 2>&1; then echo "$CS_OUT"; echo "✗ 跑过示例项目之后签名坏了（有代码往应用包里写文件），打包终止"; exit 1; fi
echo "   示例项目跑通、推送出草稿，跑过之后签名仍然完整"

# 冒烟跑过 Chromium（首跑会往 .app 里写 INSTALLATION_COMPLETE / 动 Info.plist 等）：把这些写动全部还原成「刚签完」的状态，
# 否则公证必挂（签名之后又被改动的二进制会被判 invalid）。-deep 会重签 chromium 里每个嵌套件，整包再封一次口。
find "$APP/Contents/Resources/chromium" -name "INSTALLATION_COMPLETE" -delete 2>/dev/null || true
# 实测有效的补签顺序：主二进制和 Framework 主二进制先单独签（--deep 对 Chrome 的嵌套结构签出来的
# 会被苹果判 invalid），再重封 Framework 和 .app，最后整包重封
CHROME_APP="$(find "$APP/Contents/Resources/chromium" -maxdepth 4 -name "*.app" -type d | head -1)"
[ -d "$CHROME_APP" ] || { echo "✗ 包内没找到 Chromium .app"; exit 1; }
CHROME_BIN="$CHROME_APP/Contents/MacOS/$(basename "$CHROME_APP" .app)"
CHROME_FW="$(find "$CHROME_APP/Contents/Frameworks" -name "* Framework" -type f | head -1)"
CHROME_FWB="$(find "$CHROME_APP/Contents/Frameworks" -maxdepth 1 -name "*.framework" -type d | head -1)"
for f in "$CHROME_BIN" "$CHROME_FW"; do
  [ -f "$f" ] || { echo "✗ 没找到 Chromium 二进制：$f"; exit 1; }
  cs "$f" --force --sign "${CODESIGN_IDENTITY:--}" --options runtime --timestamp \
    --entitlements "$ROOT/desktop/entitlements-chrome.plist"
done
[ -d "$CHROME_FWB" ] || { echo "✗ 没找到 Chromium Framework"; exit 1; }
cs "$CHROME_FWB" \
  --force --sign "${CODESIGN_IDENTITY:--}" --options runtime --timestamp
cs "$CHROME_APP" --force --sign "${CODESIGN_IDENTITY:--}" --options runtime --timestamp
cs "$APP" "${SIGN_OPTS[@]}"
codesign --verify --deep --strict "$APP" >/dev/null 2>&1 || { echo "✗ 冒烟后补签没通过校验"; exit 1; }
echo "   冒烟后的 Chromium 改动已还原并补签"

if [ -n "${NOTARY_PROFILE:-}" ]; then
  # .app 本身也要有公证票据（DMG 的票据不会传递给里面的 App）：zip 提交 → staple 进 App
  ZIP="$BUILD/OneDraft-app-notarize.zip"
  echo "   公证 .app（${NOTARY_PROFILE}）：压缩提交苹果，几分钟到一小时不等…"
  ditto -c -k --keepParent "$APP" "$ZIP"
  notarize "$ZIP" || { echo "✗ .app 公证没过：xcrun notarytool log <提交ID> --keychain-profile $NOTARY_PROFILE 看原因"; exit 1; }
  xcrun stapler staple "$APP" || { echo "✗ staple .app 失败"; exit 1; }
  xcrun stapler validate "$APP"
  rm -f "$ZIP"
fi

[ "${SKIP_DMG:-0}" = "1" ] && exit 0
echo "== 7/7 DMG"
STAGE="$BUILD/dmg"; rm -rf "$STAGE"; mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"; ln -s /Applications "$STAGE/Applications"
hdiutil create -quiet -volname "OneDraft" -srcfolder "$STAGE" -ov -format UDZO "$DIST/OneDraft-$VERSION-arm64.dmg"
DMG="$DIST/OneDraft-$VERSION-arm64.dmg"
if [ -n "${NOTARY_PROFILE:-}" ]; then
  echo "   公证 DMG（${NOTARY_PROFILE}）：提交苹果，几分钟到一小时不等…"
  notarize "$DMG" || { echo "✗ 公证没过：xcrun notarytool log <提交ID> 看原因"; exit 1; }
  xcrun stapler staple "$DMG" || { echo "✗ staple DMG 失败"; exit 1; }
  xcrun stapler validate "$DMG"
  echo "   ✅ 公证完成：这个 DMG 用户下载后直接打开，没有任何「右键 / xattr」步骤"
fi
echo "   产物：${DMG}（$(du -sh "$DMG" | cut -f1)）"
