"""Resolve narration separately from the choice of writing model."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import delivery_guard as guard
import track_engine as tracks
import tts


def automatic_file(project):
    name = project.get("voice_audio") or ""
    if project.get("voice_origin"):
        return project["voice_origin"] == "agent" and bool(name)
    return str(project.get("from_flow", "")).startswith("studio-") and bool(
        re.fullmatch(r"本机配音-[a-f0-9]{12}\.wav", name))


def offer(plan):
    import pipeline as P
    project = P.load(plan["pid"]) if plan["current"] and plan["mode"] == "tts" else {}
    provider = tts.active_provider()
    local = {"tts": provider, "voice_default": "local", "voice_stamp": "", "voice_label": "本机朗读"}
    if plan["mode"] != "tts":
        return local
    if project.get("voice_audio") and not automatic_file(project):
        return {**local, "voice_label": "沿用指定音频", "voice_file": True}
    if plan["policy"] == "local" or re.search("仅用本机配音|本地配音|本机朗读|零成本|不付费|免费配音", plan["text"]):
        return {**local, "voice_reason": "按要求使用本机配音"}
    config = tts.cfg(provider)
    voice = project.get("voice") or config.get("default_voice")
    meta = tts.DEFAULTS[provider]
    if ((meta.get("needs_key", True) and not str(config.get("key") or "").strip())
            or (provider == "volc" and not config.get("app_id"))
            or (provider == "minimax" and not voice)):
        return {**local, "voice_reason": "常用设置中的配音服务或音色未配置完整"}
    name = next((v.get("name") for v in config.get("voices", []) if v.get("id") == voice), None)
    return {**local, "voice_stamp": tracks._digest(config), "voice_default": provider,
            "voice_label": f'{meta["name"]} · {name or voice or "服务默认音色"}'}


def read_aloud(folder, lines):
    if sys.platform == "win32":
        (folder/"speech.txt").write_text(lines, encoding="utf-8")
        # Keep user text entirely out of the command, even for multi-line scripts.
        script = """
        $ErrorActionPreference = 'Stop'
        Add-Type -AssemblyName System.Speech
        $reader = New-Object System.Speech.Synthesis.SpeechSynthesizer
        try {
            $text = Get-Content -LiteralPath 'speech.txt' -Encoding UTF8 -Raw
            $reader.SetOutputToWaveFile((Join-Path $PWD.Path 'local.wav'))
            $reader.Speak($text)
        } finally { $reader.Dispose() }
        """
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                       cwd=folder, check=True, timeout=600, capture_output=True)
        return folder/"local.wav"
    if not Path("/usr/bin/say").is_file():
        raise ValueError("当前系统没有可用的本机朗读，请指定音频或配置配音服务")
    src = folder/"local.aiff"
    subprocess.run(["/usr/bin/say", "-v", "Tingting", "-o", str(src)],
                   input=lines, text=True, check=True, timeout=600)
    return src


def local_file(P, pid, doc, duration):
    lines = "\n".join(line["text"] for line in doc["lines"] if line.get("text", "").strip())
    if not lines:
        raise ValueError("没有可朗读的口播文字")
    target = P.pdir(pid)/"raw"/("本机配音-" + tracks._digest([lines, duration])[:12] + ".wav")
    if target.is_symlink():
        raise ValueError("配音文件路径异常")
    if target.is_file():
        return target.name
    with tempfile.TemporaryDirectory() as folder, guard.output(target, exclusive=True) as tmp:
        src = read_aloud(Path(folder), lines)
        rate = P.media_dur(src) / duration if duration else 1
        P.sh(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af",
              f"atempo={min(1.2, max(.85, rate))}", "-ar", "44100", str(tmp)])
    return target.name


class SynthesisFailed(Exception):
    """Only synthesis failures may trigger an offline fallback."""


def synthesize(P, request, provider, text, voice, speed, temp):
    if request and (request["voice"] != provider or request.get("voice_stamp") != tracks._digest(tts.cfg(provider))):
        raise ValueError("当前配音未获授权或配置已变，请重新确认服务")
    try:
        result = tts.synthesize(text, voice, str(temp), provider=provider, speed=speed)
        if not temp.stat().st_size or not P.media_dur(temp) > 0:
            raise tts.TTSError("配音服务未返回有效音频")
        return result
    except (tts.TTSError, tts.NotConfigured, OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        if not request:
            raise
        raise SynthesisFailed from error


def render(P, pid, project, request):
    if not request or (project.get("voice_audio") and not automatic_file(project)):
        return P._voice_track(pid, project, request)
    if request["voice"] == "local":
        reason = request.get("voice_reason") or "本轮选择本机配音"
    else:
        try:
            return P._voice_track(pid, {**project, "voice_audio": ""}, request)
        except SynthesisFailed:
            reason = f'{tts.DEFAULTS[request["voice"]]["name"]} 合成失败'
    doc = P._script(pid, project)
    if not doc or not doc.get("lines"):
        raise ValueError("请先完成导演稿")
    try:
        name = local_file(P, pid, doc, request.get("duration", 0))
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        raise ValueError(f"{reason}，本机朗读也不可用，请检查配音设置或指定音频") from error
    note = reason + "，已使用本机朗读"
    P._voice_track(pid, {**project, "voice_audio": name}, request)
    P.save(pid, {**P.load(pid), "voice_origin": "agent", "voice_audio": name, "voice_note": note})
    return note
