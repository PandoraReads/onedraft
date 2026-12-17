"""把分段变速的录屏预先渲染成一段原速视频（用于放大聚焦）。
原因（测试 16 反馈）：剪映里变速片段上的关键帧时间和预期不一致，录屏先缩小、圈注还在原位。
预渲染后录屏和圈注都是原速单段，镜头关键帧完全一致。代价：变速在剪映里不可再调。"""
import hashlib, json, os, subprocess
from paths import WORK
def bake_speed(src, segs, max_len=None):
    key = hashlib.md5((src + str(os.stat(src).st_mtime) + json.dumps(segs)).encode()).hexdigest()[:10]
    out = os.path.join(WORK, "prep", f"{os.path.splitext(os.path.basename(src))[0]}_speed_{key}.mp4")
    if os.path.exists(out): return out
    tmp = out + ".parts"; os.makedirs(tmp, exist_ok=True); parts = []
    for i, g in enumerate(segs):
        p = f"{tmp}/{i:02d}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(g["src_start"]), "-to", str(g["src_end"]), "-i", src, "-an",
                        "-vf", f"setpts=(PTS-STARTPTS)/{g['speed']},fps=30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                        "-pix_fmt", "yuv420p", p], check=True)
        parts.append(p)
    lst = tmp + "/list.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    return out
