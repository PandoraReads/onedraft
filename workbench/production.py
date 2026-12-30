"""Execute confirmed studio plans through the same draft and edit services as the UI."""
import filecmp
from pathlib import Path
import re
import shutil

import assembly
import cut_index as bank
import delivery_guard as guard
import flows
import pipeline as P
import preview_check
import source_book
import track_engine as tracks
import track_plan as TP
import writer as W


def stages(pid,keys):
    if not P.run(pid,keys):
        raise ValueError("该项目正在剪辑，请等上一轮结束")
    P._running[pid].join()
    states=P.status(pid)["stages"]
    for key in keys:
        row=states[key]
        if row["state"]!="done" and not (row["state"]=="skipped" and key in ("layouts","broll","align")):
            raise ValueError(row["name"]+"未完成 "+row.get("msg",""))
    msg=states[keys[-1]].get("msg","")
    if "timeline" in keys:
        import rhythm
        note=rhythm.report((P.jload(P.W(pid)/"timeline.json",{}) or {}).get("rhythm"))
        if note:
            msg+=" · "+note
    return {"msg":msg,**({"warn":"部分声音未合成，请核对项目中的本地声音文件"} if "跳过" in msg and "混音" in msg else {})}


def attach(pid,r):
    names=[r["source"]] if r["source"] else [n for n in P.raw_files(r["pid"])
        if Path(n).suffix.lower() in TP.IMAGES|TP.VIDEOS]
    if not names:
        raise ValueError("没有可用的图片或视频")
    import music_director as md
    music=[]
    if r["mode"]=="footage" and md.wants(r,r["text"]):
        music=[n for n in P.raw_files(r["pid"]) if Path(n).suffix.lower() in (".mp3",".wav",".m4a",".aac",".flac",".ogg")
               and md.MUSIC_NAME.search(n)]
        names=[*names,*music[:6]]
    for name in names:
        src=bank.raw(P,r["pid"],name)
        dst=P.pdir(pid)/"raw"/name
        if dst.is_symlink() or dst.exists() and not filecmp.cmp(src,dst,shallow=False):
            raise ValueError("同名文件已变更，保留原文件")
        if not dst.exists():
            with guard.output(dst,exclusive=True) as temp:
                shutil.copyfile(src,temp)
    if r["mode"]=="footage" and md.wants(r,r["text"]) and not music:
        # Only the user's uploaded soundtracks may be copied into another project.
        chosen=md.pick_library(r["text"],r.get("kind"),r.get("duration",0),custom_only=True)
        if chosen:
            src=md.resolve(chosen[0])
            dst=P.pdir(pid)/"raw"/("bgm-"+src.name)
            if src.is_file() and not src.is_symlink() and not dst.exists() and not dst.is_symlink():
                with guard.output(dst,exclusive=True) as temp:
                    shutil.copyfile(src,temp)
    if r["mode"]!="footage":
        P.save(pid,{**P.load(pid),"aroll":names[0]})
    return {"msg":f"已导入 {len(names)} 个文件"}


def narration(f,job):
    r=f["studio"]
    if r["mode"]=="tts" and r["policy"]!="local":
        return flows.s_voice(f,job)
    if r["mode"]=="tts":
        texts=re.split(r"(?<=[。！？!?；])|\n+",r["script"])
    else:
        transcript=P.jload(P.W(f["pid"])/"transcript.json")
        texts=[s.get("text_punct") or s.get("text") or "" for s in transcript["segments"]]
    lines=[{"id":f"L{i+1}","text":t.strip(),"role":"point","keywords":[]} for i,t in enumerate(texts) if t.strip()]
    if not lines:
        raise ValueError("缺少有效口播内容")
    W.wj(W.voice_path(f["cid"]),{"id":f["cid"],"topic":f["title"],"aspect":r["aspect"],
        "record_mode":r["mode"],"mode":"own","lines":lines,"chapters":[],"video_type":r["kind"],
        "packaging_preset":P.load(f["pid"])["packaging"],"confirmed_at":flows.now()})
    return {"msg":f"保留原稿 {len(lines)} 句"}


