"""Apply a proposed range via the same validated editor as the timeline."""
from pathlib import Path
from uuid import uuid4


def edit(P,pid,op):
    action = op["op"]
    if action=="broll_ai_image":
        raise ValueError("请在素材池确认生成配图，再通过素材轨绑定图片")
    state = P.TE.view(P,pid)
    lane = {"set_layout":"motion_shots","set_presenter":"aroll_shots","set_screen":"screen_shots"}.get(action,"materials")
    existing=next((c for c in state[lane] if c["id"]==op.get("clip_id")),{})
    start = op.get("id") or existing.get("from")
    end = op.get("to") or existing.get("to") or start
    span = {"from":start,"to":end}
    ids = set(P.TP.extent(state,span))
    candidates = [c for c in state[lane] if ids.intersection(P.TP.extent(state,c))]
    if op.get("clip_id"):
        candidates = [c for c in candidates if c["id"]==op["clip_id"]]
        if not candidates:
            raise ValueError("所选片段已变化，请重新选择")
    if len(candidates)>1 or any(c["from"]!=start or c["to"]!=end for c in candidates):
        raise ValueError("所选句子与已有片段交叠，请指定片段编号及完整起止句")
    old = candidates[0] if candidates else {}
    prefix={"motion_shots":"S","aroll_shots":"A","screen_shots":"R","materials":"M"}[lane]
    cid = old.get("id") or prefix+uuid4().hex[:10]
    base = {**span,"id":cid}
    remove = action=="broll_remove" or op.get("act") in ("delete","remove")
    if remove:
        if not old:
            raise ValueError("所选范围没有对应片段")
        request = {"act":"delete","id":cid}
    else:
        if action=="broll_local":
            name = str(op.get("file") or "").strip()
            if not name:
                raise ValueError("请指定本地素材")
            clip = {**base,"source":name,"type":"image" if Path(name).suffix.lower() in P.TP.IMAGES else "video"}
        elif action=="broll_add":
            text = " ".join(l["text"] for l in state["lines"] if l["id"] in ids)
            clip = {**base,"query":op.get("query") or text,"type":"video"}
        elif action in ("set_presenter","set_screen"):
            keys = {"source","offset","fit"} | ({"corner","mode"} if action=="set_presenter" else {"need"})
            clip = {**old,**base,**{k:v for k,v in op.items() if k in keys}}
            if action=="set_presenter":
                clip = {**clip,"mode":clip.get("mode","pip")}
                if not clip.get("corner") or clip["mode"]!="pip":
                    clip = {k:v for k,v in clip.items() if k!="corner"}
            if not clip.get("source"):
                clip = {k:v for k,v in clip.items() if k not in ("source","offset")}
        else:
            if old.get("legacy") or op.get("pip"):
                raise ValueError("请使用独立分镜和出镜轨道，分开调整版式与小窗")
            layout=op.get("layout",old.get("layout"))
            changed=bool(old and layout!=old.get("layout"))
            if changed and old.get("events") and "events" not in op:
                raise ValueError("此分镜有页内事件，更换版式时请同时指定新事件")
            mode=op.get("mode",("overlay" if op["overlay"] else "full") if "overlay" in op else old.get("mode","full"))
            values={k:v for k,v in op.items() if k in ("style","target","layer","events","corner","resume")}
            clip={**old,**base,**values,"mode":mode}
            if not clip.get("resume") or "layout" in op or "data" in op:
                data={} if changed else old.get("data",{})
                clip={**clip,"layout":layout,"data":{**data,**op.get("data",{})}}
            omit={k for k in ("style","resume","target","corner") if not clip.get(k)}
            if mode=="full":
                omit |= {"target","corner"}
            clip={k:v for k,v in clip.items() if k not in omit}
        request = {"act":"save","clip":clip}
    P.TE.update(P,pid,{**request,"revision":state["revision"],"track":lane})
    return f"{start}–{end} 已{'移除' if remove else '更新'}片段 {cid}，请重新生成预览"
