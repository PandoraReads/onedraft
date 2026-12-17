#!/usr/bin/env bash
# 下载本机离线转写模型（SenseVoice 识别 + Silero VAD 切句 + 标点恢复；压缩包约 230 MB，解压后约 310 MB）。
# 模型来自 sherpa-onnx 的 GitHub Releases，装好后转写全程离线、音频不出本机。
# 用法：bash tools/fetch_models.sh [目录]     默认：${ONEDRAFT_HOME:-$HOME/.onedraft}/models
set -euo pipefail
DEST="${1:-${ONEDRAFT_HOME:-$HOME/.onedraft}/models}/asr"
BASE="https://github.com/k2-fsa/sherpa-onnx/releases/download"
SV="sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09"
PUNCT="sherpa-onnx-punct-ct-transformer-zh-en-vocab272727-2024-04-12-int8"
mkdir -p "$DEST"; cd "$DEST"

fetch() { [ -f "$2" ] || curl -L --fail --progress-bar -o "$2.part" "$1" && mv "$2.part" "$2"; }

if [ ! -f "$SV/model.int8.onnx" ]; then
  echo "→ 下载 SenseVoice 识别模型（约 166 MB）"
  fetch "$BASE/asr-models/$SV.tar.bz2" "$SV.tar.bz2"
  tar xjf "$SV.tar.bz2" && rm -f "$SV.tar.bz2"
  rm -rf "$SV/test_wavs"
fi
[ -f silero_vad.onnx ] || { echo "→ 下载 Silero VAD"; fetch "$BASE/asr-models/silero_vad.onnx" silero_vad.onnx; }
if [ ! -f "$PUNCT/model.int8.onnx" ]; then
  echo "→ 下载标点恢复模型（约 62 MB）"
  fetch "$BASE/punctuation-models/$PUNCT.tar.bz2" "$PUNCT.tar.bz2"
  tar xjf "$PUNCT.tar.bz2" && rm -f "$PUNCT.tar.bz2"
fi
echo "✓ 转写模型在：$DEST"