def local_board(v):
    lines=v["lines"]
    def board(part):
        return {"id":"page_"+part[0]["id"],"from":part[0]["id"],"to":part[-1]["id"],
                "layout":"lesson-board","data":{"title":v["topic"][:18],
                "items":[{"text":l["text"][:20],"sub":l["text"][20:72]} for l in part]},
                "mode":"full","events":[{"at":l["id"],"index":i+1,"action":"reveal"} for i,l in enumerate(part)]}
    shots=[board(lines[i:i+4]) for i in range(0,len(lines),4)] if v["record_mode"]=="tts" else []
    return TP.director_doc({**v,"track_version":2,"motion_shots":shots})


def sound(f,doc):
    r=f["studio"]
    if r["voice"]=="local":
        return {"msg":r.get("voice_reason") or "转写前使用本机朗读"}
    return {"msg":"转写前按本轮授权合成配音"}


def assets(f,doc):
    pid,r=f["pid"],f["studio"]
    p=P.load(pid)
    path=P.pdir(pid)/"script.json"
    if path.exists():
        if p.get("from_flow")==f["id"] and p.get("from_draft")==f["cid"] and p.get("script")=="script.json":
            return {"msg":"已保留当前项目的导演稿和修改"}
        raise ValueError("项目已有导演稿，未覆盖。请从项目继续制作")
    base=TP.director_doc({**doc,"record_mode":r["mode"],"aspect":r["aspect"],"video_type":r["kind"]})
    TP.check_director(base,tracks.catalog(P))
    resolved=source_book.bind(f,base)
    TP.check_director(resolved,tracks.catalog(P))
    tracks.store_script(P,pid,path,resolved)
    import director
    pack=director.pack_id(doc["packaging_preset"]) if doc.get("packaging_preset") else p["packaging"]
    P.save(pid,{**p,"script":"script.json","from_draft":f["cid"],"packaging":pack,
                "script_src":f"scripts/{f['cid']}/script.json"})
    return {"msg":f"{len(resolved['materials'])} 个素材片段，{len(resolved['motion_shots'])} 个动效镜头"}


def assemble(f):
    import music_director as md
    pid,r=f["pid"],f["studio"]
    md_wants=md.wants(r,r["text"])
    with assembly.exclusive(P,pid):
        for name in P.raw_files(pid):
            bank.store(P,pid,bank.index(P,pid,name))
        state=assembly.read(P,pid)
        if state["version"]:
            raise ValueError("已有编辑记录，请在项目中继续")
        files=bank.view(P,pid)
        action="local" if r["policy"]=="local" else "story"
        settings={"act":action,"target":r["duration"],"brief":r["text"]}
        result=assembly.propose(P,pid,P.load(pid),files,state["plan"],settings)
        if action=="story":
            result2=assembly.propose(P,pid,P.load(pid),files,result["proposal"],{**settings,"act":"arrange"})
            result={**result2,"gaps":result["gaps"]+result2["gaps"]}
        assembly.commit(P,pid,state,result["proposal"],"save")
        if md_wants and not any(s.get("role")=="music" for s in result["proposal"].get("sounds",[])):
            f["warn"]=[*f["warn"],"未匹配到配乐，请在素材池添加标有 BGM 或配乐的音频，或在素材库上传背景音乐"]
        f["warn"]=[*f["warn"],*result["gaps"]]
    return {"msg":"素材剪辑方案已写入时间线"}


def identity(f):
    pid=f["pid"]
    if f["studio"]["mode"]=="footage":
        folder=P.W(pid)/"footage"
        receipt=P.jload(folder/"ready.json",{}) or {}
        token=assembly.revision(assembly.read(P,pid),bank.view(P,pid),P.load(pid))
        if receipt.get("revision")!=token or receipt.get("hash")!=tracks._digest(P.jload(folder/"timeline.json")):
            raise ValueError("素材剪辑已变，请重新生成预览")
    else:
        folder=P.W(pid)
        timeline=P.jload(folder/"timeline.json")
        guard.check_preview(P,pid,timeline)
        token=timeline["input_revision"]
    return tracks._digest([token,guard.stamp(folder/"preview.mp4")])


def prepare_retry(f):
    if f.get("end_requested") or f["status"] in ("done","running"):
        raise ValueError("该任务无法重试")
    if f.get("pid") and P.status(f["pid"])["running"]:
        raise ValueError("请等待项目中的剪辑结束")
    if any(s["key"]=="check" and s["status"]=="err" for s in f["steps"]):
        f["steps"]=[{**s,"status":"todo","msg":""} if s["key"]=="render" else s for s in f["steps"]]


