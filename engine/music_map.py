"""Local music analysis on the source clock. Cache data contains no audio."""
import hashlib
import json
import math
import os
import subprocess
import threading
import tempfile
from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path

import numpy as np

PACK = Path(__file__).with_name("beat_this_small")
VERSION = "small0-structure-3"
LOCK = threading.RLock()


def home():
    if os.environ.get("ONEDRAFT_HOME"):
        return Path(os.environ["ONEDRAFT_HOME"])/"music-analysis"
    try:
        from od_paths import CONF_DIR
    except ImportError:
        CONF_DIR = Path.home()/".opencut"
    return CONF_DIR/"music-analysis"


def available():
    return (PACK/"small0.onnx").is_file() and (PACK/"mel.npy").is_file() and find_spec("onnxruntime") is not None


def version():
    return VERSION + ("-onnx" if available() and not (home()/"disabled").exists() else "-dsp")


def manage(body):
    act = body.get("act")
    folder = home()
    with LOCK:
        if act in ("enable","disable"):
            folder.mkdir(parents=True,exist_ok=True)
            if act=="enable":
                if not available():
                    raise ValueError("缺少 Beat This! 模型或 ONNX Runtime")
                (folder/"disabled").unlink(missing_ok=True)
            else:
                (folder/"disabled").touch()
                session.cache_clear()
        elif act=="clear":
            for item in folder.glob("map-*.json"):
                item.unlink(missing_ok=True)
        elif act!="status":
            raise ValueError("不支持的音乐分析操作")
        return {"available":available(),"enabled":version().endswith("-onnx"),
                "bytes":sum(p.stat().st_size for p in PACK.glob("*") if p.is_file()),
                "cache":sum(p.stat().st_size for p in folder.glob("map-*.json") if p.is_file())}


@lru_cache(maxsize=1)
def session():
    import onnxruntime as ort
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False
    return ort.InferenceSession(str(PACK/"small0.onnx"),options,providers=["CPUExecutionProvider"])


def features(samples):
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(samples,512,mode="reflect"),1024)[::441]
    window = np.hanning(1025)[:-1].astype("float32")/32
    bank = np.load(PACK/"mel.npy",allow_pickle=False)
    def chunk(x):
        magnitude = np.abs(np.fft.rfft(x*window)).astype("float32")
        return np.log1p(1000*(magnitude@bank))
    return np.concatenate([chunk(frames[i:i+1500]) for i in range(0,len(frames),1500)])


def neural(mel):
    # Keep six context frames on both sides of every inference window.
    model = session()
    def run(i):
        start = max(0,min(i,len(mel)-1488))
        x = mel[start:start+1488]
        padded = np.pad(x,((6,1494-len(x)),(0,0)))
        raw = model.run(None,{"mel":padded[None]})
        return np.stack(raw)[:,0,6+i-start:6+len(x)]
    logits = np.concatenate([run(i) for i in range(0,len(mel),1488)],axis=1)
    def peaks(values):
        maxima = np.lib.stride_tricks.sliding_window_view(np.pad(values,3,constant_values=-np.inf),7).max(axis=1)
        return [int(i) for i in np.flatnonzero((values==maxima)&(values>0))]
    beats = peaks(logits[0])
    bars = peaks(logits[1])
    return beats,[i for i in beats if any(abs(i-j)<=3 for j in bars)]


