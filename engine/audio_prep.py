"""音频预处理（进剪映前用 FFmpeg 做好，剪映里不可再调，所以只做"清理型"处理）
prep = {"denoise": "light"|"strong"|false, "loudnorm": -16}
返回处理后的文件路径（缓存在 _work/prep/，源文件和参数不变就不重做）"""
import hashlib, os, subprocess
from paths import WORK
DENOISE = {"light": "afftdn=nr=10:nf=-40", "strong": "afftdn=nr=20:nf=-35,highpass=f=80"}
def prepare(src, prep):
    if not prep: return src
    chain = []
    if prep.get("denoise"): chain.append(DENOISE[prep["denoise"]])
    if prep.get("loudnorm") is not None: chain.append(f"loudnorm=I={prep['loudnorm']}:TP=-1.5:LRA=11")
    if not chain: return src
    st = os.stat(src)
    key = hashlib.md5(f"{src}|{st.st_mtime}|{chain}".encode()).hexdigest()[:10]
    out = os.path.join(WORK, "prep", f"{os.path.splitext(os.path.basename(src))[0]}_{key}.m4a")
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-af", ",".join(chain),
                        "-ar", "48000", "-c:a", "aac", "-b:a", "192k", out], check=True)
    return out