def verify(f):
    pid,r=f["pid"],f["studio"]
    version=identity(f)
    folder=P.W(pid)
    extra=[]
    if r["mode"]=="footage":
        folder=folder/"footage"
        extra.extend((P.jload(folder/"ready.json",{}) or {}).get("warnings",[]))
    else:
        import director_review
        p=P.load(pid)
        tl=P.jload(folder/"timeline.json")
        if "cap" not in p.get("track_mutes",[]):
            caps=P.jload(folder/"captions.json",{}) or {}
            speech=P.jload(folder/"transcript_cut.json",{}) or {}
            extra.extend(preview_check.caption_gaps(caps.get("captions",[]),speech.get("segments",[])))
        doc=P._script(pid,p) or {}
        if doc.get("lines"):
            align={x["id"]:x for x in P.jload(folder/"align.json",[]) or []}
            extra.extend(director_review.audit(doc,align,tl))
        info=tl.get("rhythm") or {}
        if info.get("requested") in ("strong","music") and info.get("basis")!="配乐强拍":
            extra.append("未检测到可靠配乐强拍，"+("参考口播停顿" if info.get("beats") else "保留原节奏"))
        if tl.get("transitions") or tl.get("stickers") or tl.get("effects"):
            extra.append("支持的转场为近似预览，其他转场、人物特效和贴纸请在剪映中核对")
    card=tl.get("outro") if r["mode"]!="footage" else None
    report={**preview_check.inspect(folder/"preview.mp4",r["duration"],card),"version":version}
    if identity(f)!=version:
        raise ValueError("验收期间项目已修改，请重新生成预览")
    report={**report,"warnings":list(dict.fromkeys([*extra,*report["warnings"]]))}
    f["report"]=report
    f["warn"]=[*f["warn"],*report["warnings"]]
    return {"msg":f"预览 {report['duration']:.1f} 秒，{len(f['warn'])} 条待核对"}


def run(f,job,stage):
    pid,r=f["pid"],f["studio"]
    if stage=="project":
        if not pid:
            prior=next((p.parent.name for p in P.PROJECTS.glob("*/project.json")
                        if not p.is_symlink() and (P.jload(p,{}) or {}).get("from_flow")==f["id"]),None)
            if prior:
                f["pid"]=prior
                return {"msg":prior}
            pid=P.create(f["title"],r["aspect"],mode=r["mode"],video_type=r["kind"])
            f["pid"]=pid
            pace=r.get("pace","light" if r.get("beats") else "natural")
            import music_director as md
            p={**P.load(pid),"from_flow":f["id"],"pace":pace,"beat_cut":pace!="natural"}
            job["progress"]="本地分析配乐与镜头节奏"
            P.save(pid,md.studio_project(p,r))
        return {"msg":pid}
    if stage=="attach":
        return attach(pid,r)
    if stage=="transcribe":
        return stages(pid,["transcribe"])
    if stage=="sources":
        return source_book.prepare(f,job)
    if stage=="draft":
        if f.get("cid"):
            return {"msg":f["cid"]}
        return flows.s_draft(f,job)
    if stage=="voice":
        return narration(f,job)
    if stage=="director":
        if r["policy"]!="local":
            return flows.s_director(f,job)
        doc=local_board(W.get_voice(f["cid"]))
        TP.check_director(doc,tracks.catalog(P))
        W.wj(W.cdir(f["cid"])/"script.json",doc)
        return {"msg":"本地编排，保留原文"}
    if stage in ("sound","assets"):
        doc=W.jl(W.cdir(f["cid"])/"script.json",{})
        if not doc.get("lines"):
            raise ValueError("缺少导演稿，请先完成导演稿")
        return sound(f,doc) if stage=="sound" else assets(f,doc)
    if stage=="assembly":
        return assemble(f)
    if stage=="edit":
        pre=["transcribe"] if r["current"] or r["mode"]=="tts" else []
        result=stages(pid,pre+["roughcut","captions","align"])
        note=P.load(pid).get("voice_note") if r["mode"]=="tts" else ""
        return {**result,"warn":note} if note and ("失败" in note or "未配置" in note) else result
    if stage=="bilingual":
        P.captions_bilingual_act(pid,{"act":"translate","enabled":True,"lang":"English"})
        return {"msg":"已翻译字幕"}
    if stage=="render":
        return stages(pid,["preview"] if r["mode"]=="footage" else ["layouts","broll","timeline","preview"])
    if stage=="check":
        return verify(f)
    raise ValueError("未知制作步骤")
