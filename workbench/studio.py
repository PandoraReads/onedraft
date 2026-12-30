"""Cross-page production requests. Only a user-confirmed plan can create a run."""
from contextvars import ContextVar
from pathlib import Path
import re
import threading
import time
import uuid

import ai
import director
import flows
import pipeline as P
import track_engine as tracks
import track_plan as TP

ACTIVE=ContextVar("production",default=None)
LOCK=threading.RLock()
LABELS={"sources":"核对资料和候选素材","project":"创建独立项目","attach":"绑定原片",
        "draft":"创建草稿","voice":"撰写口播","transcribe":"转写原声","director":"生成导演稿",
        "sound":"准备配音","assets":"筛选与绑定画面","edit":"剪辑与对齐","assembly":"素材编排",
        "bilingual":"翻译字幕","render":"合成预览","check":"核验成片"}
MODEL_TASKS=("intake","voice","own_parse","titles","director_plan","director","director_repair",
             "material_query","motion","material_batch","caption_translate","asset_pick","rework","motion_html")


def pace_request(text):
    rules=(("natural","自然叙事|不.{0,3}(卡点|踩点|踩拍)|保持原节奏"),
           ("auto","智能判断|自动.{0,3}节奏"),("music","音乐驱动|跟随音乐|跟着音乐|按音乐节奏|音乐混剪|踩着音乐"),
           ("strong","强节奏|强卡点|密集卡点|快节奏|卡点转场"),("light","卡点|踩拍|踩点"))
    return next((mode for mode,pattern in rules if re.search(pattern,text)),"auto")


LOCAL_ONLY = re.compile(r"仅本地|只用本地|离线|不联网")


def intent(text):
    if not isinstance(text,str) or not 1<=len(text.strip())<=2000:
        raise ValueError("请填写 1 到 2000 字的制作要求")
    import chapter_policy
    kind=director.choose({"topic":text},{})
    timing=re.sub(r"(?<!\d)(9:16|16:9|1:1|3:4)(?!\d)"," ",text)
    match=re.search(r"\d+(?:\.\d+)?\s*(?:分钟|分|min)(?:\s*\d+\s*秒)?|\d+(?:\.\d+)?\s*(?:秒|s\b)|\d+:\d\d\b",timing)
    duration=chapter_policy.seconds(match[0]) if match else 0
    if match and not 1<=duration<=21600:
        raise ValueError("目标时长应在 1 秒至 6 小时之间")
    mode="tts"
    if re.search(r"口播视频|口播录像|这[个段条份].{0,4}口播|原声精剪|口播精剪",text):
        mode="talking"
    elif re.search(r"讲解录屏|录屏即口播|这[个段条]录屏",text):
        mode="screencast"
    elif re.search(r"本地素材|这批素材|已有素材|素材池|这些视频",text):
        mode="footage"
    return {"text":text.strip(),"mode":mode,"kind":kind,"duration":duration,
            "aspect":"16x9" if re.search(r"横屏|横版|16[:：x]9",text) else "9x16",
            "free":bool(re.search(r"免费|零成本|不付费",text)),
            "policy":"local" if LOCAL_ONLY.search(text) else "subscription",
            "pace":pace_request(text),"beats":pace_request(text) in ("light","strong","music"),
            "bilingual":bool(re.search("双语字幕|中英字幕",text))}


def routes():
    cfg=ai.config()
    def item(key):
        pid=cfg["tasks"].get(key)
        connection=cfg["providers"].get(pid) or {}
        return {"id":pid,"name":connection.get("name") or pid,"model":connection.get("model",""),
                "kind":connection.get("kind","api"),"stamp":tracks._digest(connection)}
    return {k:item(k) for k in MODEL_TASKS if cfg["tasks"].get(k)}


def for_task(task):
    job=ACTIVE.get()
    if job and task!="asset_pick" and task in job["models"]:
        return job.get("text_cli")
    return None


def gate(task,pid,provider):
    job=ACTIVE.get()
    if not job:
        return
    permitted=job["models"].get(task)
    if not permitted or permitted["id"]!=pid or tracks._digest(provider)!=permitted["stamp"]:
        raise ValueError(f"任务 {task} 的连接未授权或已更改，请重新确认制作设置")
    if task=="asset_pick" and not job.get("visual"):
        raise ValueError("本次未授权发送候选帧")


