"""Non-destructive edit decision list for footage and mixed projects."""
import json
import subprocess
import threading
import time
from contextlib import contextmanager

import cut_index as bank
import cut_plan as plan
import cut_select as select
import track_engine as te
import track_switches as switches


@contextmanager
def exclusive(P,pid):
    with P._lock:
        if P.status(pid)["running"]:
            raise ValueError("这个项目正在处理，请稍后再试")
        P._running[pid]=threading.current_thread()
    try:
        yield
    finally:
        with P._lock:
            P._running.pop(pid,None)


def read(P,pid):
    path=P.pdir(pid)/"assembly.json"
    if not path.exists():
        return {"plan":{"clips":[]},"history":[],"redo":[],"version":0}
    state=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(state.get("plan"),dict):
        raise ValueError("剪辑方案无法读取，未覆盖原文件")
    return state


def settings(p):
    keys = ("packaging","aspect","style","style_custom","video_type","caption_variant","caption_style","pkg_over")
    if "pace" in p or p.get("beat_cut"):
        keys += ("pace","beat_cut")
    if p.get("footage_motion_picks"):
        keys += ("footage_motion_picks",)
    if p.get("footage_mutes"):
        keys += ("footage_mutes",)
    import music_map
    return te._digest([p.get(k) for k in keys]+([music_map.version()] if p.get("beat_cut") or p.get("pace","natural")!="natural" else []))


def revision(state,files,p):
    return te._digest([state["version"],state["plan"],files,settings(p)])


def commit(P,pid,state,doc,act):
    history=state["history"]
    future=state["redo"]
    prior={"at":time.strftime("%m-%d %H:%M:%S"),"plan":state["plan"]}
    if act=="undo":
        hist,redo=history[:-1],[prior,*future]
    elif act=="redo":
        hist,redo=[*history,prior],future[1:]
    else:
        hist,redo=[*history,prior],[]
    result={"version":state["version"]+1,"plan":doc,"history":hist[-40:],"redo":redo}
    te._atomic(P.pdir(pid)/"assembly.json",result)
    (bank.cache(P,pid)/"ready.json").unlink(missing_ok=True)
    return result


def summary(doc,files,catalog,canvas):
    schedule=plan.schedule(doc,files,catalog,canvas)
    return {k:v for k,v in schedule.items() if k in ("clips","sounds","duration","warnings")}


def script_lines(P,pid,p):
    return [{"id":l["id"],"text":l.get("text","")} for l in (P._script(pid,p) or {}).get("lines",[])]


def overview(P,pid,p,state,files):
    rev=revision(state,files,p)
    try:
        from cut_render import captions
        times=plan.schedule(state["plan"],files,te.catalog(P),P.CANVAS[p["aspect"]])
        timeline={k:times[k] for k in ("clips","sounds","duration","warnings")}
        timeline={**timeline,"captions":captions(times)}
        error=""
    except ValueError as exc:
        timeline={"clips":[],"sounds":[],"duration":0}
        error=str(exc)
    folder=bank.cache(P,pid)
    render=P.jload(folder/"ready.json",{}) or {}
    ready=(render.get("revision")==rev and (folder/"preview.mp4").is_file()
           and render.get("hash")==te._digest(P.jload(folder/"timeline.json")))
    if ready and render.get("timing"):
        timing=render["timing"]
        audio={s["id"]:s for s in timing["sounds"]}
        timeline={**timeline,"clips":timing["clips"],"rhythm":timing["rhythm"],
                  "sounds":[audio.get(s["id"],s) for s in timeline["sounds"]]}
    import motion_versions
    return {"revision":rev,"version":state["version"],"plan":state["plan"],"timeline":timeline,
            "motion_versions":motion_versions.view(P,pid,p,state["plan"].get("motions",[]),footage=True),
            "mutes":p.get("footage_mutes",[]),"agent_enabled":True,
            "undo":len(state["history"]),"redo":len(state["redo"]),"files":files,"plan_issue":error,
            "history":[v["at"] for v in state["history"]],"ready":ready,"draft":render.get("draft","") if ready else "",
            "captions":render.get("captions",[]) if ready else [],
            "lines":script_lines(P,pid,p),"warnings":timeline.get("warnings",[])+(render.get("warnings",[]) if ready else [])}


