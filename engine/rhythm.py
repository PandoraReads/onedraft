"""Analyze local audio only. All returned coordinates are seconds on the edit clock."""
import math
import subprocess
from functools import lru_cache
from pathlib import Path


def grid(envelope):
    """Reject weak periodicity and irregular isolated transients. Frames are 10 ms."""
    if len(envelope)<300 or not max(envelope):
        return []
    rms=math.sqrt(sum(x*x for x in envelope)/len(envelope))
    peaks=[i for i,x in enumerate(envelope) if x>=rms*1.4 and x==max(envelope[max(0,i-4):i+5])]
    if len(peaks)<5:
        return []
    def strength(period):
        return sum(envelope[i]*(max(envelope[i+period-1:i+period+2])+envelope[i+period]) for i in peaks if i+period+1<len(envelope))
    lag=max(range(33,91),key=strength)
    def support(phase):
        return sum(envelope[i] for i in peaks if abs((i-phase+lag/2)%lag-lag/2)<=3)
    phase=max(range(lag),key=support)
    if support(phase)<.36*sum(envelope[i] for i in peaks):
        return []
    return [i/100 for i in peaks if abs((i-phase+lag/2)%lag-lag/2)<=3]


def snap(at,points,limit=.12):
    point=min(points,key=lambda x:abs(at-x),default=at)
    return point if abs(point-at)<=limit else at


def signal(path,length,offset=0):
    import numpy as np
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(offset),"-i",str(path),"-t",str(length),"-vn","-ac","1","-ar","8000",
                      "-f","s16le","-"],capture_output=True,timeout=45,check=True)
    return np.frombuffer(r.stdout,dtype="<i2").astype("float32")


LABELS = {"natural":"自然叙事","light":"轻度卡点","strong":"强节奏","music":"音乐驱动","auto":"智能判断"}
# Maximum offset in seconds. Voice, subtitles and source in/out points never use this table.
LIMITS = {
    "light":  {"picture":.12,"motion":.10,"word":.07,"accent":.10,"camera":.12,"sound":.08},
    "strong": {"picture":.24,"motion":.19,"word":.11,"accent":.20,"camera":.23,"sound":.16},
    "music":  {"picture":.40,"motion":.24,"word":.12,"accent":.24,"camera":.32,"sound":.20},
}


def setting(p):
    mode = p.get("pace", "light" if p.get("beat_cut") is True else "natural")
    if not isinstance(mode,str) or mode not in LABELS:
        raise ValueError("请选择有效的剪辑节奏")
    return mode


def guidance(p):
    mode=setting(p)
    if mode=="natural":
        return ""
    rule={
        "light":"优先语义，只在证据出现、步骤更新或重点词出现处给一次轻强调。",
        "strong":"在动作变化、关键词和结果处交替安排画面切换、镜头推进或动效揭示，留出看清的时间。",
        "music":"为配乐安排有长短变化的连续镜头，标明唯一重点句，在结果揭晓前留出空间。优先使用无原声空镜承接拍点。",
        "auto":"结合视频类型与时长安排节奏，教程保留完整操作，快节奏短片在动作处强调，Vlog 优先场景连续。",
    }[mode]
    return ("\n剪辑节奏选用"+LABELS[mode]+"。"+rule+
            "节拍由本地渲染器检测，不编造拍点。不要为卡点增加转场，不改变口播、字幕、锁定段或精确指示位置。")


def clock(p,duration,points,tokens,accents=()):
    requested=setting(p)
    if requested=="natural":
        return None
    music=sorted({round(t,4) for t in points if 0<t<duration})
    pauses=[b["start"] for a,b in zip(tokens,tokens[1:])
            if 0<b["start"]<duration and b["start"]-a.get("end",a["start"])>.12]
    mode=requested
    kind=p.get("video_type")
    if mode=="auto":
        if music and (kind=="vlog" or (p.get("mode")=="footage" and not tokens and kind in ("general","auto",None))):
            mode="music"
        elif music and kind=="social" and duration<=120:
            mode="strong"
        else:
            mode="light"
    basis="配乐强拍" if music else "口播停顿" if pauses else "无可靠节拍"
    # A spoken pause is an anchor for accents, never a reason to recut a montage aggressively.
    if not music and pauses:
        mode="light"
    return {"requested":requested,"mode":mode,"basis":basis,"beats":music or sorted(set(pauses)),
            "accents":sorted(set(accents)&set(music)),"aligned":0}


def _spectrum(samples):
    import numpy as np
    frames=np.lib.stride_tricks.sliding_window_view(samples,256)[::80]
    spectra=np.log1p(np.abs(np.fft.rfft(frames*np.hanning(256),axis=1)))
    return np.maximum(0,np.diff(spectra,axis=0)).sum(axis=1)


