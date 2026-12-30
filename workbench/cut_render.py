"""Preview and Jianying export read the same frame-quantized source ranges."""
from pathlib import Path
import math
import re

import cut_index as bank
import track_switches as switches
from cut_plan import schedule
from track_engine import _atomic, _digest, catalog, _window

NAMES={"ambient":"环境声","voice":"旁白","music":"配乐","effect":"音效"}


def encode(P,dest,args):
    temp=dest.with_suffix(".part"+dest.suffix)
    try:
        P.sh(["ffmpeg","-v","error","-y",*map(str,args),str(temp)])
        temp.replace(dest)
    finally:
        temp.unlink(missing_ok=True)


def segment(P,pid,folder,c,src,w,h):
    length=round((c["end"]-c["start"])*30)/30
    original=bank.raw(P,pid,c["source"])
    ident=_digest([src["stamp"],w,h,c["in"],c["out"],c["speed"],c["volume"]])[:24]
    path=folder/("clip-"+ident+".mov")
    image=src["kind"]=="image"
    still=folder/("still-"+ident+".mp4")
    if image and not still.exists():
        encode(P,still,["-loop","1","-framerate",30,"-i",original,"-t",length,
                        "-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2","-pix_fmt","yuv420p","-c:v","libx264","-preset","veryfast"])
    source=still if image else original
    speed=1 if image else c["speed"]
    if not path.exists():
        start=0 if image else c["in"]
        vf=(f"setpts=(PTS-STARTPTS)/{speed},fps=30,scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,tpad=stop_mode=clone:stop_duration={length},"
            f"trim=end_frame={round(length*30)},format=yuv420p[v]")
        sound=c["volume"]>0 and src["audio"]
        audio="[0:a]asetpts=PTS-STARTPTS" if sound else "anullsrc=r=48000:cl=stereo,anull"
        tempo=speed
        while tempo>2:
            audio+=",atempo=2"
            tempo/=2
        while tempo<.5:
            audio+=",atempo=0.5"
            tempo*=2
        af=(f"{audio},atempo={tempo},volume={c['volume']},aresample=48000,aformat=channel_layouts=stereo,"
            f"apad,atrim=end_sample={round(length*48000)}[a]")
        encode(P,path,["-ss",start,"-t",length if image else c["out"]-start,"-i",source,
                       "-filter_complex",f"[0:v]{vf};{af}","-map","[v]","-map","[a]",
                       "-c:v","libx264","-preset","veryfast","-crf",19,"-c:a","pcm_s16le"])
    return path,{"src":str(source),"track":"现场画面","start":c["start"],"cut_end":c["end"],"audio_prep":None,"volume":c["volume"],
                 "cuts":[{"src_start":0 if image else c["in"],"src_end":length if image else c["out"],"speed":speed}]}


def sound(P,pid,folder,c,src,idx):
    duration=c["end"]-c["start"]
    key=_digest([src["stamp"],c["in"],duration])[:24]
    wav=folder/("sound-"+key+".wav")
    if not wav.exists():
        encode(P,wav,["-ss",c["in"],"-i",bank.raw(P,pid,c["source"]),"-vn","-t",duration,"-ar",48000,
                      "-ac",2,"-af","apad","-c:a","pcm_s16le"])
    return {"src":str(wav),"start":c["start"],"end":c["end"],"volume":c["volume"],
            "track":NAMES[c["role"]]+str(idx+1)}


def overlays(P,p,folder,doc,times,pid=None):
    import motion_versions
    pid = pid or p['id']
    spans={s["id"]:s for s in times["clips"]}
    shots={s["id"]:s for s in doc.get("motions",[])}
    def render(s):
        parent=shots[s.get("resume") or s["id"]]
        mode=s.get("mode","full")
        alpha=mode=="overlay"
        css = P._style_css(p, parent.get("style"))
        data={**times["payloads"][s["id"]],"bg":"transparent" if alpha else "paper"}
        dest=folder/("motion-"+_digest([s["layout"],data,str(css),p["aspect"]])[:20]+(".mov" if alpha else ".mp4"))
        motion_versions.render(P,pid,p,s,str(css),data,dest,footage=True)
        dest=motion_versions.resolve(P,pid,p,s["id"],dest,footage=True)
        window=_window(P.CANVAS[p["aspect"]],s.get("corner","tr"),.47) if mode=="inset" else None
        start=times.get("entrances",{}).get(s["id"],(spans[s["from"]]["start"],))[0]
        return {"src":str(dest),"clip_id":s["id"],"start":start,
                "end":spans[s["to"]]["end"],"track":"动效 "+str(s.get("layer",1)),
                "blend":"alpha" if alpha else "normal","window":window}
    active = (c for c in shots.values() if f"motion:{c.get('layer',1)}" not in p.get("footage_mutes",[]))
    return [render(c) for c in sorted(active,key=lambda x:(x.get("layer",1),spans[x["from"]]["start"]))]


def captions(times):
    manual=[{"start":c["start"],"end":c["end"],"text":c["caption"]} for c in times["clips"] if c.get("caption")]
    groups=[]
    for w in times["words"]:
        if any(c["start"]<=w["start"]<c["end"] for c in manual):
            continue
        owner=(w["owner"],w.get("segment"))
        until=min(w["start"]+.45,w.get("until",times["duration"]))
        if groups and owner==groups[-1]["owner"] and w["start"]-groups[-1]["end"]<.1 and len(groups[-1]["text"])<15:
            old=groups[-1]
            groups[-1]={**old,"text":old["text"]+w["t"],"end":until}
        else:
            groups.append({"start":w["start"],"end":until,"owner":owner,"text":w["t"]})
    rows=sorted([*manual,*groups],key=lambda r:r["start"])
    def end(i,row):
        return min(rows[i+1]["start"] if i+1<len(rows) else times["duration"],row["end"])
    return [{"start":r["start"],"end":end(i,r),"text":r["text"]} for i,r in enumerate(rows)
            if end(i,r)>r["start"]]


