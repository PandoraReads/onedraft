"""音频预处理（进剪映前用 FFmpeg 做好，剪映里不可再调，所以只做"清理型"处理）
prep = {"denoise": "light"|"strong"|false, "loudnorm": -16}
返回处理后的文件路径（缓存在 _work/prep/，源文件和参数不变就不重做）"""
import hashlib, os, subprocess, tempfile
from paths import WORK
DENOISE = {"light": "afftdn=nr=10:nf=-40", "strong": "afftdn=nr=20:nf=-35,highpass=f=80"}
def prepare(src, prep):
    if not prep: return src
    if not prep.get("denoise") and prep.get("loudnorm") is None:
        return src
    # All edit points use the file clock. Materialize the gap before the first
    # audio sample so audio-only players cannot discard a MOV stream offset.
    chain = ["aresample=48000:async=1:first_pts=0"]
    if prep.get("denoise"):
        # afftdn buffers 25 ms at 48 kHz. Flush its tail before trimming latency.
        chain += ["apad=pad_len=1200", DENOISE[prep["denoise"]],
                  "atrim=start_sample=1200", "asetpts=N/SR/TB"]
    if prep.get("loudnorm") is not None:
        chain.append(f"loudnorm=I={prep['loudnorm']}:TP=-1.5:LRA=11")
    # loudnorm may emit discontinuous packet timestamps, even for contiguous
    # samples. Re-clock the final 48 kHz stream so later seeks land on the beat.
    chain += ["aresample=48000", "asetpts=N/SR/TB"]
    st = os.stat(src)
    key = hashlib.md5(f"{src}|{st.st_mtime_ns}|{st.st_size}|{chain}".encode()).hexdigest()[:10]
    out = os.path.join(WORK, "prep", f"{os.path.splitext(os.path.basename(src))[0]}_{key}.m4a")
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with tempfile.TemporaryDirectory(dir=os.path.dirname(out)) as tmp:
            prepared = os.path.join(tmp, "audio.m4a")
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-map", "0:a:0",
                            "-af", ",".join(chain), "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
                            prepared], check=True)
            os.replace(prepared, out)
    return out
