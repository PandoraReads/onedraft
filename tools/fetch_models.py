#!/usr/bin/env python3
"""下载本机离线转写模型（SenseVoice 识别 + Silero VAD 切句 + 标点恢复；压缩包约 230 MB，解压后约 310 MB）。
模型来自 sherpa-onnx 的 GitHub Releases，装好后转写全程离线、音频不出本机。
跨平台（macOS / Windows / Linux 都能用）；bash 版 tools/fetch_models.sh 的 Python 等价实现。
用法：python tools/fetch_models.py [模型目录]   默认：${ONEDRAFT_HOME:-~/.onedraft}/models（和 bash 版一样，模型下到这个目录下的 asr/）
"""
import os
import sys
import tarfile
import urllib.request
from pathlib import Path

BASE = "https://github.com/k2-fsa/sherpa-onnx/releases/download"
SV = "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09"
PUNCT = "sherpa-onnx-punct-ct-transformer-zh-en-vocab272727-2024-04-12-int8"


def fetch(url, dst: Path):
    if dst.exists(): return
    part = dst.with_name(dst.name + ".part")
    print(f"→ 下载 {dst.name}")
    last = [""]

    def hook(blocks, bs, total):
        if total <= 0: return
        done = min(blocks * bs, total)
        msg = f"   {done / 1048576:6.1f} / {total / 1048576:.1f} MB"
        if msg != last[0]: print(msg, end="\r", flush=True); last[0] = msg

    try:
        urllib.request.urlretrieve(url, part, hook)
    except Exception:
        part.unlink(missing_ok=True)
        raise
    print()
    part.rename(dst)


def main():
    home = os.environ.get("ONEDRAFT_HOME") or str(Path.home() / ".onedraft")
    # 参数和 bash 版一致：是「模型目录」（下面建 asr/），不是它的上一级。workbench/setup.ps1 传的就是 …\.onedraft\models，
    # 以前这里会在参数后面再接一层 models，下到 …\.onedraft\models\models\asr，体检（看的是 …\models\asr）就一直说没下全
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else os.path.join(home, "models")) / "asr"
    dest.mkdir(parents=True, exist_ok=True)
    os.chdir(dest)

    if not (Path(SV) / "model.int8.onnx").exists():
        fetch(f"{BASE}/asr-models/{SV}.tar.bz2", Path(f"{SV}.tar.bz2"))
        print("   解压…")
        with tarfile.open(f"{SV}.tar.bz2") as t: t.extractall()
        Path(f"{SV}.tar.bz2").unlink()
        tw = Path(SV) / "test_wavs"
        if tw.exists():
            import shutil; shutil.rmtree(tw)
    if not Path("silero_vad.onnx").exists():
        fetch(f"{BASE}/asr-models/silero_vad.onnx", Path("silero_vad.onnx"))
    if not (Path(PUNCT) / "model.int8.onnx").exists():
        fetch(f"{BASE}/punctuation-models/{PUNCT}.tar.bz2", Path(f"{PUNCT}.tar.bz2"))
        print("   解压…")
        with tarfile.open(f"{PUNCT}.tar.bz2") as t: t.extractall()
        Path(f"{PUNCT}.tar.bz2").unlink()
    print(f"OK 转写模型在：{dest}")


if __name__ == "__main__":
    main()