def get_project(pid):
    if not isinstance(pid,str) or not pid:
        raise ValueError("请选择项目")
    tracks._assert_project(P,pid)
    if P.pdir(pid).is_symlink() or not (P.pdir(pid)/"project.json").is_file():
        raise ValueError("找不到项目")
    return P.load(pid)


def text_connections(models):
    return {v["id"]:v for k,v in models.items() if v.get("kind")=="cli" and k!="asset_pick"}


def cli_options(available):
    return [{"id":k,"name":v["name"]} for k,v in available.items()]


def preferences():
    """Reuse accepted production choices, independently for each selectable field."""
    available = text_connections(routes())
    with LOCK:
        jobs = sorted((f for f in list(flows.FL.values()) if f.get("studio")),
                      key=lambda f:(f.get("created",""),f.get("created_ns",0)), reverse=True)
    plans = [f["studio"] for f in jobs if not f["studio"].get("current")
             and not LOCAL_ONLY.search(f["studio"].get("text",""))]
    policy = next((p["policy"] for p in plans if p.get("policy") in ("subscription","local","metered")),
                  "subscription")
    cli = next((p["text_cli"] for p in plans if p.get("policy")=="subscription" and "text_cli" in p), "")
    # Older local narration could be an automatic fallback, not a choice.
    voice = next((p.get("voice") for p in plans if p.get("voice_selectable") or p.get("voice_stamp")), None)
    return {"policy":policy, "text_cli":cli if isinstance(cli,str) and cli in available else "",
            "voice":"local" if voice=="local" else "service", "cli_options":cli_options(available)}


def plan(body):
    req=intent(body.get("text"))
    if body.get("kind")=="auto":
        body={**body,"kind":""}
    pid=body.get("pid") or ""
    cid=body.get("cid") or ""
    project=get_project(pid) if pid else {}
    if cid:
        import writer
        if not isinstance(cid,str) or not re.fullmatch(r"[\w.-]{1,120}",cid) or cid in (".",".."):
            raise ValueError("草稿编号无效")
        root=writer.cdir(cid)
        if root.is_symlink() or not (root/"script.json").is_file():
            raise ValueError("请先完成草稿的导演稿，或在首页直接制作新视频")
        if (root/"script.json").is_symlink():
            raise ValueError("草稿文件路径异常")
        sc=P.jload(root/"script.json",{})
        from draft_integrity import stale
        if stale(sc,writer.get_voice(cid)):
            raise ValueError("口播稿已修改，请先更新导演稿")
        req={**req,"mode":sc.get("record_mode") or "tts","aspect":sc.get("aspect") or req["aspect"],
             "kind":sc.get("video_type") or req["kind"]}
    files=P.raw_files(pid) if pid else []
    mode=body.get("mode") or req["mode"]
    if mode not in ("tts","talking","screencast","footage","current"):
        raise ValueError("不支持的制作模式")
    if mode=="current" and not pid:
        raise ValueError("请选择需要生成预览的项目")
    if mode=="current":
        mode=project.get("mode")
        if mode not in ("footage","tts","talking","screencast"):
            raise ValueError("请在原片重剪页面运行")
        req={**req,"aspect":project["aspect"],"kind":project.get("video_type","general")}
    current=body.get("mode")=="current"
    choices=[n for n in files if Path(n).suffix.lower() in TP.VIDEOS]
    policy=body.get("policy",req["policy"])
    if req["policy"]=="local":
        policy="local"
    if policy not in ("local","subscription","metered"):
        raise ValueError("请选择有效的制作策略")
    models={} if policy=="local" else routes()
    available=text_connections(models)
    override=body.get("text_cli","") if policy=="subscription" else ""
    if not isinstance(override,str) or override and override not in available:
        raise ValueError("本次文字模型须从已分配的本机 CLI 中选择")
    if override:
        models={k:(v if k=="asset_pick" else available[override]) for k,v in models.items()}
    choices_cli=cli_options(available)
    kind=director.options({"video_type":body.get("kind") or req["kind"]})["video_type"]
    if kind=="auto":
        kind=director.choose({"topic":req["text"]},{})
    if current:
        kind=project.get("video_type") or req["kind"]
    import rhythm
    pace=rhythm.setting(project if current else {"pace":req["pace"] if body.get("pace","")=="" else body["pace"]})
    import music_director as md
    auto_music=not current and bool(md.wants({"pace":pace,"kind":kind},req["text"]))
    return {**req,"pace":pace,"auto_music":auto_music,"beats":pace in ("light","strong","music"),
            "kind":kind,"mode":mode,"pid":pid,"cid":cid,"current":current,
            "policy":policy,"choices":choices,"default":project.get("aroll") or (choices[0] if len(choices)==1 else ""),
            "text_cli":override,"cli_options":choices_cli,"models":models,"model_stamp":tracks._digest(models)}


