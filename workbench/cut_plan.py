"""Material-first cut contract. All visual boundaries are cumulative 30 fps frame positions."""
import math
import re
from track_plan import validate
from page_state import page_payloads

LOCKS=("video","audio","order","motion")
ROLES=("ambient","voice","music","effect")
COMMON={"id","source","in","out","volume","note"}
PICTURE=COMMON|{"speed","basis","locks","caption","voice","lines","transition"}
SOUND=COMMON|{"role","anchor","offset"}


def number(value,lo,hi):
    if type(value) not in (int,float) or not lo<=value<=hi or not math.isfinite(value):
        raise ValueError(f"数值应在 {lo} 至 {hi} 之间")
    return value


def text(value,limit=400):
    if not isinstance(value,str) or len(value)>limit or "\0" in value:
        raise ValueError(f"文字过长或格式无效，最多 {limit} 字")
    return value


def key(item):
    k=item.get("id") if isinstance(item,dict) else ""
    if not isinstance(k,str) or not re.fullmatch(r"[\w-]{1,64}",k):
        raise ValueError("请使用有效的片段编号")
    return k


def bounds(item,files,sound=False):
    if set(item)-(SOUND if sound else PICTURE):
        raise ValueError("片段含未知参数")
    src=files.get(text(item.get("source")))
    if not src or (sound and not src["audio"]) or (not sound and src["kind"]=="audio"):
        raise ValueError("请先分析素材，画面需要图片或视频，声音需要有效音轨")
    number(item.get("volume",1),0,2)
    number(item.get("in"),0,src["duration"])
    number(item.get("out"),item["in"]+.032,src["duration"])
    if src["kind"]=="image" and item["in"]!=0:
        raise ValueError("图片起点应为 0")
    text(item.get("note",""))
    return item["out"]-item["in"]


def span(rows,shot):
    ids=[c["id"] for c in rows]
    return ids[ids.index(shot["from"]):ids.index(shot["to"])+1]


def protected(doc,cid,kind):
    rows=doc["clips"]
    row=next((v for v in rows if v["id"]==cid),None)
    if not row:
        return None
    if kind=="video":
        return [row["source"],row["in"],row["out"],row.get("speed",1),row.get("basis","scene"),row.get("caption","")]
    if kind=="order":
        return rows.index(row)
    if kind=="audio":
        sounds=[s for s in doc.get("sounds",[]) if s["anchor"]==cid]
        return [row.get("volume",1),row.get("source"),row.get("in"),row.get("out"),row.get("speed",1),sounds]
    pages=doc.get("motions",[])
    groups={s.get("resume") or s["id"] for s in pages if cid in span(rows,s)}
    return [(s,[protected(doc,k,"video") for k in span(rows,s)]) for s in pages
            if (s.get("resume") or s["id"]) in groups]


def protect(old,new):
    for item in old["clips"]:
        for field in item.get("locks",[]):
            cid=item["id"]
            if protected(old,cid,field)!=protected(new,cid,field):
                raise ValueError(f"{cid} 的画面、顺序、声音或动效已锁定，请先单独解锁")


def motions(rows,shots,catalog,canvas,words):
    if not shots:
        return {}
    times={r["id"]:{"start":r["start"],"span_end":r["end"]} for r in rows}
    def event(e):
        if not isinstance(e,dict) or e.get("at") not in times:
            raise ValueError("动效触发点需要有效片段")
        t=times[e["at"]]
        offset=number(e.get("offset",0),0,t["span_end"]-t["start"]-.001)
        if offset and e.get("word"):
            raise ValueError("触发词与片内秒数请选择其一")
        return {k:v for k,v in e.items() if k!="offset"}
    def clean(shot):
        if not isinstance(shot,dict) or shot.get("target") or shot.get("legacy") or not isinstance(shot.get("events",[]),list):
            raise ValueError("动效应直接关联画面区间")
        return {**shot,"events":[event(e) for e in shot.get("events",[])]}
    view={"lines":[{"id":k} for k in times],"motion_shots":[clean(s) for s in shots]}
    validate(view,catalog)
    return page_payloads({**view,"motion_shots":shots},times,words,canvas)