def propose(P,pid,p,files,old,body):
    act=body["act"]
    selected=body.get("selection",[])
    names=body.get("names",list(files))
    if not isinstance(names,list) or not isinstance(selected,list):
        raise ValueError("请选择素材与片段")
    source={name:files[name] for name in names if name in files}
    import music_director as md
    import music_map
    import rhythm
    gaps=[]
    target=plan.number(body.get("target",0),0,21600) if act in ("local","story") else 0
    pair=md.pool_music(P,pid,p,source,body) if act in ("local","story") and not selected else None
    music=music_map.window(pair[1],target or pair[1]["duration"],loop=True) if pair else None
    if act=="arrange" and old.get("sounds") and rhythm.setting(p)!="natural":
        import pace_plan
        times=plan.schedule(old,files,te.catalog(P),P.CANVAS[p["aspect"]])
        music=pace_plan.footage_clock(P,pid,p,switches.footage_times(p,times))
    if act in ("arrange","story"):
        import rhythm
        brief=plan.text(body.get("brief",""),2000)+rhythm.guidance(p)+md.brief(music)
    if act=="arrange":
        import cut_director
        doc=cut_director.arrange(old,files,te.catalog(P),p.get("video_type","vlog"),
                                 brief,script_lines(P,pid,p),selected)
    elif act=="pair":
        screen,voice=files[body["screen"]],files[body["voice"]]
        sounds=old.get("sounds",[])
        paired=(len(sounds)==1 and sounds[0]["role"]=="voice" and sounds[0]["source"]==voice["name"]
                and sounds[0]["anchor"]==old["clips"][0]["id"] and not sounds[0].get("offset")
                and sounds[0]["in"]==0 and sounds[0]["out"]==voice["duration"]
                and all(c["source"]==screen["name"] and c.get("basis")=="screen" for c in old["clips"]))
        if not paired and (sounds or old.get("motions") or any(c.get("locks") for c in old["clips"])):
            raise ValueError("请先处理已有的锁定项、声音和动效，再整体配对")
        doc=select.pair(screen,voice,body.get("anchors",[]))
        if paired:
            def ranges(d):
                return [(c["in"],c["out"]) for c in d["clips"]]
            if ranges(old)==ranges(doc):
                doc={**old,"clips":[{**o,"speed":n["speed"]} for o,n in zip(old["clips"],doc["clips"])]}
            elif old.get("motions") or any(c.get("locks") for c in old["clips"]):
                raise ValueError("操作区间已经变化，无法安全复用动效或锁定项。请保留原片剪点，只修改讲解秒数。")
            else:
                doc={**doc,"sounds":[{**sounds[0],"anchor":doc["clips"][0]["id"]}]}
        gaps=[s["label"]+" · "+str(s["start"])+" 秒" for s in screen["shots"] if s["tag"]=="check"]
    else:
        target=plan.number(body.get("target",0),0,21600)
        kind=p.get("video_type","vlog")
        if act=="story":
            if not selected and (old.get("sounds") or old.get("motions") or any(c.get("locks") for c in old["clips"])):
                raise ValueError("已有声音、动效或锁定项，请先勾选可重剪的画面")
            if any(c["id"] in selected and set(c.get("locks",[]))&{"video","audio"} for c in old["clips"]):
                raise ValueError("已锁定画面或原声，请先单独解锁")
            choice=select.story(source,target,kind,brief,script_lines(P,pid,p))
            gaps=choice["gaps"]
        else:
            adaptive=music and kind!="tutorial" and rhythm.setting(p) in ("auto","music","strong")
            choice=(md.montage(source,target,music) if adaptive else None) or select.local(source,target,kind)
        doc=select.replace(old,selected,choice,prefer_new=act=="local")
        if pair:
            doc=md.attach(doc,pair)
    schedule=summary(doc,files,te.catalog(P),P.CANVAS[p["aspect"]])
    plan.protect(old,doc)
    return {"proposal":doc,"timeline":schedule,"gaps":gaps+schedule["warnings"]}


