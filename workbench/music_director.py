"""Score local music, then plan edits within verified visual and audio ranges."""
import json
import math
import re
import subprocess
from pathlib import Path

import music_map as maps
import rhythm

ERRORS = (OSError,ValueError,KeyError,subprocess.SubprocessError)
MUSIC_NAME = re.compile(r"bgm|music|配乐|伴奏|背景音乐|纯音乐|原声带|instrumental",re.I)
NO_MUSIC = re.compile(r"(?:不加|不要|不用|无|去掉|关闭|禁用|取消|不需要)(?:任何|背景)?(?:音乐|配乐|BGM)",re.I)


def wants(p,text):
    pace = rhythm.setting(p)
    return not NO_MUSIC.search(text) and (pace=="music" or pace=="strong" or
        pace=="auto" and (p.get("video_type",p.get("kind")) in ("social","vlog") or
                          re.search(r"配乐|音乐|BGM",text,re.I) is not None))


def choose(tracks,text,kind,duration):
    """Ranking is a proxy for requested mood, never a classification of emotions."""
    soft = re.search("舒缓|安静|轻柔|治愈|温柔|慢节奏|沉静",text)
    fast = re.search("动感|活力|燃|快节奏|运动|激昂|高能",text)
    goal = .21 if soft else .9 if fast else .65 if kind in ("social","vlog") else .34
    def score(pair):
        item = pair[1]
        return (abs(item["bpm"]-(65+90*goal))/100+abs(item["energy"]-goal)*.45+
                .3*max(0,1-item["duration"]/max(1,duration)))
    return min((row for row in tracks if row[1].get("bpm")),key=score,default=None)


def analyze(src,force=False):
    try:
        return maps.analyze(src,force)
    except ERRORS:
        return None


def library():
    import audio_lib
    custom = audio_lib._custom_items()
    catalog = Path(audio_lib.ROOT)/"motion/catalog/jianying_audio_used.json"
    rows = json.loads(catalog.read_text()) if catalog.exists() else []
    return [s for s in [*custom,*rows] if s.get("sub")=="music" and s.get("name")]


def resolve(key):
    import audio_lib
    item = next((s for s in library() if key in (s.get("id"),s["name"])),None)
    if not item:
        raise ValueError("未找到本地配乐")
    return Path(audio_lib.lookup(item["id"])[2])


def pick_library(text,kind,duration,custom_only=False):
    import audio_lib
    candidates = []
    for s in library():
        if custom_only and not s.get("file"):
            continue
        # Never treat short sound effects as songs or download catalog entries.
        if not s.get("file") and not s.get("cache_file"):
            continue
        try:
            path = audio_lib.lookup(s["id"])[2]
            data = analyze(path)
        except ERRORS:
            continue
        if data and data["duration"]>=8 and data["bpm"] and (s.get("file") or data["duration"]>=15):
            candidates.append((s["name"],data))
        if len(candidates)>=6:
            break
    return choose(candidates,text,kind,duration)


def brief(data):
    if not data:
        return ""
    sections = "、".join(f'{s["start"]:.1f}至{s["end"]:.1f}秒 {s.get("role","")} {s["label"]}' for s in data["sections"][:24])
    marks = "、".join(str(v) for v in data.get("downbeats",[])[:32])
    return (f'\n本地实测节奏 {data["bpm"] or "不确定"} BPM。能量分段 {sections}。'
            f'小节首拍（秒）{marks or "未检出"}。铺垫和收束多留时间，推进段逐步缩短镜头，'
            '有动作的镜头优先放在高能段，挑一处最适合揭晓结果的位置。'
            '不按每拍切画面。实际话音、操作顺序、原声和锁定区间优先。')


def studio_project(p,r):
    text = r.get("text","")
    if NO_MUSIC.search(text):
        return {**p,"bgm":""}
    if r["mode"]=="footage":
        return p
    if not wants(p,text):
        return p
    pair = pick_library(text,r.get("kind"),r.get("duration",0))
    return {**p,"bgm":pair[0]} if pair else p


def studio_brief(p,r):
    if p.get("bgm") and rhythm.setting(p)!="natural" and p.get("bgm_volume",.22)>0 and "aud" not in p.get("track_mutes",[]):
        try:
            info = analyze(resolve(p["bgm"]))
            if info:
                return brief(maps.window(info,r.get("duration") or info["duration"],loop=True))
        except ERRORS:
            pass
    return ""


def pool_music(P,pid,p,files,body):
    key = body.get("music","")
    text = body.get("brief","")
    if not isinstance(key,str) or not isinstance(text,str):
        raise ValueError("配乐参数无效")
    if key=="off" or "aud" in p.get("footage_mutes",[]) or NO_MUSIC.search(text):
        return None
    if key and (key not in files or files[key]["kind"]!="audio"):
        raise ValueError("请从已分析的素材中选择配乐")
    if not key and not wants(p,text):
        return None
    import cut_index
    choices = [key] if key else [n for n,f in files.items() if f["kind"]=="audio" and MUSIC_NAME.search(n)][:6]
    tracks = [(n,a) for n in choices if (a:=analyze(cut_index.raw(P,pid,n)))]
    if key:
        if not tracks:
            raise ValueError("无法分析所选配乐，请选用 3 秒至 15 分钟的本地音频")
        return tracks[0]
    return choose(tracks,text,p.get("video_type"),body.get("target") or 0)


