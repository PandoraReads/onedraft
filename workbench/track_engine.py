"""Storage, projection and rendering for the range editor. All media stays in the project."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import time

import track_plan as plan
import track_switches as switches
from track_motion import seconds, trigger
from page_state import page_payloads, pages_by_id, source as page_source


def catalog(P):
    if hasattr(P, "OP"):
        return P.OP.layout_catalog()
    return json.loads((P.ROOT/"motion/catalog/layouts.json").read_text(encoding="utf-8"))


def _digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def _assert_project(P, pid):
    if not isinstance(pid, str) or not pid or Path(pid).name != pid or pid in (".",".."):
        raise ValueError("项目编号无效")
    if P.pdir(pid).resolve().parent != P.PROJECTS.resolve():
        raise ValueError("项目路径无效")


def transcript_script(P, pid, p):
    tr = P.jload(P.W(pid)/"transcript_cut.json", {}) or {}
    lines = [{"id":f"L{i+1}", "text":s["text"], "role":"point", "visual":{"type":"aroll"}}
             for i,s in enumerate(tr.get("segments", [])) if str(s.get("text") or "").strip()]
    return {"lines":lines, "topic":p.get("title"), "record_mode":p.get("mode"), "aspect":p.get("aspect"),
            "id":pid, "mode":"own", "from_transcript":True}


def view(P, pid):
    from delivery_guard import stamp
    _assert_project(P, pid)
    p = P.load(pid)
    sc = P._script(pid,p) or transcript_script(P,pid,p)
    state = P.jload(P.W(pid)/"broll.json", {}) or {}
    legacy_pip = bool(not plan.active(sc) and p.get("mode")=="talking" and p.get("aroll")
                      and p.get("pip_on_broll",True) and (p.get("pip_on_broll_forced")
                      or ((P.packaging_of(p,sc) or {}).get("pip") or {}).get("on_broll",True)))
    projected = plan.upgrade(sc, state, p.get("mode","talking") == "talking" and p.get("motion_transparent",True),
                             legacy_pip)
    revision = _digest([sc, state if not plan.active(sc) else {}, p.get("screens"),p.get("aroll"),
                        p.get("mode"),p.get("pip_on_broll"),legacy_pip,p.get("motion_transparent"),p.get("track_mutes",[]),
                        p.get("caption_style"),p.get("bilingual"),p.get("packaging"),p.get("caption_variant"),
                        stamp(P.W(pid)/"captions.json"),stamp(P.W(pid)/"captions_bi.json")])
    return {"revision":revision, "active":plan.active(sc), **plan.lanes(projected),
            "muted_clips":sorted(switches.hidden_clips(p, projected)) if p.get("track_mutes") else [],
            "lines":[{"id":l["id"], "text":l.get("text","")} for l in sc.get("lines",[])]}


def _atomic(path, doc):
    # Windows requires the writer to close before rename or cleanup.
    stream = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    tmp = Path(stream.name)
    try:
        with stream:
            json.dump(doc, stream, ensure_ascii=False, indent=1, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def update(P, pid, body, *, prepared=None):
    _assert_project(P,pid)
    if not isinstance(body,dict):
        raise ValueError("轨道操作需要 JSON 对象")
    with P._lock:
        if P.status(pid).get("running"):
            raise ValueError("正在剪辑，请等本轮结束后保存")
        p = P.load(pid)
        before = view(P,pid)
        if before["revision"] != body.get("revision"):
            raise ValueError("轨道已经改变，请关闭后重新打开编辑器")
        if body.get("act") in ("remove_keyword","text_fx"):
            import text_effects
            return text_effects.update(P,pid,p,body)
        if body.get("act") == "switch":
            changed = switches.changed(p, body)
            if changed != p:
                _atomic(P.pdir(pid)/"project.json", changed)
                mark_changed(P, pid, switches_only=True)
            return {"ok": True, "tracks": view(P, pid)}
        path = P.pdir(pid)/(p.get("script") or "script.json")
        if path.resolve().parent != P.pdir(pid).resolve() or path.suffix != ".json" or path.name == "project.json":
            raise ValueError("项目导演稿路径无效")
        original = P._script(pid,p)
        if not original and (p.get("script") or path.exists()):
            raise ValueError("原导演稿无法读取，请先检查文件")
        sc = original or transcript_script(P,pid,p)
        doc = {**sc,"record_mode":sc.get("record_mode") or p.get("mode","talking"), "track_version":2, "lines":plan.clean_lines(sc), **plan.lanes(before)}
        edited = plan.edit(doc,body)
        clip = body.get("clip") if body.get("act") == "save" else None
        if prepared is not None:
            # Recheck the revision inside the project lock before importing a reviewed result.
            from delivery_guard import output
            plan.validate(edited, catalog(P))
            raw = P.pdir(pid) / "raw"
            if raw.is_symlink() or body.get("track") != "materials" or not clip.get("source"):
                raise ValueError("素材导入位置无效")
            raw.mkdir(exist_ok=True)
            with output(raw / clip["source"], exclusive=True) as tmp:
                shutil.copyfile(prepared, tmp)
        elif isinstance(clip,dict) and clip.get("source") and clip["source"] not in P.raw_files(pid):
            raise ValueError("没有找到项目里的素材文件")
        if clip and clip.get("legacy") and not any(c.get("legacy") == clip["legacy"] and c["id"] == clip["id"]
                                                    for c in before[body["track"]]):
            raise ValueError("不能新增旧版素材引用")
        store_script(P,pid,path,edited)
        if not p.get("script"):
            P.save(pid,{**p,"script":path.name})
        return {"ok":True, "tracks":view(P,pid)}


def _raw(P,pid,name):
    raw = (P.pdir(pid)/"raw").resolve()
    src = (raw/name).resolve()
    if src.parent != raw or not src.is_file() or src.suffix.lower() not in plan.IMAGES | plan.VIDEOS:
        raise ValueError(f"素材池缺少可用文件 {name}")
    return src


def _media(P,pid,p,clip,cache):
    if clip.get("source"):
        return _raw(P,pid,clip["source"])
    old = (P.jload(P.W(pid)/"broll.json",{}) or {}).get(clip["legacy"],{}) if clip.get("legacy") else {}
    query = clip.get("query","")
    import media
    if old.get("pick") and old.get("query") == query:
        return Path(media.fetch(old["pick"]))
    info = cache.get(clip["id"],{})
    sig = _digest([query,clip.get("alt"),p["aspect"],clip["type"]])
    if info.get("signature") == sig:
        return Path(media.fetch(info["pick"]))
    if not query or clip["type"] == "image":
        raise ValueError(f"{clip['id']} 缺少图片或视频，请从素材池指定文件")
    if not media.public_config().get("ready"):
        raise ValueError(f"{clip['id']} 未配置素材站，请选择本地图片或视频")
    for q in [query]+clip.get("alt",[]):
        choices = media.search(q,p["aspect"],clip["_duration"])
        if choices:
            valid = [c for c in choices if c.get("dur",0) >= clip["_duration"]] or choices
            pick,why = valid[0],"按时长和素材站排序"
            source = Path(media.fetch(pick))
            cache[clip["id"]] = {"signature":sig,"pick":pick,"why":why}
            _atomic(P.W(pid)/"track_candidates.json",cache)
            return source
    raise ValueError(f"{clip['id']} 没找到素材，请修改搜索词或选择本地文件")


def prepare_source(P, sources, canvas, duration, fit, dest, camera=None, delay=0):
    """One silent, frame-sized segment per range. Continue through screen takes, then hold the last frame."""
    w,h = canvas
    inputs, filters, remaining = [], [], duration
    for src,offset in sources:
        if remaining <= .001:
            break
        image = src.suffix.lower() in plan.IMAGES
        avail = remaining if image else P.media_dur(src) - offset
        if avail <= 0:
            continue
        take = min(remaining,avail)
        inputs += (["-loop","1"] if image else ["-ss",str(offset)])+["-t",str(take),"-i",str(src)]
        scale = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}" if fit=="cover" else
                 f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black")
        i = len(filters)
        filters.append(f"[{i}:v]{scale},setsar=1,fps=30,format=yuv420p,setpts=PTS-STARTPTS[v{i}]")
        remaining -= take
    n = len(filters)
    if not n:
        raise ValueError("素材起点超出可用时长")
    chain = "".join(f"[v{i}]" for i in range(n))
    import lens
    motion=lens.filter_for(camera,w,h,duration,delay)
    filters.append(f"{chain}concat=n={n}:v=1:a=0,tpad=stop_mode=clone:stop_duration={duration},trim=duration={duration}{motion}[o]")
    temp = dest.with_suffix(".tmp.mp4")
    try:
        P.sh(["ffmpeg","-v","error","-y",*inputs,"-filter_complex",";".join(filters),
              "-map","[o]","-an","-t",str(duration),"-c:v","libx264","-crf","17","-preset","veryfast",str(temp)])
        temp.replace(dest)
        return max(0,remaining)
    finally:
        temp.unlink(missing_ok=True)


def _work(P,pid):
    folder = P.W(pid)/"tracks"
    folder.mkdir(exist_ok=True,parents=True)
    return folder


def alignment(P,pid,rows,p,doc,cuts):
    import outro_timing
    if not rows:
        return rows
    duration = outro_timing.length(cuts)
    last_word = 0
    if outro_timing.terminal_card(p,doc):
        transcript = P.jload(P.W(pid)/"transcript_cut.json",{}) or {}
        last_word = max((seg.get("end",0) for seg in transcript.get("segments",[])),default=0)
    timed = outro_timing.schedule(rows,p,doc,duration,last_word)
    if p.get("mode")=="tts":
        return [{**row, **({"start":0} if i==0 else {}),
                 **({"span_end":duration} if i==len(timed)-1 and duration and not row.get("outro") else {})}
                for i,row in enumerate(timed)]
    return timed


def _align(P,pid):
    rows = P.jload(P.W(pid)/"align.json",[]) or []
    if not rows:
        return {}
    p = P.load(pid)
    doc = P.jload(P.pdir(pid)/p["script"],{}) if p.get("script") else {}
    cuts = (P.jload(P.W(pid)/"roughcut.json",{}) or {}).get("cuts") or []
    return {r["id"]:r for r in alignment(P,pid,rows,p,doc,cuts)}


def _signature(doc,al,p,which):
    names = ("motion_shots",) if which == "motion" else plan.LANES[:-1]
    keys=("pace","beat_cut","bgm","bgm_volume","track_mutes","video_type","mode")
    import music_map
    timing=[music_map.version(),{k:p.get(k) for k in keys},doc.get("edit_design"),doc.get("motion_shots")] if p.get("beat_cut") or p.get("pace","natural")!="natural" else []
    return _digest([*timing,al,p.get("aspect"),p.get("screens") if which=="sources" else (p.get("style"),p.get("style_custom"),p.get("packaging")),
                    [doc.get(k,[]) for k in names]])


def _store(folder,which,files,doc,al,p):
    _atomic(folder/(which+".json"), {"revision":_signature(doc,al,p,which),"files":files})


def sources(P,pid,p,doc):
    plan.validate(doc,catalog(P))
    al, folder = _align(P,pid), _work(P,pid)
    cache = P.jload(P.W(pid)/"track_candidates.json",{}) or {}
    files, cursors, holds = {}, {}, []
    from delivery_guard import raw_versions
    before = raw_versions(P,pid)
    hidden = switches.hidden_clips(p, doc)
    tokens=[t for s in (P.jload(P.W(pid)/"transcript_cut.json",{}) or {}).get("segments",[]) for t in s.get("tokens",[])]
    import pace_plan
    _,ranges,_=pace_plan.project(p,doc,al,tokens)
    import rhythm
    clock=rhythm.project_clock(p,max((a["span_end"] for a in al.values()),default=0),tokens,doc,al)
    quiet,_=rhythm.protected(doc,al)
    for lane in plan.LANES[:-1]:
        rows = sorted(doc.get(lane,[]),key=lambda c:seconds(c,al)[0])
        for clip in rows:
            if clip["id"] in hidden:
                continue
            t0,t1 = ranges.get(clip["id"],seconds(clip,al))
            duration = round(t1-t0,3)
            cid = clip["id"]
            offset = clip.get("offset",0)
            if lane=="materials":
                media_clip = {**clip,"_duration":duration}
                files_in = [(_media(P,pid,p,media_clip,cache),offset)]
            elif lane=="screen_shots" and not clip.get("source"):
                slots = P.screen_slots((p.get("screens") or {}).get(plan.slot(clip)))
                if not slots:
                    raise ValueError(f"{cid} 尚未指派录屏，请在录屏轨道选择视频")
                files_in = []
                remaining = duration
                for filename,base in slots:
                    src = _raw(P,pid,filename)
                    start = base or cursors.get(src,0)
                    if remaining <= 0:
                        break
                    files_in.append((src,start))
                    consumed = min(max(0,P.media_dur(src)-start),remaining)
                    cursors[src] = start + consumed
                    remaining -= consumed
            elif clip.get("source"):
                files_in = [(_raw(P,pid,clip["source"]),offset)]
            elif clip.get("mode")=="hidden":
                from PIL import Image
                black = folder/"black.png"
                if not black.exists():
                    Image.new("RGB",(64,64)).save(black)
                files_in = [(black,0)]
            else:
                continue
            import lens
            camera=clip.get("camera")
            if lane=="screen_shots" and any(s.get("layout")=="screen-annotate" and
                    set(plan.extent(doc,s)) & set(plan.extent(doc,clip)) for s in doc.get("motion_shots",[])):
                camera=None
            delay=lens.offset(camera or {},"",tokens,t0,t1)
            if camera and not any(t0<b and t1>a for a,b in quiet):
                camera,delay=pace_plan.lens_cue(camera,delay,t0,t1,clock)
            sig = _digest([camera,delay,[(str(f),f.stat().st_mtime_ns,f.stat().st_size,off) for f,off in files_in],duration,
                           p["aspect"],clip.get("fit","contain")])
            dest = folder/f"media-{sig[:20]}.mp4"
            if not dest.exists():
                hold = prepare_source(P,files_in,P.CANVAS[p["aspect"]],duration,clip.get("fit","contain"),dest,*((camera,delay) if camera else ()))
                if isinstance(hold,(int,float)) and hold>.1:
                    _atomic(dest.with_suffix(".hold.json"),{"seconds":hold})
            hold = (P.jload(dest.with_suffix(".hold.json"),{}) or {}).get("seconds",0)
            if hold>.1:
                holds.append(f"{cid} 素材不足，末帧停留 {hold:.1f} 秒")
            files[cid] = dest.name
    if before != raw_versions(P,pid):
        raise ValueError("生成过程中素材已变，请重新配素材")
    _atomic(folder/"sources.json",{"revision":_signature(doc,al,p,"sources"),"files":files,"raw":before})
    return ("；".join(holds)+"；" if holds else "") + f"图片与视频 {len(doc.get('materials',[]))} 段，录屏 {len(doc.get('screen_shots',[]))} 段，口播画面 {len(doc.get('aroll_shots',[]))} 段"


def motions(P,pid,p,doc,st):
    plan.validate(doc,catalog(P))
    al, folder = _align(P,pid), _work(P,pid)
    tr = P.jload(P.W(pid)/"transcript_cut.json",{}) or {}
    tokens = [t for s in tr.get("segments",[]) for t in s.get("tokens",[])]
    import pace_plan
    timed,_,_=pace_plan.project(p,doc,al,tokens)
    inputs = page_payloads(timed,al,tokens,P.CANVAS[p["aspect"]])
    pages = pages_by_id(doc)
    files = {}
    hidden = switches.hidden_clips(p, doc)
    for raw in doc.get("motion_shots",[]):
        if raw["id"] in hidden:
            continue
        shot = page_source(raw,pages)
        cid = shot["id"]
        P._log(pid,st,f"动效分镜 {cid}  {shot['from']}–{shot['to']}  {shot['layout']}")
        if shot.get("legacy"):
            old = P.W(pid)/"broll"/(shot["legacy"]+".mp4")
            if not old.exists():
                raise ValueError(f"{cid} 旧动效尚未生成，请重新选择版式")
            files[cid] = "legacy-"+cid+".mp4"
            shutil.copyfile(old,folder/files[cid])
            continue
        data = inputs[cid]
        alpha = shot.get("mode") == "overlay"
        bg = "transparent" if alpha else "white" if data.get("bg")=="white" else "paper"
        css = P._style_css(p, shot.get("style"))
        dest = folder/("motion-"+cid+(".mov" if alpha else ".mp4"))
        import motion_versions
        motion_versions.render(P,pid,p,shot,css,{**data,"bg":bg},dest)
        files[cid] = dest.name
    _store(folder,"motion",files,doc,al,p)
    return len(files)


def _window(canvas, corner, scale):
    w,h = canvas
    width,height = int(w*scale),int(h*scale)
    x = (w-width)//2 if corner=="bc" else int(w*.04) if corner.endswith("l") else w-width-int(w*.04)
    y = int(h*.06) if corner.startswith("t") else h-height-int(h*.13)
    return {"x":x,"y":y,"w":width,"h":height}


def narration_spans(p,options,covers,reserved,manual):
    """A manual base, hidden shot or PiP owns its entire interval."""
    if (p.get("mode","talking")!="talking" or not p.get("aroll")
            or not p.get("pip_on_broll",True)
            or {"main","aroll_shots"} & set(p.get("track_mutes",[]))
            or (options.get("on_broll") is False and not p.get("pip_on_broll_forced"))):
        return manual
    merged = []
    for start,end in sorted(covers):
        if merged and merged[-1][1]>=start:
            merged[-1] = [merged[-1][0],max(end,merged[-1][1])]
        else:
            merged.append([start,end])
    for left,right in reserved:
        merged = [[a,b] for start,end in merged
                  for a,b in ((start,min(left,end)),(max(right,start),end)) if a<b]
    return sorted([*merged,*manual],key=lambda row:row[0])


def compose(P,pid,p,doc,tl,al,rel):
    plan.check_director({**doc,"record_mode":"tts"} if P.TTS(p) else doc,catalog(P))
    folder = _work(P,pid)
    files = {}
    for group in ("sources","motion"):
        manifest = P.jload(folder/(group+".json"),{}) or {}
        if group=="sources" and "raw" in manifest:
            from delivery_guard import raw_versions
            if manifest["raw"] != raw_versions(P,pid):
                raise ValueError("素材已变，请重新配素材并生成预览")
        if manifest.get("revision") != _signature(doc,al,p,group):
            raise ValueError("轨道已改变，请从「渲染版式」重跑版式、素材、时间线和预览")
        files.update(manifest["files"])
    canvas = P.CANVAS[p["aspect"]]
    main = tl["aroll"]
    tr = P.jload(P.W(pid)/"transcript_cut.json",{}) or {}
    tokens = [t for segment in tr.get("segments",[]) for t in segment.get("tokens",[])]
    import pace_plan
    timed,ranges,changes=pace_plan.project(p,doc,al,tokens)
    if changes:
        tl["_pace_changes"]=changes
    pip = []
    covers, reserved = [], []
    overlays = []
    names = {"materials":"素材","screen_shots":"录屏","aroll_shots":"口播画面"}
    hidden = switches.hidden_clips(p, doc)
    package = P.packaging_of(p,doc) or {}
    for lane in ("aroll_shots","screen_shots","materials","motion_shots"):
        for c in sorted(timed.get(lane,[]),key=lambda v:(v.get("layer",1),seconds(v,al)[0])):
            if c["id"] in hidden:
                continue
            start,end = ranges.get(c["id"],seconds(c,al))
            end = min(end,tl["duration"])
            if end <= start:
                raise ValueError(f"{c['id']} 超出成片时间")
            mode = c.get("mode","full")
            cid = c["id"]
            if lane=="aroll_shots":
                reserved.append([start,end])
            elif mode=="full":
                covers.append([start,end])
            if cid not in files and (lane!="aroll_shots" or c.get("source") or mode=="hidden"):
                raise ValueError("轨道已重新启用，请点击「生成预览」重新准备片段")
            if lane=="aroll_shots" and cid not in files:
                if mode=="pip":
                    if P.TTS(p):
                        raise ValueError("配音模式需要选择实际的出镜视频")
                    pip.append([start,end,{"corner":c["corner"]}] if c.get("corner") else [start,end])
                continue
            src = folder/files[cid]
            if lane=="motion_shots":
                import motion_versions
                src = motion_versions.resolve(P,pid,p,cid,src)
            if not src.is_file():
                raise ValueError(f"缺少 {cid} 的渲染文件，请重新生成")
            track = "口播小窗素材" if mode=="pip" else names.get(lane,"动效 "+str(c.get("layer",1)))
            ov = {"clip_id":cid, "src":rel(src),"start":start,"end":end,"track":track}
            if mode=="hidden":
                ov = {**ov,"track":"隐藏口播"}
            if c.get("resume"):
                ov = {**ov, "resume":c["resume"]}
            if lane in ("motion_shots","screen_shots") and mode=="full" and not c.get("resume"):
                spec = package.get("layouts" if lane=="motion_shots" else "screens") or {}
                ov = {**ov,**{k:spec[k] for k in ("anim_in","anim_out") if spec.get(k)}}
            if mode == "overlay":
                ov.update(blend="alpha")
            if mode=="inset":
                ov.update(window=_window(canvas,c.get("corner","tr"),.47),fit="contain")
            if mode=="pip":
                from preview_window import geometry
                from window_art import center
                cfg = {**main["pip"],**({"corner":c["corner"]} if c.get("corner") else {})}
                w,h,*_ = geometry(cfg,canvas,canvas,1)
                x,y = center(cfg,canvas,w,h)
                ov.update(window={"x":round(x-w/2),"y":round(y-h/2),"w":w,"h":h},
                          fit="contain",presenter=cfg)
            if c.get("events"):
                ov["events"] = [{**e,"time":round(trigger(e,al,tokens),3)} for e in c["events"]]
            if c.get("target"):
                ov["target"] = c["target"]
            priority = 5 + c.get("layer",1) if lane=="motion_shots" else 10 if mode=="pip" else ("aroll_shots","screen_shots","materials").index(lane)
            overlays.append((priority,ov))
    tl["overlays"] = [ov for _,ov in sorted(overlays,key=lambda x:x[0])] + tl["overlays"]
    if any(c["id"] not in hidden for c in doc.get("aroll_shots",[])) or p.get("mode")!="screencast":
        main["pip_spans"] = narration_spans(p,package.get("pip") or {},covers,reserved,pip)
    if not main.get("pip_spans"):
        main.pop("pip_src",None)
    tl["track_revision"] = _revision(doc,al,p)
    return tl


def _revision(doc,al,p):
    return _digest([doc,al,{k:p.get(k) for k in ("aroll","camera","screens","aspect","style","style_custom","packaging")}])


def require_current(P,pid,p,tl):
    if (tl or {}).get("track_mutes", []) != p.get("track_mutes", []):
        raise ValueError("轨道开关已改变，请先重新生成预览")
    if (tl or {}).get("input_revision"):
        from delivery_guard import revision
        if tl["input_revision"] != revision(P,pid,p):
            raise ValueError("素材或设置已修改，请先重新生成时间线和预览")
    doc = P._script(pid,p)
    if plan.active(doc) and (tl or {}).get("track_revision") != _revision(doc,_align(P,pid),p):
        raise ValueError("已修改轨道，请先重新生成时间线")



def mark_changed(P,pid,switches_only=False):
    st = P.status(pid)
    invalid = {"timeline","preview","push"} if switches_only else {"layouts","broll","timeline","preview","push"}
    stages = {name:({"state":"todo","name":row.get("name","")} if name in invalid else row)
              for name,row in st["stages"].items()}
    _atomic(P.pdir(pid)/"status.json",{**st,"stages":stages,"tracks_dirty":True,
                                         "switch_dirty":switches_only or st.get("switch_dirty",False)})


def store_script(P,pid,path,doc):
    plan.validate(doc,catalog(P))
    backup = None
    if path.exists():
        backup = path.with_name(f"script.tracks-{time.time_ns()}.json")
        shutil.copy2(path,backup)
    _atomic(path,doc)
    mark_changed(P,pid)
    return backup


def fill_slots(P,pid,path,sc,todo,ai,writer):
    """A missing recording is replaced by a single shot per range, only on explicit request."""
    clips = [c for c in sc.get("screen_shots",[]) if not c.get("source") and plan.slot(c) in todo]
    ids = {c["id"] for c in clips}
    text = {l["id"]:l.get("text","") for l in sc["lines"]}
    request = [{**c,"lines":[[i,text[i]] for i in plan.extent(sc,c)]} for c in clips]
    import director
    kind = P.load(pid).get("video_type") or sc.get("video_type") or "explainer"
    profile = director.PROFILES.get(kind,director.PROFILES["explainer"])
    reply = ai.chat_json("motion","你是视频导演，只输出 JSON。" + profile["guide"],
        "下面每个录屏片段缺少素材，每个片段用一页全屏图文解释，禁止编造操作和数字。"
        "只用目录里的全屏版式。支持 reveal 时按 at 句子编号和 index 条目序号随口播出现。"
        "返回对象含 fills 数组，每项有原片段 id、layout、data、events。"
        + writer.layouts_text(only=profile["prefer"]+["boil-list","definition-card","workflow-flow","compare-card",
            "numbered-list","data-bar","quote-card","hero-stat","recap","timeline","lesson-board","transfer-board","evidence-focus"])
        + json.dumps(request,ensure_ascii=False))
    fills = {item["id"]:item for item in reply.get("fills",[])}
    if not ids or ids != fills.keys():
        raise ValueError("补位结果和录屏位不一致，原稿已保留")
    def convert(c):
        fill = fills[c["id"]]
        return {"id":c["id"],"from":c["from"],"to":c["to"],"mode":"full",
                "layout":fill["layout"],"data":fill["data"],"events":fill.get("events",[])}
    result = {**sc,"screen_shots":[c for c in sc["screen_shots"] if c["id"] not in ids],
              "motion_shots":sc.get("motion_shots",[])+[convert(c) for c in clips]}
    with P._lock:
        if P.status(pid).get("running") or P.jload(path)!=sc:
            raise ValueError("项目正在剪辑或已修改，请重新打开")
        store_script(P,pid,path,result)
    return {"filled":sorted(ids),"errors":[],"keys":todo}
