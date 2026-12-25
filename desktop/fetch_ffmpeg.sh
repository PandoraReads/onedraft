#!/usr/bin/env bash
# 取一份带 libass / freetype 的 ffmpeg（conda-forge 的构建，GPL），放进指定目录；不动系统里已有的 ffmpeg。
# Homebrew 的 ffmpeg 8 没带字幕滤镜，预览成片里烧不进字幕；conda-forge 的构建有 subtitles / drawtext。
# 用 micromamba（单文件的 conda，不需要装 Anaconda）。micromamba 放在 <目录> 同级的 mm/ 里，包缓存在同级的 mamba/ 里并留下来：
# 打包脚本要从缓存里取 ffmpeg 和它依赖的每个包的许可全文（desktop/collect_conda_licenses.py），所以 <目录> 请放进构建目录。
# 用法：bash desktop/fetch_ffmpeg.sh <目录>      产物：<目录>/bin/ffmpeg、<目录>/bin/ffprobe、<目录>/lib/*.dylib
set -euo pipefail
DEST="${1:?用法：bash desktop/fetch_ffmpeg.sh <目录>}"
has_subtitles() { [ "$("$DEST/bin/ffmpeg" -hide_banner -filters 2>/dev/null | grep -cw subtitles)" -gt 0 ]; }
# ↑ 用 grep -c 读完整个输出：grep -q 一匹配就退出，ffmpeg 会收到 SIGPIPE，在 pipefail 下整条管道被判成失败
# pwd -P 取物理路径：micromamba 写进包记录里的路径是物理路径（/tmp 在 macOS 上是 /private/tmp 的符号链接），下面要比对
HERE="$(cd "$(dirname "$DEST")" && pwd -P)"; MM="$HERE/mm/bin/micromamba"; export MAMBA_ROOT_PREFIX="$HERE/mamba"
# 已经装过、而且它当初用的包缓存就是现在这个（记在 ffmpeg 的包记录里），就不用重装
if [ -x "$DEST/bin/ffmpeg" ] && has_subtitles && [ -x "$MM" ] && grep -q "\"$MAMBA_ROOT_PREFIX/" "$DEST"/conda-meta/ffmpeg-*.json 2>/dev/null; then
  echo "ffmpeg 已经在 $DEST"; exit 0
fi
ARCH="$(uname -m)"; MM_ARCH="osx-arm64"; [ "$ARCH" = "arm64" ] || MM_ARCH="osx-64"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
if [ ! -x "$MM" ]; then
  echo "→ 下载 micromamba"
  curl -L --fail -s -o "$WORK/mm.tar.bz2" "https://micro.mamba.pm/api/micromamba/$MM_ARCH/latest"
  mkdir -p "$(dirname "$MM")"
  tar -xjf "$WORK/mm.tar.bz2" -C "$WORK" bin/micromamba
  mv "$WORK/bin/micromamba" "$MM"
fi
echo "→ 用 conda-forge 装 ffmpeg 到 $DEST"
rm -rf "$DEST"
"$MM" create -y -q -p "$DEST" -c conda-forge ffmpeg
has_subtitles || { echo "✗ 这份 ffmpeg 没有 subtitles 滤镜"; exit 1; }
echo "✓ ffmpeg：$("$DEST/bin/ffmpeg" -version | head -1)"