def montage(files,target,music):
    """Only build a new, silent montage. Never reorder a spoken/locked timeline."""
    import cut_select as select
    pool = select.pool(files)
    if not target or not music.get("beats") or not pool or any(f["audio"] for f,s in pool):
        return None
    if not any("activity" in s for _,s in pool):
        return None
    def identity(f,s):
        return s.get("fingerprint") if s.get("fingerprint") and s["tag"]!="star" else (f["name"],s["start"])
    # Keep the first occurrence of near-duplicate frames, as normal local editing does.
    remaining = list(reversed(list({identity(f,s):(f,s) for f,s in reversed(pool)}.values())))
    rows = []
    start = 0
    while remaining and start<target-.032:
        energy = next((s["energy"] for s in music["sections"] if s["start"]<=start<s["end"]),.4)
        idx = min(range(len(remaining)),key=lambda i:({"star":0,"keep":1,"check":2}[remaining[i][1]["tag"]],
                  abs(remaining[i][1].get("activity",0)-energy),i))
        f,s = remaining[idx]
        remaining = remaining[:idx]+remaining[idx+1:]
        max_len = min(target-start,s["end"]-s["start"])
        if max_len<.033:
            continue
        # Leave enough usable material to actually reach the requested duration.
        reserve = sum(b["end"]-b["start"] for _,b in remaining)
        minimum = max(.85,target-start-reserve)
        desired = start+min(max_len,max(minimum,4.5-2.8*energy))
        down = music["downbeats"]
        ticks = [v for v in music["beats"] if minimum<=v-start<=max_len and abs(v-desired)<=.85]
        end = min(ticks,key=lambda v:abs(v-desired)-(.35 if v in down else 0),default=desired)
        length = min(max_len,round((end-start)*30)/30)
        if length<.032:
            continue
        peak = s.get("peak",(s["start"]+s["end"])/2)
        strong = [v for v in music["accents"]+down if start+.12<=v<start+length-.1]
        hit = min(strong,key=lambda v:abs(v-start-length/2),default=start+length/2)
        begin = 0 if f["kind"]=="image" else min(s["end"]-length,max(s["start"],peak-(hit-start)))
        rows.append(select.clip(f,{**s,"start":begin,"end":min(s["end"],begin+length)}))
        start = round(start*30+length*30)/30
    return {"clips":rows} if rows else None


def attach(doc,pair):
    import cut_select as select
    if not pair or not doc["clips"] or doc.get("sounds"):
        return doc
    name,info = pair
    duration = sum(round((c["out"]-c["in"])*30/c.get("speed",1)) for c in doc["clips"])/30
    def sound(start):
        return {"id":select.uid(),"source":name,"role":"music","anchor":doc["clips"][0]["id"],
                "offset":start,"in":0,"out":min(info["duration"],duration-start),"volume":.22}
    starts = (i*info["duration"] for i in range(math.ceil(duration/info["duration"])))
    return {**doc,"sounds":[sound(t) for t in starts if duration-t>=.033]}


def handle(P,body):
    if not isinstance(body,dict):
        raise ValueError("音乐分析请求无效")
    act = body.get("act")
    if act in ("status","enable","disable","clear"):
        return maps.manage(body)
    if act=="library":
        data = analyze(resolve(body.get("id")))
        if not data:
            raise ValueError("无法分析这段配乐，请检查本地文件和时长")
        return {k:data[k] for k in ("engine","bpm","duration","sections")}
    if act not in ("map","reanalyze","pick"):
        raise ValueError("未知音乐分析请求")
    import track_engine as tracks
    pid = body.get("pid")
    tracks._assert_project(P,pid)
    p = P.load(pid)
    length = body.get("duration")
    if not isinstance(length,(int,float)) or not 0<=length<=21600:
        raise ValueError("时间线时长无效")
    if act=="pick":
        choice = pick_library(p.get("title",""),p.get("video_type"),length)
        if not choice:
            raise ValueError("没有合适的本地配乐，请先在素材库添加背景音乐")
        return {"name":choice[0],"bpm":choice[1]["bpm"]}
    force = act=="reanalyze"
    if body.get("footage") is True:
        import assembly, cut_index, cut_plan, pace_plan, track_switches
        doc = assembly.read(P,pid)["plan"]
        times = cut_plan.schedule(doc,cut_index.view(P,pid),tracks.catalog(P),P.CANVAS[p["aspect"]])
        return pace_plan.footage_clock(P,pid,{**p,"pace":"music"},track_switches.footage_times(p,times),force)
    if not p.get("bgm") or p.get("bgm_volume",.22)<=0 or "aud" in p.get("track_mutes",[]):
        return {}
    path = resolve(p["bgm"])
    if force:
        maps.analyze(path,True)
    al = tracks._align(P,pid)
    sc = P._script(pid,p) or {}
    return rhythm.project_clock({**p,"pace":"light"} if rhythm.setting(p)=="natural" else p,length,[],sc,al)
