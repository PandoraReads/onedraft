#!/usr/bin/env python3
"""本地语音转写：Silero VAD 切句 + SenseVoice（sherpa-onnx）识别，输出带逐字时间戳的 JSON。
用法: transcribe.py <16k 单声道 wav> <输出.json> [--model-dir DIR]
每句第一个字的 start 按分句的起点算（实际出声）：识别给的字时间比真开口晚的时候，原来的时间留在 asr_start（12-17）。
模型来源：github.com/k2-fsa/sherpa-onnx releases（asr-models），离线运行，音频不上传。
"""
import argparse, json, os, sys, wave
import numpy as np
import sherpa_onnx

ap = argparse.ArgumentParser()
ap.add_argument("wav"); ap.add_argument("out")
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# 模型目录：环境变量 OC_ASR / OC_MODELS → 打包内置的 models/ → 配置目录的 models/（setup.sh 装在这），统一在 workbench/od_paths.py 里解析
sys.path.insert(0, os.path.join(_ROOT, "workbench"))
import od_paths as _OP
ASR = os.environ.get("OC_ASR") or os.path.join(str(_OP.MODELS_DIR), "asr")
ap.add_argument("--model-dir", default=f"{ASR}/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09")
ap.add_argument("--vad", default=f"{ASR}/silero_vad.onnx")
ap.add_argument("--punct", default=f"{ASR}/sherpa-onnx-punct-ct-transformer-zh-en-vocab272727-2024-04-12-int8/model.int8.onnx",
                help="标点恢复模型（CT-Transformer）；传空字符串跳过")
a = ap.parse_args()

with wave.open(a.wav) as w:
    assert w.getframerate() == 16000 and w.getnchannels() == 1, "需要 16kHz 单声道 wav"
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
    model=f"{a.model_dir}/model.int8.onnx", tokens=f"{a.model_dir}/tokens.txt",
    language="zh", use_itn=True, num_threads=2)

cfg = sherpa_onnx.VadModelConfig()
cfg.silero_vad.model = a.vad
cfg.silero_vad.min_silence_duration = 0.35
cfg.silero_vad.min_speech_duration = 0.2
cfg.silero_vad.max_speech_duration = 12
cfg.sample_rate = 16000
vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=60)

segs = []
win = cfg.silero_vad.window_size
for i in range(0, len(audio), win):
    vad.accept_waveform(audio[i:i + win])
    while not vad.empty():
        segs.append((vad.front.start, np.array(vad.front.samples))); vad.pop()
vad.flush()
while not vad.empty():
    segs.append((vad.front.start, np.array(vad.front.samples))); vad.pop()

out = []
for start, samples in segs:
    s = rec.create_stream(); s.accept_waveform(16000, samples); rec.decode_stream(s)
    r = s.result; t0 = start / 16000
    toks = [{"t": tok, "start": round(t0 + ts, 2)} for tok, ts in zip(r.tokens, r.timestamps)] if r.timestamps else []
    # 每句第一个字按实际出声算（12-17）：字时间戳 60 毫秒一格，句子开头常比真开口晚零点几秒（实测有晚 0.36 秒的）；
    # 分句的起点就是分句器认定的出声点，和实际只差二三十毫秒，所以第一个字挪到分句的起点，原来的时间留在 asr_start。
    # 晚得更多（超过 0.5 秒）的多半是句首有没识别出来的语气词（嗯、那个），不挪。
    if toks and 0 < toks[0]["start"] - t0 <= 0.5 and toks[0]["start"] > round(t0, 2):
        toks[0] = dict(toks[0], asr_start=toks[0]["start"], start=round(t0, 2))
    out.append({"start": round(t0, 2), "end": round(t0 + len(samples) / 16000, 2), "text": r.text.strip(), "tokens": toks})

if a.punct:
    pm = sherpa_onnx.OfflinePunctuation(sherpa_onnx.OfflinePunctuationConfig(
        model=sherpa_onnx.OfflinePunctuationModelConfig(ct_transformer=a.punct)))
    for x in out:
        x["text_punct"] = pm.add_punctuation(x["text"]) if x["text"] else ""
json.dump({"segments": out}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in out:
    print(f'{x["start"]:6.2f}–{x["end"]:6.2f}  {x.get("text_punct") or x["text"]}')