def steps(r):
    if r["current"]:
        return (["render","check"] if r["mode"]=="footage" else ["edit","render","check"])
    if r["mode"]=="footage":
        return ["project","attach","assembly","render","check"]
    recording=r["mode"]!="tts"
    return (["project"]+(["attach","transcribe"] if recording else [])
            +([] if r["cid"] else ["sources","draft","voice","director"])
            +([] if recording else ["sound"])+["assets","edit"]
            +(["bilingual"] if r["bilingual"] else [])+["render","check"])


def start(body):
    r=plan(body)
    if body.get("confirmed") is not True or r["model_stamp"]!=body.get("model_stamp"):
        raise ValueError("请核对本轮模型连接并确认执行")
    if r["policy"]=="metered" and body.get("allow_cost") is not True:
        raise ValueError("需要单独授权本轮按量模型")
    if r["policy"]=="subscription":
        r={**r,"models":{k:v for k,v in r["models"].items() if v["kind"]=="cli"}}
    if r["policy"]!="local" and not (r["current"] or r["cid"]):
        required=["director_plan","director"]
        if r["mode"]!="footage":
            required+=["material_query"]
        if r["mode"]=="tts":
            required+=["voice"]
        if r["bilingual"]:
            required+=["caption_translate"]
        if not all(k in r["models"] for k in required):
            labels={"director_plan":"分镜规划","director":"导演稿","voice":"口播稿","material_query":"素材检索词","caption_translate":"字幕翻译"}
            missing="、".join(labels[k] for k in required if k not in r["models"])
            raise ValueError(missing+"缺少已授权的模型。请选择本次文字模型，或切换到本地模式")
    source=body.get("source","")
    if not r["current"] and r["mode"] in ("talking","screencast") and source not in r["choices"]:
        raise ValueError("请选择一条实际原片，或添加视频附件")
    if source and (not isinstance(source,str) or source not in r["choices"]):
        raise ValueError("所选文件不在当前素材池")
    if r["mode"]=="footage" and not r["pid"]:
        raise ValueError("请从项目素材池选择素材或添加附件")
    if r["cid"] and (r["current"] or r["mode"]=="footage"):
        raise ValueError("请使用草稿对应的制作模式")
    if r["current"] and P.status(r["pid"])["running"]:
        raise ValueError("该项目正在剪辑")
    if body.get("visual") and "asset_pick" not in r["models"]:
        raise ValueError("未授权看帧模型")
    if not isinstance(body.get("script",""),str):
        raise ValueError("原稿必须为文字")
    if r["policy"]=="local" and r["bilingual"] and not r["current"]:
        raise ValueError("翻译字幕需要授权文字模型")
    if r["policy"]=="local" and r["mode"]=="tts" and not (r["current"] or r["cid"] or body.get("script","").strip()):
        raise ValueError("本地模式请提供原稿或在有导演稿的草稿页制作")
    if not isinstance(body.get("script",""),str) or len(body.get("script",""))>16000:
        raise ValueError("原稿过长")
    import voice_source
    offer=voice_source.offer(r)
    voice=body.get("voice",offer["voice_default"])
    if voice!="local" and (voice!=offer["voice_default"] or body.get("voice_confirm") is not True):
        raise ValueError("请单独确认当前配音服务")
    r={**r,"source":source,"voice":voice,"voice_selectable":bool(offer["voice_stamp"]),"visual":body.get("visual") is True,"script":body.get("script","")}
    if voice!="local":
        if not offer["voice_stamp"] or body.get("voice_stamp")!=offer["voice_stamp"]:
            raise ValueError("配音设置已变，请重新核对本次方案")
        r={**r,"voice_stamp":offer["voice_stamp"]}
    elif offer.get("voice_reason"):
        r={**r,"voice_reason":offer["voice_reason"]}
    with LOCK:
        prev=next((v for v in list(flows.FL.values()) if v.get("studio")==r and v["status"]=="running"),None)
        if prev:
            return view(prev)
        if r["current"] and any(x.get("pid")==r["pid"] and x["status"]=="running" for x in list(flows.FL.values())):
            raise ValueError("该项目已有运行中的制作任务")
        fid="studio-"+uuid.uuid4().hex
        text=r["text"]
        f={"id":fid,"title":text[:40],"action":"topic","intent":"topic","name":"制作视频","studio":r,
           "created":flows.now(),"created_ns":time.time_ns(),"updated":flows.now(),"status":"running","warn":[],"pid":r["pid"] if r["current"] else "",
           "cid":r["cid"],"bid":"","input":{"text":text,"rest":text,"record_mode":r["mode"],"aspect":r["aspect"],
           "links":[],"video_type":r["kind"],"duration":str(r["duration"] or "auto")},
           "plan":{"topic":text[:40],"content_req":text,"visual_req":text,"record_mode":r["mode"]},
           "steps":[{"key":k,"name":LABELS[k],"status":"todo","msg":""} for k in steps(r)]}
        flows.FL[fid]=f
        flows._save(f)
        flows._kick(f)
        return view(f)


