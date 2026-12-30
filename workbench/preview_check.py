"""Verify the newly encoded file independently of the requested edit."""
import json
import math
import re
import subprocess


def findings(log,target,actual,outro=None):
    warnings=[]
    if target and abs(actual-target)>2:
        warnings.append(f"目标 {target:g} 秒，实际 {actual:.1f} 秒")
    for match in re.finditer(r"black_start:([\d.]+).*?black_duration:([\d.]+)",log):
        warnings.append(f"黑场 {match[1]} 秒起，持续 {match[2]} 秒")
    for match in re.finditer(r"silence_end:\s*([\d.]+).*?silence_duration:\s*([\d.]+)",log):
        if (outro and abs(float(match[1])-actual)<.1
                and float(match[1])-float(match[2])>=outro["start"]-.35):
            continue
        warnings.append(f"静音至 {match[1]} 秒，持续 {match[2]} 秒，请核对留白")
    return warnings[:20]


def inspect(path,target=0,outro=None):
    if not path.is_file() or path.is_symlink():
        raise ValueError("本轮未生成有效预览")
    probe=subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],
                         capture_output=True,text=True,check=True,timeout=20)
    obj=json.loads(probe.stdout)
    streams={s["codec_type"]:s for s in obj["streams"]}
    length=float(obj["format"]["duration"])
    if not math.isfinite(length) or length<=0 or not {"audio","video"}<=set(streams):
        raise ValueError("预览缺少有效音视频流")
    log=subprocess.run(["ffmpeg","-hide_banner","-nostats","-xerror","-i",str(path),
        "-vf","blackdetect=d=0.45:pix_th=0.1","-af","silencedetect=n=-45dB:d=2,volumedetect,ebur128=peak=true",
        "-f","null","-"],capture_output=True,text=True,check=True,timeout=max(90,length)).stderr
    warnings=findings(log,target,length,outro)
    peak=re.findall(r"Peak:\s+([-\d.]+) dBFS",log)
    loud=re.findall(r"I:\s+([-\d.]+) LUFS",log)
    if peak and float(peak[-1])>0:
        warnings.append("真峰值超过 0 dBFS，请检查削波")
    if "max_volume: -91" in log or "max_volume: -inf" in log:
        warnings.append("整条音轨接近静音")
    return {"duration":length,"size":path.stat().st_size,"codec":streams["video"]["codec_name"],
            "lufs":loud[-1] if loud else None,"peak":peak[-1] if peak else None,"warnings":warnings}


def caption_gaps(captions,segments):
    """Find uncovered speech without treating silent gaps between lines as speech."""
    ranges=sorted((c["start"],c["end"]) for c in captions if str(c.get("text","")).strip())
    index=0
    gaps=[]
    for segment in segments:
        start,end=segment["start"],segment["end"]
        while index<len(ranges) and ranges[index][1]<=start:
            index+=1
        pos=start
        k=index
        while k<len(ranges) and ranges[k][0]<end:
            a,b=ranges[k]
            if a-pos>.55:
                gaps.append(pos)
            pos=max(pos,b)
            k+=1
        if end-pos>.55:
            gaps.append(pos)
    return [f"{t:.1f} 秒附近口播缺少字幕覆盖" for t in gaps[:6]]
