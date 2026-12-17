#!/usr/bin/env bash
# 取一份带 libass / freetype 的 ffmpeg（conda-forge 的构建，GPL），放进指定目录；不动系统里已有的 ffmpeg。
# Homebrew 的 ffmpeg 8 没带字幕滤镜，预览成片里烧不进字幕；conda-forge 的构建有 subtitles / drawtext。
# 用 micromamba（单文件的 conda，不需要装 Anaconda）。
# 用法：bash desktop/fetch_ffmpeg.sh <目录>      产物：<目录>/bin/ffmpeg、<目录>/bin/ffprobe、<目录>/lib/*.dylib
set -euo pipefail
DEST="${1:?用法：bash desktop/fetch_ffmpeg.sh <目录>}"
has_subtitles() { [ "$("$DEST/bin/ffmpeg" -hide_banner -filters 2>/dev/null | grep -cw subtitles)" -gt 0 ]; }
# ↑ 用 grep -c 读完整个输出：grep -q 一匹配就退出，ffmpeg 会收到 SIGPIPE，在 pipefail 下整条管道被判成失败
if [ -x "$DEST/bin/ffmpeg" ] && has_subtitles; then
  echo "ffmpeg 已经在 $DEST"; exit 0
fi
ARCH="$(uname -m)"; MM_ARCH="osx-arm64"; [ "$ARCH" = "arm64" ] || MM_ARCH="osx-64"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
echo "→ 下载 micromamba"
curl -L --fail -s -o "$WORK/mm.tar.bz2" "https://micro.mamba.pm/api/micromamba/$MM_ARCH/latest"
tar -xjf "$WORK/mm.tar.bz2" -C "$WORK" bin/micromamba
echo "→ 用 conda-forge 装 ffmpeg 到 $DEST"
rm -rf "$DEST"
MAMBA_ROOT_PREFIX="$WORK/root" "$WORK/bin/micromamba" create -y -q -p "$DEST" -c conda-forge ffmpeg
has_subtitles || { echo "✗ 这份 ffmpeg 没有 subtitles 滤镜"; exit 1; }
echo "✓ ffmpeg：$("$DEST/bin/ffmpeg" -version | head -1)"
