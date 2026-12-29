"""Compile linked motion shots against a clock that only runs while the page is visible."""
from collections import defaultdict
import math

from track_motion import BOARDS, decoded, payload, seconds, trigger


def source(clip, pages):
    ref = clip.get("resume")
    if "resume" not in clip:
        return clip
    parent = pages.get(ref) if isinstance(ref, str) else None
    if not parent or parent.get("resume") or parent is clip or parent.get("legacy"):
        raise ValueError("接续前页必须选择有效的首镜头")
    if clip.get("layout") != parent.get("layout") or clip.get("legacy"):
        raise ValueError("接续镜头必须与首镜头使用同一版式")
    if clip.get("data", {}) != {} or clip.get("style"):
        raise ValueError("请在首镜头修改整页内容和风格，接续镜头省略 data 和 style")
    return {**clip, "data":parent.get("data", {}), "style":parent.get("style", "")}


def pages_by_id(doc):
    return {c["id"]:c for c in doc.get("motion_shots", [])}


def groups(doc):
    order = {row["id"]:i for i,row in enumerate(doc["lines"])}
    chains = defaultdict(list)
    for c in doc.get("motion_shots", []):
        chains[c.get("resume") or c["id"]].append(c)
    return [sorted(rows, key=lambda row:order[row["from"]]) for rows in chains.values()]


def check_data(name, data):
    if name not in BOARDS:
        return
    items = decoded(data.get("items"))
    limit = 5 if name=="transfer-board" else 7
    if not isinstance(items,list) or not 1 <= len(items) <= limit:
        raise ValueError(f"{name} 需要 1 到 {limit} 个条目")
    def text(value, limit, required=False):
        if not isinstance(value,str) or len(value)>limit or (required and not value.strip()):
            raise ValueError(f"{name} 请填写有效文字，最多 {limit} 字")
    text(data.get("title",""),48)
    if name=="transfer-board":
        text(data.get("object",""),18,True)
    if name=="evidence-focus":
        text(data.get("unit",""),8)
    for item in items:
        if not isinstance(item,dict):
            raise ValueError("每个条目需要文字和说明")
        text(item.get("text",""),24,True)
        text(item.get("sub",""),100)
        if name=="evidence-focus":
            value=item.get("value")
            if type(value) not in (int,float) or not 0 <= value <= 1e12 or not math.isfinite(value):
                raise ValueError("对照数据请填写非负数值")


def check_links(doc, catalog):
    order = {row["id"]:i for i,row in enumerate(doc["lines"])}
    for chain in groups(doc):
        first = chain[0]
        if first.get("resume"):
            raise ValueError("接续镜头必须晚于首镜头")
        if len(chain)==1:
            continue
        caps = catalog[first["layout"]].get("capabilities") or {}
        if not caps.get("resume"):
            raise ValueError("这个版式不能跨镜头接续")
        for left,right in zip(chain,chain[1:]):
            if order[left["to"]] >= order[right["from"]]:
                raise ValueError("同页接续镜头不能重叠")
        events = [e for c in chain for e in c.get("events", [])]
        if any(e["action"]=="reveal" for e in events) and not any(
                e["action"]=="reveal" for e in first.get("events", [])):
            raise ValueError("逐项出现须从首镜头开始，否则请沿用整页或仅添加聚焦")
        check_sequence(events)


def check_sequence(events):
    if not any(e["action"]=="reveal" for e in events):
        return
    shown=0
    for event in events:
        if event["action"]=="reveal":
            if event["index"]<=shown:
                raise ValueError("同一页的逐项展示序号须递增，回看请使用聚焦")
            shown=event["index"]
        elif event["action"]=="focus" and event["index"]>shown:
            raise ValueError("只能强调已经出现的条目")


def page_payloads(doc, aligned, tokens, canvas):
    results={}
    for chain in groups(doc):
        first=chain[0]
        if first.get("legacy"):
            continue
        if len(chain)==1 and first["layout"] not in BOARDS:
            results[first["id"]]=payload(first,aligned,tokens,canvas)
            continue
        clock=0
        ranges={}
        cues=[]
        for shot in chain:
            start,end=seconds(shot,aligned)
            duration=round(end-start,3)
            ranges[shot["id"]]=(clock,duration)
            cues.extend((round(clock+trigger(e,aligned,tokens)-start,3),e) for e in shot.get("events",[]))
            clock=round(clock+duration,3)
        ordered=sorted(cues,key=lambda pair:pair[0])
        check_sequence([e for _,e in ordered])
        common=payload(first,aligned,tokens,canvas,sequence=ordered,span=clock)
        for shot in chain:
            start,duration=ranges[shot["id"]]
            compact=shot["layout"]=="lesson-board" and shot.get("mode")=="overlay"
            results[shot["id"]]={**common,"_page_start":start,"_page_seconds":clock,
                "_shot_seconds":duration,"_rail":compact,"_corner":shot.get("corner","tl")}
    return results