def structure(mel,beats,bars):
    """Fit a small per-track acoustic state model. Labels describe energy, not lyrics."""
    n = len(mel)
    # One observation per second, with timbre, level and onset strength.
    bins = [mel[i:i+50] for i in range(0,n-1,50)]
    bands = np.array([x.mean(axis=0).reshape(8,16).mean(axis=1) for x in bins])
    level = bands.mean(axis=1)
    flux = np.array([np.maximum(0,np.diff(x,axis=0)).sum()/len(x) for x in bins])
    feat = np.column_stack((bands,level,flux))
    z = (feat-feat.mean(axis=0))/np.maximum(feat.std(axis=0),.08)
    power = level+.035*flux
    spread = max(.1,float(np.ptp(power)))
    intensity = (power-power.min())/spread
    # Deterministic farthest-first k-means groups recurring sections across the track.
    k = min(5,1+len(bins)//8)
    centers = z[[int(np.argmin(power))]]
    for _ in range(1,k):
        d = ((z[:,None]-centers)**2).sum(axis=2).min(axis=1)
        centers = np.vstack((centers,z[np.argmax(d)]))
    for _ in range(8):
        label = ((z[:,None]-centers)**2).sum(axis=2).argmin(axis=1)
        centers = np.array([z[label==j].mean(axis=0) if np.any(label==j) else centers[j] for j in range(k)])
    end = round((n-1)/50,4)
    def boundary(i):
        contrast = np.linalg.norm(z[i-3:i].mean(axis=0)-z[i:i+3].mean(axis=0))
        return float(contrast)+(label[i-1]!=label[i])
    candidates = sorted(((boundary(i),i) for i in range(3,len(bins)-2)),reverse=True)
    edges = [0,end]
    for score,i in candidates:
        if score<3.4 or len(edges)>=100:
            break
        hit = next((min(group,key=lambda t:abs(t-i)) for group in (bars,beats)
                    if group and min(abs(t-i) for t in group)<.65),i)
        if min(abs(hit-e) for e in edges)>=3:
            edges = [*edges,hit]
    def section(a,b):
        sl = slice(round(a),max(round(a)+1,round(b)))
        v = round(float(intensity[sl].mean()),3)
        tag = ("平稳" if spread<=.1 else "高能" if v>.68 else "铺垫" if not a and v<.46
               else "收束" if b==end and v<.46 else "舒缓" if v<.35 else "推进")
        return {"start":a,"end":b,"label":tag,"energy":v,"group":int(np.bincount(label[sl]).argmax())}
    bounds = sorted(edges)
    parts = [section(a,b) for a,b in zip(bounds,bounds[1:]) if b>a]
    def role(i,s):
        if len(parts)<2:
            return "单段"
        group = s["group"]
        repeated = any(prior["group"]==group for prior in parts[:i])
        if s["energy"]>=.68:
            return "高潮回归" if repeated else "高潮候选"
        if not i:
            return "引入"
        if i==len(parts)-1:
            return "尾段"
        if repeated:
            return "主题回归"
        return "发展" if s["energy"]>=parts[i-1]["energy"] else "过渡"
    return [{**part,"role":role(i,part)} for i,part in enumerate(parts)]


def extract(path):
    # Limit one analysis to 15 minutes. Long material uses the existing bounded DSP path.
    raw = subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(path),"-vn","-ac","1","-ar","22050",
                          "-t","901","-f","f32le","-"],capture_output=True,check=True,timeout=100).stdout
    x = np.frombuffer(raw,dtype="<f4")
    duration = len(x)/22050
    if duration<3 or duration>900:
        raise ValueError("支持分析 3 秒至 15 分钟的配乐")
    mel = features(x)
    engine = "DSP"
    frames,bars = [],[]
    if version().endswith("-onnx") and np.max(np.abs(x))>.001:
        try:
            frames,bars = neural(mel)
            if len(frames)>=4:
                engine = "Beat This! small0"
        except Exception as exc:
            import logging
            logging.getLogger(__name__).warning("Beat This unavailable: %s",type(exc).__name__)
    if engine=="DSP":
        import rhythm
        points,loud,_ = rhythm._analysis(str(path),path.stat().st_mtime_ns,duration,0)
        beats,down,accents = list(points),[],list(loud)
    else:
        def strength(i):
            part = x[max(0,i*441-800):i*441+3200]
            return float(np.mean(part*part))
        weights = [strength(i) for i in frames]
        limit = max(np.percentile(weights,75),np.median(weights)*1.25)
        # Correct frame quantization only for unambiguous, isolated transients.
        def position(i):
            start = max(0,i*441-1102)
            local = np.abs(x[start:i*441+1103])
            peak = int(np.argmax(local))
            if local[peak] > max(.005,6*float(np.sqrt(np.mean(local*local)))):
                return round((start+peak)/22050,4)
            return i/50
        beats = [position(i) for i in frames]
        down = [t for i,t in zip(frames,beats) if i in bars]
        accents = [b for b,w in zip(beats,weights) if w>=limit and w>1e-7]
    sections = structure(mel,beats,down)
    sections = [*sections[:-1],{**sections[-1],"end":duration}]
    bpm = round(60/float(np.median(np.diff(beats))),1) if len(beats)>3 else 0
    energy = float(np.maximum(0,np.diff(mel,axis=0)).mean())
    return {"engine":engine,"duration":duration,"beats":beats,"downbeats":down,"accents":accents,
            "sections":sections,"bpm":bpm,"energy":round(min(1,energy*4),3)}


def analyze(path,force=False):
    src = Path(path)
    stat = src.stat()
    key = hashlib.sha256(str((version(),src.resolve(),stat.st_size,stat.st_mtime_ns)).encode()).hexdigest()
    folder = home()
    cache = folder/("map-"+key+".json")
    with LOCK:
        if not force and cache.is_file():
            try:
                record = json.loads(cache.read_text())
                if all(k in record for k in ("sections","beats","duration","engine","downbeats","accents","energy","bpm")) and record["duration"]>=3:
                    return record
            except (ValueError,OSError,TypeError):
                pass
        result = extract(src)
        folder.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile("w",dir=folder,delete=False) as f:
            json.dump(result,f,ensure_ascii=False,allow_nan=False)
        os.replace(f.name,cache)
        return result


def window(data,duration,offset=0,loop=False):
    length = data["duration"]
    offsets = [i*length-offset for i in range(math.ceil((duration+offset)/length) if loop else 1)]
    def points(key):
        return [round(t+start,4) for start in offsets for t in data[key] if 0<=t+start<duration]
    sections = [{**s,"start":round(max(0,s["start"]+start),4),"end":round(min(duration,s["end"]+start),4)}
                for start in offsets for s in data["sections"] if s["end"]+start>0 and s["start"]+start<duration]
    return {**data,"duration":duration,"sections":sections,**{k:points(k) for k in ("beats","downbeats","accents")}}