def remap(sounds,files):
    def mapped(s):
        for word in files[s["source"]].get("words",[]):
            if s["in"]<=word["start"]<s["out"]:
                t=s["start"]+(word["start"]-s["in"])/s.get("speed",1)
                if t<s["end"]:
                    yield {"t":word["t"],"start":round(t,4),"owner":s["id"],
                           "segment":word.get("segment"),"until":s["end"]}
    return sorted((w for s in sounds if s["volume"]>0 for w in mapped(s)),key=lambda w:w["start"])


def schedule(doc,files,catalog,canvas=(1920,1080)):
    if not isinstance(doc,dict) or set(doc)-{"clips","sounds","motions"} or "clips" not in doc:
        raise ValueError("请提供剪辑片段")
    if any(not isinstance(v,list) or len(v)>1000 for v in doc.values()):
        raise ValueError("单轨最多 1000 个片段")
    ids=[key(c) for group in doc.values() for c in group]
    if len(set(ids))!=len(ids):
        raise ValueError("片段编号不能重复")
    rows=[]
    frame=0
    for c in doc["clips"]:
        length=bounds(c,files)
        speed=number(c.get("speed",1),.25,5)
        locks=c.get("locks",[])
        if not isinstance(locks,list) or any(k not in LOCKS for k in locks):
            raise ValueError("未知锁定项")
        if c.get("basis","scene") not in ("scene","voice","screen"):
            raise ValueError("未知剪辑依据")
        text(c.get("caption",""),120)
        text(c.get("voice",""))
        if c.get("transition"):
            from edit_accents import TRANSITIONS
            if c["transition"] not in TRANSITIONS:
                raise ValueError("请选择工作台支持的转场")
        lines=c.get("lines",[])
        if not isinstance(lines,list) or not all(isinstance(i,str) and len(i)<80 for i in lines):
            raise ValueError("关联原稿句子无效")
        nf=round(length*30/speed)
        if nf<1:
            raise ValueError("片段不足一帧")
        rows.append({**c,"start":round(frame/30,6),"end":round((frame+nf)/30,6),
                     "volume":c.get("volume",1) if files[c["source"]]["audio"] else 0,
                     "speed":length*30/nf})
        frame+=nf
    total=round(frame/30,6)
    by_id={c["id"]:c for c in rows}
    def place(s):
        length=bounds(s,files,True)
        host=by_id.get(text(s.get("anchor")))
        if not host or s.get("role") not in ROLES:
            raise ValueError("请选择声音类型与关联画面")
        start=round(host["start"]+number(s.get("offset",0),-total,total),6)
        if start<0 or start+length>total+.017:
            raise ValueError("声音超出成片，请调整入出点或偏移")
        return {**s,"start":start,"end":min(total,round(start+length,6)),"volume":s.get("volume",1)}
    sounds=[place(s) for s in doc.get("sounds",[])]
    words=remap([*rows,*(s for s in sounds if s["role"]=="voice")],files)
    shots=doc.get("motions",[])
    payloads=motions(rows,shots,catalog,canvas,words)
    warnings=[]
    for shot in shots:
        for event in shot.get("events",[]):
            word=event.get("word","").strip()
            if not word:
                continue
            clip=by_id[event["at"]]
            actual="".join(w["t"] for w in words if clip["start"]<=w["start"]<clip["end"])
            needle=re.sub(r"[\W_]","",word).lower()
            if not needle or needle not in re.sub(r"[\W_]","",actual).lower():
                warnings.append(f"{clip['start']:.2f} 秒的片段没有匹配到「{word}」，暂从片段开头触发。可转写原声或指定片内秒数。")
    return {"clips":rows,"sounds":sounds,"duration":total,"words":words,"warnings":warnings,"payloads":payloads}
