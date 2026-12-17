"""音频解析：抽音频 → 调 Whisper 兼容 API → 存 transcript。

配置存在 SQLite 的 settings 表（key 前缀 whisper.），工作台设置页可改：
  whisper.enabled   1/0
  whisper.base_url  OpenAI 兼容端点，如 https://api.openai.com/v1
  whisper.api_key   Bearer key
  whisper.model     whisper-1 / whisper-large-v3 / ...
  whisper.language  zh
未配置时抛清晰错误，由 API 返回给前端提示。
"""
from __future__ import annotations

import json
import shutil
import subprocess
import urllib.error
import urllib.request
import uuid
from pathlib import Path

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "workbench"))
import od_paths as OP
ROOT = OP.DATA_ROOT   # 中间文件写在数据目录下


class AudioError(RuntimeError):
    pass


def load_config(conn) -> dict:
    rows = conn.execute("SELECT key,value FROM settings WHERE key LIKE 'whisper.%'").fetchall()
    cfg = {r["key"][len("whisper."):]: r["value"] for r in rows}
    return {
        "enabled": cfg.get("enabled", "0") == "1",
        "base_url": (cfg.get("base_url") or "").rstrip("/"),
        "api_key": cfg.get("api_key") or "",
        "model": cfg.get("model") or "whisper-1",
        "language": cfg.get("language") or "zh",
    }


def is_ready(cfg: dict) -> tuple[bool, str]:
    if not cfg.get("enabled"):
        return False, "音频解析未启用，请到「设置」填写 Whisper API"
    if not cfg.get("base_url"):
        return False, "缺少 Whisper base_url"
    if not cfg.get("api_key"):
        return False, "缺少 Whisper api_key"
    return True, ""


def extract_audio(video_path: str, out_wav: Path) -> Path:
    if not shutil.which("ffmpeg"):
        raise AudioError("未安装 ffmpeg")
    if not Path(video_path).is_file():
        raise AudioError("视频文件不存在")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", video_path, "-ac", "1", "-ar", "16000",
         "-vn", str(out_wav)],
        capture_output=True, timeout=600,
    )
    if p.returncode != 0 or not out_wav.exists():
        raise AudioError(f"抽音频失败: {p.stderr.decode('utf-8', 'ignore')[:200]}")
    return out_wav


def _multipart(fields: dict, file_field: str, filename: str, data: bytes) -> tuple[bytes, str]:
    boundary = "----wb" + uuid.uuid4().hex
    parts: list[bytes] = []
    for k, v in fields.items():
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    parts.append(
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"{file_field}\"; "
        f"filename=\"{filename}\"\r\nContent-Type: audio/wav\r\n\r\n".encode() + data + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def transcribe(wav: Path, cfg: dict) -> dict:
    ok, why = is_ready(cfg)
    if not ok:
        raise AudioError(why)
    body, ctype = _multipart(
        {"model": cfg["model"], "language": cfg.get("language") or "zh",
         "response_format": "verbose_json"},
        "file", wav.name, wav.read_bytes(),
    )
    req = urllib.request.Request(
        cfg["base_url"] + "/audio/transcriptions", data=body,
        headers={"Content-Type": ctype, "Authorization": f"Bearer {cfg['api_key']}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "ignore")[:300]
        raise AudioError(f"Whisper API {exc.code}: {detail}") from exc
    except Exception as exc:
        raise AudioError(f"Whisper 调用失败: {exc}") from exc


def to_srt(segments: list[dict]) -> str:
    def ts(sec: float) -> str:
        h, rem = divmod(float(sec), 3600)
        m, s = divmod(rem, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s - int(s)) * 1000):03d}"

    lines = []
    for i, seg in enumerate(segments, 1):
        lines.append(f"{i}\n{ts(seg.get('start', 0))} --> {ts(seg.get('end', 0))}\n"
                     f"{str(seg.get('text', '')).strip()}\n")
    return "\n".join(lines)


def run_transcribe(conn, video: dict) -> dict:
    """完整流程：读配置 → 抽音频 → 转写 → 落盘 → 更新 DB。"""
    cfg = load_config(conn)
    ok, why = is_ready(cfg)
    if not ok:
        raise AudioError(why)
    vid, note_id = video["id"], str(video["note_id"])
    work = ROOT / "data" / "audio" / note_id
    wav = work / "audio-16k.wav"
    extract_audio(video.get("video_path", ""), wav)
    result = transcribe(wav, cfg)
    text = result.get("text") or ""
    segments = result.get("segments") or []
    if not text and segments:
        text = "".join(s.get("text", "") for s in segments)
    (work / "transcript.txt").write_text(text, encoding="utf-8")
    if segments:
        (work / "transcript.srt").write_text(to_srt(segments), encoding="utf-8")
    rel_txt = str((work / "transcript.txt").relative_to(ROOT))
    rel_srt = str((work / "transcript.srt").relative_to(ROOT)) if segments else ""
    conn.execute(
        "UPDATE videos SET transcript_path=?, subtitle_path=CASE WHEN ?!='' THEN ? ELSE subtitle_path END, "
        "error='' WHERE id=?",
        (rel_srt or rel_txt, rel_srt, rel_srt, vid),
    )
    conn.commit()
    wav.unlink(missing_ok=True)
    return {"chars": len(text), "segments": len(segments),
            "transcript_path": rel_txt, "subtitle_path": rel_srt,
            "model": cfg["model"]}