def view(f):
    row=flows.public(f)
    current=next((s for s in row["steps"] if s["status"]=="run"),{})
    stage=""
    if row["pid"] and current:
        st=P.status(row["pid"])
        stage=next((x["name"] for x in st["stages"].values() if x["state"]=="running"),"")
    stale=False
    if row.get("report") and row.get("status")=="done":
        import production
        try:
            stale=production.identity(f)!=row["report"].get("version")
        except (OSError,ValueError,KeyError,TypeError):
            stale=True
    return {"stale":stale,**{k:row.get(k) for k in ("id","pid","cid","status","title","steps","warn","report","updated","sources","end_requested")},
            "step":stage or current.get("name",""),"pausing":bool(f.get("_cancel") and row["status"]=="running"),
            "cost":f["studio"]["policy"]=="metered" or f["studio"].get("voice")!="local","mode":row["studio"]["mode"]}


def handle(body):
    if not isinstance(body,dict):
        raise ValueError("请检查任务参数")
    act=body.get("act")
    if act=="preferences":
        return preferences()
    if act=="plan":
        import voice_source
        r=plan(body)
        return {**r,**voice_source.offer(r),"models":{k:{a:b for a,b in v.items() if a!="stamp"} for k,v in r["models"].items()},
                "steps":[LABELS[k] for k in steps(r)]}
    if act=="start":
        return start(body)
    if act=="list":
        recent=sorted((f for f in list(flows.FL.values()) if f.get("studio") and not f.get("hidden")),
                      key=lambda f:(f["status"]=="running",f["updated"]),reverse=True)
        return {"tasks":[view(f) for f in recent[:15]]}
    with LOCK:
        fid=body.get("id")
        if not isinstance(fid,str) or not flows.FL.get(fid,{}).get("studio"):
            raise ValueError("任务不存在")
        f=flows.get(fid)
        if act in ("pause","stop") and (f.get("end_requested") or f["status"]=="done"):
            raise ValueError("该任务已经结束")
        if act=="retry":
            if f["status"]=="done":
                raise ValueError("任务已交付")
            if (f["studio"]["policy"]=="metered" or f["studio"].get("voice")!="local") and body.get("allow_cost") is not True:
                raise ValueError("请再次确认本次付费重试")
            import production
            production.prepare_retry(f)
            flows.retry(fid,production=True)
        elif act in ("pause","stop"):
            flows.cancel(fid)
            if act=="stop":
                f["end_requested"]=True
                flows._save(f)
        elif act=="hide":
            flows.hide(fid)
        elif act!="status":
            raise ValueError("无效任务操作")
        return view(f)


def perform(f,job,stage):
    import production
    token=ACTIVE.set(f["studio"])
    try:
        return production.run(f,job,stage)
    finally:
        ACTIVE.reset(token)
