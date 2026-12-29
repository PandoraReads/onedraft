"""Apply a proposed range via the same validated editor as the timeline."""
from pathlib import Path
from uuid import uuid4


def edit(P,pid,op):
    action = op["op"]
    if action=="broll_ai_image":
        raise ValueError("请在素材池确认生成配图，再通过素材轨绑定图片")
    state = P.TE.view(P,pid)
    lane = "motion_shots" if action=="set_layout" else "materials"
    start = op.get("id")
    end = op.get("to") or start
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
    cid = old.get("id") or ("S" if lane=="motion_shots" else "M")+uuid4().hex[:10]
    base = {**span,"id":cid}
    remove = action=="broll_remove" or (action=="set_layout" and op.get("act")=="delete")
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
        else:
            if op.get("pip") or old.get("resume") or old.get("legacy"):
                raise ValueError("请在分镜编辑器中调整接续页面、小窗或旧版动效")
            if old.get("events") and old.get("layout")!=op.get("layout"):
                raise ValueError("此分镜有页内事件，请在动效轨核对后更换版式")
            clip = {**old,**base,"layout":op.get("layout"),"data":op.get("data",old.get("data",{})),
                    "mode":("overlay" if op["overlay"] else "full") if "overlay" in op else old.get("mode","full")}
        request = {"act":"save","clip":clip}
    P.TE.update(P,pid,{**request,"revision":state["revision"],"track":lane})
    return f"{start}–{end} 已{'移除' if remove else '更新'}片段 {cid}，请重新生成预览"