def composite(P,folder,tl,size):
    w,h=size
    inputs=["-f","concat","-safe","1","-i",folder/"sequence.txt"]
    fx=[]
    canvas="0:v"
    if tl["aroll"][0].get("hide_video"):
        fx.append("[0:v]drawbox=color=black:t=fill[blank]")
        canvas="blank"
    for i,o in enumerate(tl["overlays"],1):
        inputs+=["-i",o["src"]]
        target=o["window"] or {"x":0,"y":0,"w":w,"h":h}
        x,y,width,height=[round(target[k]/3) for k in ("x","y","w","h")]
        start,end=o["start"],o["end"]
        fx.append(f"[{i}:v]scale={width}:{height},setpts=PTS-STARTPTS+{round(start*30)}/(30*TB)[f{i}]")
        fx.append(f"[{canvas}][f{i}]overlay={x}:{y}:enable='gte(n,{round(start*30)})*lt(n,{round(end*30)})'[v{i}]")
        canvas=f"v{i}"
    import rhythm
    approx=rhythm.preview(tl.get("transitions",[]))
    if approx:
        fx.append(f"[{canvas}]{approx}[trapprox]")
        canvas="trapprox"
    mixed=["[0:a]"]
    for j,a in enumerate(tl["location_audio"],len(tl["overlays"])+1):
        inputs+=["-i",a["src"]]
        fx.append(f"[{j}:a]volume={a['volume']},adelay={round(a['start']*48000)}S:all=1[m{j}]")
        mixed.append(f"[m{j}]")
    fx.append("".join(mixed)+f"amix=inputs={len(mixed)}:duration=first:normalize=0[audio]")
    encode(P,folder/"preview.mp4",[*inputs,"-filter_complex",";".join(fx),
            "-map",f"[{canvas}]" if fx and canvas!="0:v" else "0:v","-map","[audio]",
            "-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf",19,
            "-c:a","aac","-movflags","+faststart","-t",tl["duration"]])


def run(P,pid,p,doc,files,rev,act):
    folder=bank.cache(P,pid)
    ready=folder/"ready.json"
    target=folder/"timeline.json"
    if act=="push":
        saved=P.jload(ready,{}) or {}
        if saved.get("revision")!=rev or not (folder/"preview.mp4").exists() or saved.get("hash")!=_digest(P.jload(target)):
            raise ValueError("素材或方案已变，请先生成最新预览")
        name=re.sub(r"[^\w-]","",p["title"])[:48] or "素材剪辑"
        r=P.sh([P.PY,str(P.ROOT/"engine/compile.py"),str(target),"--name","OD_"+name])
        from delivery_guard import receipt
        draft=receipt(r,P.jload(target))
        _atomic(ready,{**saved,"draft":draft})
        return
    if not doc["clips"]:
        raise ValueError("请先在画面轨添加片段")
    size=P.CANVAS[p["aspect"]]
    times=switches.footage_times(p,schedule(doc,files,catalog(P),size))
    import pace_plan
    clock=pace_plan.footage_clock(P,pid,p,times)
    times=pace_plan.footage(times,doc,clock,size)
    off=set(p.get("footage_mutes",[]))
    ready.unlink(missing_ok=True)
    segments=[segment(P,pid,folder,c,files[c["source"]],size[0]//3,size[1]//3) for c in times["clips"]]
    (folder/"sequence.txt").write_text("".join(f"file {f.name}\nduration {c['end']-c['start']:.6f}\n"
        for (f,_),c in zip(segments,times["clips"])),encoding="ascii")
    audio=[sound(P,pid,folder,c,files[c["source"]],i) for i,c in enumerate(times["sounds"])]
    bases=[{**b,"hide_video":True} if "video" in off else b for _,b in segments]
    tl={"name":p["title"],"aroll":bases,"canvas":p["aspect"],"duration":times["duration"],
        "location_audio":audio,"overlays":overlays(P,p,folder,doc,times,pid),"assembly_revision":rev}
    if clock:
        tl={**tl,"rhythm":times["rhythm"]}
    import transition_plan
    if "video" not in off:
        tl={**tl,"transitions":transition_plan.footage(p,times["clips"],times["duration"])}
    caps=[] if "cap" in off else captions(times)
    if caps:
        import pack_presets as pk
        style=pk.captions_of(P.packaging_of(p) or {},p.get("caption_variant")) or {}
        _atomic(folder/"captions.json",{"captions":caps})
        tl={**tl,"captions":{**style,"src":str(folder/"captions.json")}}
    _atomic(target,tl)
    composite(P,folder,tl,size)
    if abs(P.media_dur(folder/"preview.mp4")-tl["duration"])>.05:
        raise ValueError("预览时长与时间线不一致，请检查剪点")
    warnings=[f"{c['source']} 的关键操作被加速超过两倍，请检查可读性" for c in times["clips"]
              if c.get("basis")=="screen" and c["speed"]>2.01]
    from assembly import settings
    timing={k:times[k] for k in ("clips","sounds","rhythm")} if clock else {}
    if clock and clock["requested"] in ("music","strong") and clock["basis"]!="配乐强拍":
        warnings=[*warnings,"未检测到可靠配乐强拍，"+("参考口播停顿" if clock["beats"] else "保留原节奏")]
    _atomic(ready,{"revision":rev,"hash":_digest(tl),"warnings":warnings,"captions":caps,"timing":timing,
                   "settings":settings(p),"stamps":{k:f["stamp"] for k,f in files.items()}})
