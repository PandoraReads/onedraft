"""Check narration time bases without decoding any faces or sending recordings off-device."""
import json
import math
from pathlib import Path
import subprocess


def _probe(path):
    try:
        data = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=start_time:stream=codec_type,start_time,duration",
            "-of", "json", str(path),
        ], timeout=30, stderr=subprocess.PIPE))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise ValueError("音画同步检查失败，无法读取媒体时间戳") from exc
    return data


def _number(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _stream(data, kind):
    stream = next((s for s in data.get("streams", []) if s.get("codec_type") == kind), None)
    if not stream:
        raise ValueError("音画同步检查失败，缺少" + ("声音" if kind == "audio" else "画面"))
    return _number(stream.get("start_time")), _number(stream.get("duration"))


def check_prepared(source, prepared):
    if Path(source) == Path(prepared):
        return
    src = _probe(source)
    start, duration = _stream(src, "audio")
    origin = _number(src.get("format", {}).get("start_time"))
    out, length = _stream(_probe(prepared), "audio")
    if out is not None and abs(out) > .034:
        raise ValueError("口播音画同步异常，处理后的音轨未从零开始")
    if None not in (origin, start, duration, length):
        # A late audio stream must retain its leading silence after extraction.
        delta = length - (start - origin + duration)
        if abs(delta) > .065:
            raise ValueError(f"口播音画同步异常，声音预处理偏差 {delta:+.3f} 秒，请检查原片的音轨起点和时长")


def check_preview(path):
    data = _probe(path)
    a, alen = _stream(data, "audio")
    v, vlen = _stream(data, "video")
    if a is not None and v is not None and abs(a-v) > .034:
        raise ValueError("预览音画起点相差超过一帧，请重新生成预览")
    if alen is not None and vlen is not None and abs(alen-vlen) > .065:
        raise ValueError("预览音画时长不一致，请检查素材或变速剪点")


def check_draft(base, tracks):
    """Verify each linked edit, including splits made solely for pan or zoom keyframes."""
    if (not isinstance(base, dict) or not base.get("roughcut") or base.get("volume") == 0
            or not base.get("audio_prep", True) or base.get("hide_video")):
        return

    def segments(name):
        return [s for track in tracks if track.get("name") == name for s in track["segments"]]

    video = segments(base.get("track", "口播"))
    audio = segments("口播声音")
    if not video or not audio:
        raise ValueError("剪映草稿音画同步检查失败，缺少口播画面或口播声音")
    # The compiler creates at most one audio segment for each cut. The original
    # audio may end slightly before the last frames of the source recording.
    by_start = {s["target_timerange"]["start"]: s for s in video}
    if len(by_start) != len(video) or len(audio) > len(video):
        raise ValueError("剪映草稿口播音画剪点重复")
    for i, (v, a) in enumerate(zip(video, audio), 1):
        vt, at = v["target_timerange"], a["target_timerange"]
        vs, ac = v["source_timerange"], a["source_timerange"]
        if (vt["start"] != at["start"] or vs["start"] != ac["start"]
                or abs(a.get("speed", 1) - v.get("speed", 1)) > .00001
                or at["duration"] > vt["duration"] + 1 or ac["duration"] > vs["duration"] + 1
                or (i < len(audio) and abs(vt["duration"] - at["duration"]) > 33334)):
            raise ValueError(f"剪映草稿第 {i} 段口播音画剪点或速度不一致，请重新生成")
    if len(audio) < len(video) and sum(s["target_timerange"]["duration"] for s in video[len(audio):]) > 65000:
        raise ValueError("剪映草稿口播音画剪点不完整，请检查原片声音是否提前结束")
    if base.get("pip_src"):
        return
    # Same-source PiP must show the same frame as the main track at that instant.
    for pip in segments("口播小窗"):
        at = pip["target_timerange"]["start"]
        owner = next((s for s in video if s["target_timerange"]["start"] <= at <
                      s["target_timerange"]["start"] + s["target_timerange"]["duration"]), None)
        if not owner:
            raise ValueError("剪映草稿小窗音画同步检查失败，找不到主画面")
        offset = (at - owner["target_timerange"]["start"]) * owner.get("speed", 1)
        if (abs(pip["source_timerange"]["start"] - owner["source_timerange"]["start"] - offset) > 2
                or abs(pip.get("speed", 1) - owner.get("speed", 1)) > .00001):
            raise ValueError("剪映草稿小窗音画与主口播不一致")
