#!/usr/bin/env bash
# 源码运行的一键安装（macOS；Linux 大体相同）：建 .venv → 装依赖 → 下载转写模型 → 检查 ffmpeg 和浏览器。
# 用法：bash workbench/setup.sh          装好后启动：.venv/bin/python onedraft.py serve
# 可选环境变量：PYTHON（用哪个 python 建 venv，默认 python3）、ONEDRAFT_HOME（配置目录，默认 ~/.onedraft）
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
command -v "$PY" >/dev/null 2>&1 || { echo "没找到 ${PY}：先装 Python 3.10+（https://www.python.org/downloads/）"; exit 1; }
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || { echo "需要 Python 3.10 或更新，现在是：$("$PY" -V)"; exit 1; }

if [ ! -x .venv/bin/python ]; then echo "→ 新建虚拟环境 .venv"; "$PY" -m venv .venv; fi
# python.org 的 Python 默认没有根证书（pip 会报 CERTIFICATE_VERIFY_FAILED）：用系统自带的那份
[ -f /etc/ssl/cert.pem ] && export SSL_CERT_FILE="${SSL_CERT_FILE:-/etc/ssl/cert.pem}"
echo "→ 安装依赖"
.venv/bin/python -m pip install -q -U pip wheel
.venv/bin/python -m pip install -q -r requirements.txt
echo "→ 转写模型（只在第一次下载）"
bash tools/fetch_models.sh "${ONEDRAFT_HOME:-$HOME/.onedraft}/models"
# ffmpeg 要带字幕滤镜（subtitles / drawtext）：Homebrew 现在的 ffmpeg 没带，预览成片里烧不进字幕。
# 系统里的没有的话，装一份 conda-forge 的到仓库的 .tools/ffmpeg（不碰系统的；onedraft.py 启动时会自动先用它）。不想装：SKIP_FFMPEG_FETCH=1
if [ -x .tools/ffmpeg/bin/ffmpeg ]; then
  echo "✓ ffmpeg：用 .tools/ffmpeg 里带字幕滤镜的那份（启动时自动先用它）"
else
  SYSFF="$(command -v ffmpeg || true)"; NSUB=0
  [ -n "$SYSFF" ] && NSUB="$("$SYSFF" -hide_banner -filters 2>/dev/null | grep -cw subtitles || true)"
  if [ "${NSUB:-0}" -gt 0 ]; then
    echo "✓ ffmpeg：$SYSFF"
  elif [ "${SKIP_FFMPEG_FETCH:-}" = "1" ]; then
    echo "⚠ ${SYSFF:-还没装 ffmpeg}：没带字幕滤镜，预览成片里不会有字幕（去掉 SKIP_FFMPEG_FETCH 重跑可以补装）"
  else
    if [ -z "$SYSFF" ]; then echo "→ 没找到 ffmpeg：装一份 conda-forge 的到 .tools/ffmpeg（粗剪 / 合成要用）"
    else echo "→ 系统里的 ffmpeg（${SYSFF}）没带字幕滤镜：装一份 conda-forge 的到 .tools/ffmpeg，不动系统的"; fi
    bash desktop/fetch_ffmpeg.sh .tools/ffmpeg || echo "⚠ ffmpeg 没装成：预览成片里不会有字幕。之后可以手动跑 bash desktop/fetch_ffmpeg.sh .tools/ffmpeg"
  fi
fi
if [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ]; then
  echo "✓ 版式渲染用系统里的 Google Chrome"
else
  echo "→ 下载渲染用的 Chromium（约 150 MB）"
  .venv/bin/python -m playwright install chromium
fi
echo
.venv/bin/python onedraft.py doctor && echo "
装好了。启动：.venv/bin/python onedraft.py serve"