@lru_cache(maxsize=24)
def _analysis(path,stamp,seconds,offset):
    """Decode only the audible section. Bound FFT memory even on long recordings."""
    import numpy as np
    x=signal(path,seconds,offset)
    length=len(x)/8000
    if len(x)<24000:
        return (),(),length
    envelope=np.concatenate([_spectrum(x[i:i+240256]) for i in range(0,len(x)-335,240000)])
    # Positive spectral flux sees an attack just before its centre. Locate the transient itself.
    def transient(t):
        start=int(round(t*8000))
        return round((start+int(np.argmax(abs(x[start:start+400]))))/8000,4)
    anchors=[]
    for i in range(0,len(envelope),3000):
        for local in grid(envelope[i:i+3000].tolist()):
            t=transient(i/100+local)
            if not anchors or t-anchors[-1]>.19:
                anchors.append(t)
    # Prefer strong attacks inside energetic phrases for an already planned reveal.
    def power(t):
        i=round(t*8000)
        return float(np.mean(np.square(x[max(0,i-2000):i+4000])))
    ranked=sorted(anchors,key=power,reverse=True)
    accents=ranked[:len(ranked)//4] if ranked and power(ranked[0])>power(ranked[len(ranked)//2])*1.3 else []
    return tuple(anchors),tuple(accents),length


def music_points(path,duration,offset=0,loop=False):
    try:
        src=Path(path)
        hits,loud,length=_analysis(str(src),src.stat().st_mtime_ns,round(duration,4),offset)
    except (ImportError,OSError,ValueError,subprocess.SubprocessError):
        return [],[]
    repeats=math.ceil(duration/length) if loop and hits and 0<length<duration else 1
    def extend(rows):
        return [round(i*length+t,4) for i in range(repeats) for t in rows if i*length+t<duration]
    return extend(hits),extend(loud)


def music_span(path,duration,offset=0,loop=False,force=False):
    import music_map
    try:
        return music_map.window(music_map.analyze(path,force),duration,offset,loop)
    except (ImportError,OSError,ValueError,subprocess.SubprocessError):
        points,accents=music_points(path,duration,offset,loop)
        return {"engine":"DSP","beats":points,"downbeats":[],"accents":accents,"sections":[],"bpm":0}


def metadata(data,offset,duration):
    bars=[round(v-offset,4) for v in data.get("downbeats",[]) if 0<=v-offset<duration]
    sections=[{**s,"start":max(0,round(s["start"]-offset,4)),"end":min(duration,round(s["end"]-offset,4))}
              for s in data.get("sections",[]) if s["end"]>offset and s["start"]<duration+offset]
    return {"engine":data.get("engine",""),"bpm":data.get("bpm",0),"downbeats":bars,"sections":sections}


def beats(path,duration):
    return music_points(path,duration)[0]


def project_clock(p,duration,tokens,doc=None,al=None):
    if setting(p)=="natural":
        return None
    music=p.get("bgm")
    key=((doc or {}).get("edit_design") or {}).get("key_line")
    anchor=(al or {}).get(key,{}).get("start")
    reach=2 if anchor is not None and setting(p) in ("music","auto") else 0
    points,accents=[],[]
    data={}
    if music and "aud" not in p.get("track_mutes",[]) and p.get("bgm_volume",.22)>0:
        try:
            import audio_lib
            data=music_span(audio_lib.lookup(music)[2],duration+reach,loop=True)
            points,accents=data["beats"],data["accents"]
        except (KeyError,ValueError,ImportError,OSError):
            pass
    current=clock(p,duration,points,tokens,accents)
    offset=0
    if reach and current["mode"]=="music":
        # Trim the introduction of the music only. Never move the speaker to reach an accent.
        offset=next((round(t-anchor,4) for t in accents if anchor<=t<=anchor+reach),0)
        if offset:
            current=clock(p,duration,[round(t-offset,4) for t in points],tokens,[round(t-offset,4) for t in accents])
    return {**current,**metadata(data,offset,duration),"offset":offset}


def target(c,at,kind,low=0,high=math.inf,important=False):
    if not c or not c.get("beats") or c.get("mode") not in LIMITS:
        return at
    from bisect import bisect_left,bisect_right
    limit=LIMITS[c["mode"]][kind]
    def nearby(points):
        return points[bisect_left(points,max(at-limit,low)):bisect_right(points,min(at+limit,high))]
    selected=nearby(c.get("accents",[])) if important else []
    bars=nearby(c.get("downbeats",[])) if kind in ("picture","camera","motion") and c["mode"]=="music" else []
    return min(selected or bars or nearby(c["beats"]),key=lambda t:abs(at-t),default=at)


def protected(doc,al):
    design=doc.get("edit_design") or {}
    def ranges(keys):
        return [(al[k]["start"],al[k]["span_end"]) for k in keys if k in al]
    return ranges(design.get("plain_lines") or []),ranges([design.get("key_line")])


def moved(a,b):
    return abs(a-b)>.001


def report(c):
    if not c:
        return ""
    counts="、".join(f"{key} {n} 处" for key,n in c.get("changes",{}).items() if n)
    detail=f" · {c['engine']} · {c['bpm']} BPM" if c.get("bpm") else ""
    return f"{LABELS.get(c.get('mode'),'轻度卡点')} · {c['basis']}{detail} · "+(counts or "保留原切点")


@lru_cache(maxsize=128)
def peak(path,stamp):
    x=signal(path,.35)
    return round(float(abs(x).argmax())/8000,4) if len(x) else 0


def sticker_at(c,at,skip):
    t=target(c,at,"accent")
    return at if any(min(at,t)<b and max(at,t)>=a for a,b in skip) else t


def timed_effects(tl,rows):
    c=tl.get("rhythm")
    if not c or not c.get("beats"):
        return rows
    import audio_lib
    def timed(row):
        try:
            path=Path(audio_lib.lookup(row["sound"])[2])
            at=row["at"]
            why=row.get("why","")
            if why.startswith("转场 "):
                at=next((x["at"] for x in tl.get("transitions",[]) if "转场 "+x["name"]==why),at)
            elif not row.get("manual"):
                at=target(c,at,"sound")
            return {**row,"at":round(max(0,at-peak(path,path.stat().st_mtime_ns)),4)}
        except (KeyError,ValueError,OSError,ImportError,subprocess.SubprocessError):
            return row
    return [timed(row) for row in rows]


def arrange(tl,p,doc,al,tokens,clock_data=None):
    c=clock_data or project_clock(p,tl["duration"],tokens,doc,al)
    if not c:
        return tl
    quiet,key=protected(doc,al)
    def cue(at,kind,low=0,high=None):
        hi=min(tl["duration"]-.04,high if high is not None else math.inf)
        t=target(c,at,kind,low,hi,any(a<=at<b for a,b in key))
        return at if any(min(t,at)<b and max(t,at)>=a for a,b in quiet) else t
    def title(t):
        if "start" not in t or t.get("manual") or not t.get("kw"):
            return t
        previous=max((s["end"] for s in tl.get("titles",[]) if s.get("kw") and s["end"]<=t["start"]),default=0)
        return {**t,"start":cue(t["start"],"word",previous,t["end"]-.25)}
    def sticker(s):
        if s.get("manual") or "at" not in s:
            return s
        return {**s,"at":cue(s["at"],"accent",high=tl["duration"]-.25)}
    def transition(s):
        if s.get("manual") or tl["duration"]<=90 or "at" not in s:
            return s
        at=s["at"]
        t=cue(at,"accent",.5,tl["duration"]-.5)
        if any(min(t,at)<b and max(t,at)>=a for a,b in key):
            return s
        return {**s,"at":t}
    main=tl.get("aroll",{})
    spans=main.get("camera_spans",[])
    def camera(i,s):
        # Only retime a planned move within its visible range, preserving the joined hold.
        if not s.get("id") or s.get("phase")=="hold":
            return s
        a,b=s["start"],s["end"]
        start=cue(a,"camera",a,b-.55)
        hold=spans[i+1] if i+1<len(spans) else {}
        paired=hold.get("phase")=="hold" and hold.get("id")==s["id"] and hold["start"]==b
        end=cue(b,"camera",start+.55,hold["end"]-.12) if paired else b
        return {**s,"start":start,"end":end}
    ramps=[camera(i,s) for i,s in enumerate(spans)]
    cams=[{**s,"start":ramps[i-1]["end"]} if i and s.get("phase")=="hold" and
          s.get("id")==spans[i-1].get("id") and s["start"]==spans[i-1]["end"] else s for i,s in enumerate(ramps)]
    timed={k:[fn(s) for s in tl[k]] for k,fn in (("titles",title),("stickers",sticker),("transitions",transition)) if tl.get(k)}
    changes={**tl.get("_pace_changes",{}),**{name:sum(x!=y for x,y in zip(tl[k],timed[k]))
        for k,name in (("titles","重点词"),("stickers","贴纸"),("transitions","转场")) if k in timed},
        "运镜":sum(a!=b for a,b in zip(spans,ramps))}
    base={"aroll":{**main,"camera_spans":cams}} if cams else {}
    if c.get("offset") and tl.get("bgm"):
        base={**base,"bgm":{**tl["bgm"],"offset":c["offset"]}}
        changes={**changes,"配乐重音":1}
    return {**{k:v for k,v in tl.items() if k!="_pace_changes"},**timed,**base,
            "rhythm":{**c,"changes":changes,"aligned":sum(changes.values())}}


def preview(rows):
    def effect(row):
        t=float(row["at"])
        name=row["name"]
        if name in ("模糊","横向模糊","推近","拉远"):
            return f"gblur=sigma=3:enable='between(t,{t-.09},{t+.09})'"
        if name in ("泛光","泛白","叠化"):
            color="black" if name=="叠化" else "white"
            sign=-1 if color=="black" else 1
            return f"eq=brightness='{sign}*.68*max(0,1-abs(t-{t})/.13)':eval=frame"
        return ""
    return ",".join(filter(None,map(effect,rows)))