def execute(P,pid,body):
    import cut_render
    p=P.load(pid)
    files=bank.view(P,pid)
    state=read(P,pid)
    act=body["act"]
    old=state["plan"]
    rev=revision(state,files,p)
    if act not in ("view","agent_history") and body.get("revision")!=rev:
        raise ValueError("方案或素材已更新，请刷新后再试")
    if act in ("agent_history","agent_clear","agent_chat","agent_review"):
        import cut_agent
        return cut_agent.handle(P,pid,p,old,files,rev,body)
    if act in ("story","vision","arrange") and body.get("confirmed") is not True:
        raise ValueError("调用模型前需要确认发送内容")
    if act=="motion-choice":
        import motion_versions
        motion_versions.choose(P,pid,body.get("choice"),footage=True)
        return overview(P,pid,P.load(pid),state,files)
    if act=="switch":
        changed = switches.changed(p, body, old)
        if changed != p:
            te._atomic(P.pdir(pid)/"project.json", changed)
        return overview(P,pid,changed,state,files)
    if act in ("scan","speech","vision","mark"):
        names=body.get("names",P.raw_files(pid)) if act=="scan" else [body["name"]]
        if not isinstance(names,list) or not names:
            raise ValueError("请先添加素材")
        warnings=[]
        for name in names:
            try:
                if act=="mark":
                    item=bank.annotate(P,pid,files[name],body["shots"])
                elif act=="vision":
                    item=bank.describe(P,pid,files[name])
                else:
                    item=bank.index(P,pid,name,act=="speech")
                bank.store(P,pid,item)
            except (subprocess.SubprocessError,ValueError,RuntimeError) as exc:
                if act!="scan":
                    raise
                warnings.append(f"{name} 无法分析，请检查文件格式或时长")
        return {**overview(P,pid,p,state,bank.view(P,pid)),"issues":warnings}
    if act=="compare":
        return {"changes":select.align_words(files[body["name"]],script_lines(P,pid,p))}
    if act=="match":
        screen,voice=files[body["screen"]],files[body["voice"]]
        return {"anchors":select.suggest(screen,voice),"changes":select.align_words(voice,script_lines(P,pid,p))}
    if act in ("local","pair","story","arrange"):
        return propose(P,pid,p,files,old,body)
    if act in ("save","undo","redo"):
        if act=="save":
            doc=body["plan"]
        else:
            versions=state["history" if act=="undo" else "redo"]
            if not versions:
                raise ValueError("没有更多版本")
            doc=versions[-1 if act=="undo" else 0]["plan"]
        plan.schedule(doc,files,te.catalog(P),P.CANVAS[p["aspect"]])
        if act=="save":
            plan.protect(old,doc)
        if act!="save" or old!=doc:
            state=commit(P,pid,state,doc,act)
    elif act in ("preview","push"):
        cut_render.run(P,pid,p,old,files,rev,act)
    elif act!="view":
        raise ValueError("未知剪辑操作")
    return overview(P,pid,p,state,files)


def handle(P,pid,body):
    te._assert_project(P,pid)
    if not isinstance(body,dict) or not isinstance(body.get("act"),str):
        raise ValueError("无效请求")
    try:
        if body["act"] in ("view","agent_history"):
            return execute(P,pid,body)
        with exclusive(P,pid):
            return execute(P,pid,body)
    except (TypeError,KeyError,IndexError,AttributeError) as exc:
        raise ValueError("请检查素材、片段编号和操作参数") from exc
    except subprocess.SubprocessError as exc:
        raise ValueError("素材处理失败，请检查原文件和所选范围") from exc


def pipeline(P,pid,st,action):
    p=P.load(pid)
    files=bank.view(P,pid)
    state=read(P,pid)
    result=execute(P,pid,{"act":action,"revision":revision(state,files,p)})
    if action=="push":
        st["draft"]=result["draft"]
        return "剪映草稿 "+result["draft"]
    import rhythm
    note=rhythm.report(result["timeline"].get("rhythm"))
    return f"素材剪辑预览 {result['timeline']['duration']:.2f} 秒"+(" · "+note if note else "")
