"""Independent ranges anchored to confirmed narration IDs. No project I/O here."""
import math
import re
from pathlib import Path

from shot_plan import layout_runs
import page_state as pages
from track_motion import STEPS, capabilities, markers, decoded

LANES = ("materials", "screen_shots", "aroll_shots", "motion_shots")
IMAGES = {".jpg", ".jpeg", ".png", ".webp"}
VIDEOS = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
# 已保存的动效分镜仍可读取这些旧值，渲染时沿用项目主题。
RETIRED_STYLES = frozenset({"art-deco", "cobalt-panel", "ruled-margin"})
SAFE = re.compile(r"[\w-]{1,80}")
BASE = {"from", "to", "id"}
FIELDS = {
    "materials": {"camera","source", "type", "query", "alt", "zh", "fit", "offset", "legacy"},
    "screen_shots": {"camera","source", "need", "offset", "fit"},
    "aroll_shots": {"source", "mode", "corner", "offset", "fit"},
    "motion_shots": {"samples","resume", "layout", "data", "mode", "layer", "target", "events", "style", "corner", "legacy"},
}


def active(sc):
    return bool(sc and (sc.get("track_version") == 2 or any(k in sc for k in LANES)))


def lanes(sc):
    return {key: sc.get(key, []) for key in LANES}


def slot(shot):
    return re.sub(r"\s*后半$", "", re.split("[:：]", shot.get("need") or shot["id"])[0].strip())


def extent(doc, clip):
    ids = [l["id"] for l in doc["lines"]]
    try:
        first, last = ids.index(clip.get("from")), ids.index(clip.get("to"))
    except ValueError as exc:
        raise ValueError(f"{clip.get('id')} 起止句不在文稿里") from exc
    if last < first:
        raise ValueError(f"{clip['id']} 结束句不能早于起始句")
    return ids[first:last+1]


def check_number(v, lo, hi, label):
    if type(v) not in (int, float) or not math.isfinite(v) or not lo <= v <= hi:
        raise ValueError(f"{label} 应在 {lo} 到 {hi} 之间")


def check_source(lane, clip):
    if "camera" in clip:
        from lens import check
        check(clip["camera"])
        if lane=="screen_shots" and clip["camera"]["motion"]!="hold" and "focus" not in clip["camera"]:
            raise ValueError("录屏运镜需要可靠的焦点坐标")
    source = clip.get("source", "")
    check_number(clip.get("offset", 0), 0, 86400, "起点秒数")
    if clip.get("fit", "contain") not in ("contain", "cover"):
        raise ValueError("画面适配方式无效")
    if not isinstance(source, str) or "/" in source or "\\" in source or "\0" in source:
        raise ValueError("只能选择项目素材池中的文件")
    if lane == "materials":
        kind = clip.get("type")
        if kind not in ("image", "video"):
            raise ValueError("素材轨只接受图片和视频")
        if kind=="image" and not source:
            raise ValueError("图片片段需要指定素材池里的图片")
        if not source and not (str(clip.get("query") or "").strip() or clip.get("legacy")):
            raise ValueError("请选择素材或填写搜索词")
        if not isinstance(clip.get("alt", []), list) or not all(isinstance(x, str) for x in clip.get("alt", [])):
            raise ValueError("备用搜索词须为数组")
    if lane == "screen_shots" and not (source or (clip.get("need") or "").strip()):
        raise ValueError("请选择录屏或填写录屏位")
    if lane == "aroll_shots":
        mode = clip.get("mode", "base")
        if mode not in ("base", "pip", "hidden") or (source and mode == "hidden"):
            raise ValueError("口播画面模式无效")
    if source and Path(source).suffix.lower() not in (IMAGES if clip.get("type") == "image" else VIDEOS):
        raise ValueError(f"文件格式与轨道不匹配 {source}")


def check_motion(clip, ids, catalog, targets):
    name = clip.get("layout")
    if not isinstance(name, str) or not SAFE.fullmatch(name) or name not in catalog:
        raise ValueError(f"未收录的版式 {name}")
    meta = catalog[name]
    caps = meta.get("capabilities") or capabilities(meta)
    mode = clip.get("mode", "full")
    if type(clip.get("samples",1)) is not int or clip.get("samples",1) not in (1,2,4):
        raise ValueError("动态模糊仅支持 1、2、4 次采样")
    if mode not in caps["modes"]:
        raise ValueError(f"{name} 不支持该合成方式")
    target = clip.get("target")
    if target:
        if mode == "full" or target not in targets or not set(ids) <= targets[target]:
            raise ValueError(f"{clip['id']} 绑定的底图或录像须覆盖整个动效，且不能用全屏模式")
    data = clip.get("data", {})
    if not isinstance(data, dict):
        raise ValueError("动效字段必须是对象")
    allowed = {v["id"] for v in meta["vars"]} | set(meta.get("hidden_vars", [])) | {"bg"}
    invalid = [k for k in data if k not in allowed or k.startswith("_")]
    if invalid:
        raise ValueError(f"{name} 不支持字段 {', '.join(invalid)}")
    pages.check_data(name, data)
    if name in STEPS:
        key = STEPS[name][0]
        rows = decoded(data.get(key))
        if rows is not None:
            sample = next((decoded(v.get("default")) for v in meta["vars"] if v["id"] == key), [])
            if not isinstance(rows,list) or not rows or (sample and any(not isinstance(r,type(sample[0])) for r in rows)):
                raise ValueError(f"{name} 的 {key} 需按本版式的条目格式填写数组")
            if len(rows) > len(markers(name,data)):
                raise ValueError(f"{name} 条目过多，请精简或拆页")
    events = clip.get("events", [])
    if not isinstance(events, list) or len(events) > 200:
        raise ValueError("镜头事件必须是数组且不超过 200 条")
    if name == "screen-annotate" and not events and not data.get("annotations"):
        raise ValueError("圈注镜头需要添加至少一个事件")
    index, pos = 0, -1
    points = markers(name, data)
    building = any(isinstance(e,dict) and e.get("action")=="reveal" for e in events)
    for e in events:
        if isinstance(e,dict) and set(e)-{"action","at","word","index","x","y","w","h","label","duration"}:
            raise ValueError("事件包含未知参数")
        if not isinstance(e, dict) or e.get("at") not in ids or e.get("action") not in caps["events"]:
            raise ValueError(f"{clip['id']} 事件不在镜头内或该版式不支持此动作")
        if ids.index(e["at"]) < pos:
            raise ValueError("请按口播顺序排列事件")
        pos = ids.index(e["at"])
        if not all(isinstance(e.get(k, ""), str) and len(e.get(k, "")) <= 160 for k in ("word", "label")):
            raise ValueError("触发词或标注文字无效")
        if name!="screen-annotate":
            if e["action"] in ("replace","transform") and not 1 <= len(e.get("label","").strip()) <= 24:
                raise ValueError("替换或变形需要填写 1 到 24 字的新文字")
            if e["action"] in ("compare","connect") and (type(e.get("index")) is not int or e["index"]<2):
                raise ValueError("与上一项对比或连接时序号须从 2 开始")
            if mode=="overlay" and e["action"] in ("compare","connect"):
                raise ValueError("步骤导航不支持同时对比，请切换为完整页面")
            n = e.get("index")
            if type(n) is not int or not (0 if e["action"] == "focus" else 1) <= n <= len(points):
                raise ValueError(f"{name} 条目序号无效，请检查版式数据和事件")
            if e["action"] != "reveal" and building and n > index and not clip.get("resume"):
                raise ValueError("只能强调已经出现的条目")
            if e["action"] == "reveal":
                if n <= index:
                    raise ValueError("逐项展示的序号需要递增")
                index = n
        else:
            for k in ("x", "y", "w", "h"):
                check_number(e.get(k, 20), 1 if k in ("w", "h") else 0, 100, k)
            if e.get("x",30)+e.get("w",40)>100 or e.get("y",36)+e.get("h",18)>100:
                raise ValueError("标注区域超出画布")
            if e["action"] == "label" and not e.get("label"):
                raise ValueError("文字事件缺少标注")
            if "duration" in e:
                check_number(e["duration"], .3, 3600, "事件持续秒数")


def validate(doc, cat):
    catalog = {m["name"]:m for m in (*cat["layouts"], *cat.get("legacy_layouts", ()))}
    styles = {s["name"] for s in cat["styles"]} | RETIRED_STYLES
    ids = [line.get("id") for line in doc.get("lines", [])]
    if not ids or len(set(ids)) != len(ids) or not all(isinstance(i, str) and SAFE.fullmatch(i) for i in ids):
        raise ValueError("请先确认文稿，句子编号必须唯一")
    targets = {"aroll": set(ids)} if doc.get("record_mode") not in ("tts","screencast") else {}
    if doc.get("record_mode") == "screencast":
        targets["screen"] = set(ids)
    motions=doc.get("motion_shots",[])
    originals={c["id"]:c for c in motions if isinstance(c,dict) and isinstance(c.get("id"),str)} if isinstance(motions,list) else {}
    seen = set()
    for lane, clips in lanes(doc).items():
        if not isinstance(clips, list) or len(clips) > 1500:
            raise ValueError(f"{lane} 需要片段数组")
        occupied = set()
        for clip in clips:
            if not isinstance(clip, dict) or set(clip) - BASE - FIELDS[lane]:
                raise ValueError(f"{lane} 存在未知片段字段")
            cid = clip.get("id")
            if not isinstance(cid, str) or not SAFE.fullmatch(cid) or cid in seen or cid in ("aroll","screen"):
                raise ValueError(f"片段编号重复或无效 {cid}")
            if any(not isinstance(clip[k], str) for k in ("need","legacy","query","target","style","zh") if k in clip):
                raise ValueError(f"{cid} 文件、绑定和搜索字段应为文字")
            if "legacy" in clip and clip["legacy"] not in ids:
                raise ValueError("旧片段来源无效")
            if clip.get("style") and clip["style"] not in styles:
                raise ValueError(f"{cid} 风格不在素材库里")
            if clip.get("corner","br") not in ("tl","tr","bl","br","bc"):
                raise ValueError("位置无效")
            span = extent(doc, clip)
            layer = clip.get("layer", 1)
            if type(layer) != int or layer not in range(1,5):
                raise ValueError("动效图层须为 1 到 4")
            used = {(layer, lid) for lid in span}
            if occupied & used:
                raise ValueError(f"{cid} 与同轨片段重叠，请调整范围或切换动效图层")
            if lane == "motion_shots":
                check_motion(pages.source(clip, originals), span, catalog, targets)
            else:
                check_source(lane, clip)
                if clip.get("mode")!="hidden":
                    targets[cid] = set(span)
            seen.add(cid)
            occupied.update(used)
    pages.check_links(doc, catalog)
    _visible_targets(doc)
    return doc


def _visible_targets(doc):
    """The renderer stacks base, screens, footage, inset speaker and motion in that order."""
    cover = {}
    pips = {}
    for lane in ("aroll_shots","screen_shots","materials","motion_shots"):
        for c in doc.get(lane,[]):
            mode = c.get("mode","full")
            if mode in ("overlay","inset"):
                continue
            for lid in extent(doc,c):
                if mode=="pip":
                    pips[lid] = c["id"]
                else:
                    cover[lid] = c["id"] if mode!="base" or c.get("source") else "aroll"
    for c in doc.get("motion_shots",[]):
        ref = c.get("target")
        if not ref:
            continue
        for lid in extent(doc,c):
            visible = cover.get(lid)
            if ref==pips.get(lid) or ref==visible:
                continue
            if ref in ("screen","aroll") and not visible:
                continue
            base = next((a for a in doc.get("aroll_shots",[]) if a["id"]==ref),{})
            if (not visible or visible=="aroll") and base and not base.get("source") and base.get("mode","base")=="base":
                continue
            if ref=="aroll" and any(a["id"]==pips.get(lid) and not a.get("source") for a in doc.get("aroll_shots",[])):
                continue
            raise ValueError(f"{c['id']} 绑定画面在 {lid} 被 {visible} 遮挡，请检查底图和全屏片段")


def edit(doc, request):
    op = request.get("act")
    clip = request.get("clip")
    cid = clip.get("id") if isinstance(clip, dict) and op == "save" else request.get("id")
    old = next(((k,c) for k,v in lanes(doc).items() for c in v if c["id"] == cid), None)
    if op == "save":
        lane = request.get("track")
        if lane not in LANES or not isinstance(clip, dict) or (old and lane != old[0]):
            raise ValueError("轨道或片段无效")
    elif op in ("delete","move") and old:
        lane, original = old
        if op == "delete":
            if any(c.get("resume")==cid for c in doc.get("motion_shots",[])):
                raise ValueError("这页仍有接续镜头，请先解除接续或删除后续镜头")
            if any(c.get("target") == cid for c in doc.get("motion_shots", [])):
                raise ValueError("这个片段仍绑定着动效，请先解除绑定")
            clip = None
        else:
            ids = [l["id"] for l in doc["lines"]]
            if request.get("from") not in ids:
                raise ValueError("目标句不存在")
            delta = ids.index(request["from"]) - ids.index(original["from"])
            def shift(lid):
                n = ids.index(lid) + delta
                if n < 0 or n >= len(ids):
                    raise ValueError("移动后超出文稿")
                return ids[n]
            clip = {**original, "from":shift(original["from"]), "to":shift(original["to"])}
            if "events" in original:
                clip = {**clip, "events":[{**e,"at":shift(e["at"])} for e in original["events"]]}
    else:
        raise ValueError("片段不存在或操作无效")
    rows = [c for c in doc.get(lane, []) if c["id"] != cid] + ([clip] if clip is not None else [])
    edited = {**doc,lane:rows}
    if op=="move" and lane!="motion_shots":
        for child in doc.get("motion_shots",[]):
            if child.get("target")==cid:
                edited = edit(edited,{"act":"move","id":child["id"],"from":shift(child["from"])})
    return edited


def clean_lines(doc):
    """Keep narration, titles and per-word effects. Only the independent lanes supply footage."""
    def clean(line):
        v = line.get("visual") or {}
        return {**line, "visual":{"type":"aroll", **({"title":v["title"]} if v.get("title") else {})}}
    return [clean(line) for line in doc["lines"]]


def upgrade(doc, state=None, transparent=True, keep_pip=False):
    """Lossless read-only projection for legacy scripts until the first track edit."""
    if active(doc):
        return {**doc, **lanes(doc), "track_version":2}
    state = state or {}
    runs = layout_runs(doc)
    tails = {lid for run in runs.values() for lid in run[1:]}
    by_id = {l["id"]:l for l in doc["lines"]}
    tracks = lanes({})
    for lid, line in by_id.items():
        if lid in tails:
            continue
        ids = runs.get(lid, (lid,))
        v = by_id[ids[-1]].get("visual") or {}
        kind = v.get("type")
        bounds = {"from":lid, "to":ids[-1]}
        s = state.get(lid) or {}
        if kind == "broll" and s.get("off"):
            continue
        if kind == "broll" and s.get("motion"):
            if s.get("m_layout") and s.get("m_mode") not in ("custom","custom_html") and s.get("m_layout")!="custom-html":
                v = {"type":"layout", "layout":s["m_layout"], "data":s.get("m_data") or {}, "overlay":False}
            else:
                v = {"type":"layout","layout":"hero-stat","data":{}, "overlay":False,"legacy":lid}
            kind = "layout"
        if kind == "layout":
            data = v.get("data") or {}
            name = v["layout"]
            bg = data.get("bg")
            alpha = (v.get("overlay") is True or bg in ("transparent","green") or
                     (transparent and bg not in ("paper","white") and v.get("overlay") is not False and not v.get("pip")))
            mode = "overlay" if alpha and name not in ("workflow-flow","brand-outro","chapter-bar","vertical-frame","color-wipe") else "full"
            if name=="screen-annotate":
                mode = "overlay"
            events = []
            if len(ids)>1 and name in STEPS:
                key = STEPS[name][0]
                count, last_focus = 0, None
                for line_id in ids:
                    item = by_id[line_id]["visual"]["data"]
                    n = len(decoded(item.get(key)) or [])
                    events += [{"at":line_id,"action":"reveal","index":i+1} for i in range(count,n)]
                    count = n
                    if name == "numbered-list" and str(item.get("highlight","")).isdigit():
                        focus = int(item["highlight"])
                        if focus != last_focus:
                            events.append({"at":line_id,"action":"focus","index":focus})
                        last_focus = focus
            tracks["motion_shots"].append({**bounds,"id":"S_"+lid,"layout":name,"data":data,"mode":mode,
                                           "events":events, **{k:v[k] for k in ("style","legacy") if v.get(k)}})
        elif kind == "broll":
            local = s.get("local") or ""
            tracks["materials"].append({**bounds,"id":"M_"+lid, "source":local,
              "type":"image" if Path(local).suffix.lower() in IMAGES else "video",
              "query":s.get("query") or v.get("query",""),"alt":s.get("alt") or v.get("alt") or [],
              "zh":v.get("zh",""),"legacy":lid})
        elif kind == "screen" and v.get("need"):
            screens = tracks["screen_shots"]
            current = {**bounds, "id":"R_"+lid, "need":v["need"]}
            if screens and slot(screens[-1]) == slot(current) and extent(doc, {**bounds,"from":screens[-1]["to"]}) == [screens[-1]["to"],lid]:
                screens[-1] = {**screens[-1], "to":lid}
            else:
                screens.append(current)
    if keep_pip:
        covers = [c for k in ("screen_shots","materials","motion_shots") for c in tracks[k] if c.get("mode","full")=="full"]
        tracks["aroll_shots"] = [{"id":"A_"+c["from"],"from":c["from"],"to":c["to"],"mode":"pip"} for c in covers]
    return {**doc,"track_version":2, **tracks,"lines":clean_lines(doc)}


def project(doc):
    """Compatibility view for line-based checks and old inspectors. Never persisted as the track model."""
    views = {l["id"]:{"type":"screen"} for l in doc["lines"]} if doc.get("record_mode")=="screencast" else {}
    by_id = pages.pages_by_id(doc)
    for lane in ("screen_shots","materials","motion_shots"):
        for clip in sorted(doc.get(lane,[]),key=lambda c:c.get("layer",1)):
            if lane == "motion_shots":
                clip = pages.source(clip, by_id)
                v = {"type":"layout","layout":clip["layout"],"data":clip.get("data",{})}
                if clip.get("style"):
                    v["style"] = clip["style"]
            elif lane == "materials":
                v = {"type":"broll","query":clip.get("query") or clip.get("source") or "local"}
            elif lane == "screen_shots":
                v = {"type":"screen","need":clip.get("need") or clip.get("source")}
            else:
                continue
            views.update({lid:v for lid in extent(doc,clip)})
    return {**doc, "lines":[{**l,"visual":{**l["visual"], **views.get(l["id"], {})}} for l in clean_lines(doc)]}



def scoped(doc, chosen):
    """Keep every non-selected clip intact, including its cue timing and target."""
    kept = {}
    for lane, rows in lanes(doc).items():
        kept[lane] = []
        for c in rows:
            span = set(extent(doc, c))
            if not span & chosen:
                kept[lane].append(c)
            elif not span <= chosen:
                raise ValueError(f"{c['id']} 是跨句镜头，请一起选择 {c['from']} 到 {c['to']}，或在项目时间线编辑片段")
    kept_ids={c["id"] for c in kept["motion_shots"]}
    if any((c["id"] in kept_ids)!=(c["resume"] in kept_ids) for c in doc.get("motion_shots",[]) if c.get("resume")):
        raise ValueError("重配时请一起选择首镜头与全部接续镜头")
    return kept


def replace_range(doc, chosen, replacement):
    kept = scoped(doc, chosen)
    rows = [l for l in replacement.get("lines", []) if l.get("id") in chosen]
    if {l["id"] for l in rows} != chosen:
        raise ValueError("重配结果缺少选中句子，已保留原画面")
    new = upgrade({**replacement,"lines":rows},transparent=False)
    reserved = {c["id"] for group in kept.values() for c in group}
    clips = [c for group in lanes(new).values() for c in group]
    mapping = {}
    for c in clips:
        cid = c["id"]
        if cid in mapping:
            raise ValueError("重配结果包含重复片段编号")
        if not set(extent(doc, c)) <= chosen:
            raise ValueError("重配片段超出所选范围")
        dest = cid
        while dest in reserved:
            dest += "_n"
        reserved.add(dest)
        mapping[cid] = dest
    def mapped(c):
        ref = c.get("target")
        page=c.get("resume")
        if page and page not in mapping:
            raise ValueError("接续镜头缺少同一组的首镜头")
        return {**c,"id":mapping[c["id"]],**({"target":mapping.get(ref,ref)} if ref else {}),
                **({"resume":mapping[page]} if page else {})}
    return {**doc,"lines":clean_lines(doc),
            **{k:kept[k]+[mapped(c) for c in group] for k,group in lanes(new).items()}}


def director_doc(sc):
    """Normalize legacy replies and preserve all v2 lanes for validation."""
    if not active(sc):
        return upgrade(sc, transparent=False)
    if any((l.get("visual") or {}).get("type") in ("layout","broll") or
           (l.get("visual") or {}).get("need") for l in sc["lines"]):
        if not any(lanes(sc).values()):
            return upgrade({k:v for k,v in sc.items() if k not in (*LANES,"track_version")},transparent=False)
        return sc
    return {**sc,**lanes(sc),"track_version":2,"lines":clean_lines(sc)}


def check_director(doc,cat):
    validate(doc,cat)
    if any((l.get("visual") or {}).get("type") in ("layout","broll") or
           (l.get("visual") or {}).get("need") for l in doc["lines"]):
        raise ValueError("独立轨道稿的画面只能写入轨道，不能同时写逐句版式、素材或录屏位")
    if doc.get("record_mode")=="tts":
        covered = {lid for k in LANES for c in doc.get(k,[])
                   if ((k!="aroll_shots" and c.get("mode","full")=="full") or
                       (k=="aroll_shots" and c.get("source") and c.get("mode","base")=="base"))
                   for lid in extent(doc,c)}
        missing = [l["id"] for l in doc["lines"] if l["id"] not in covered]
        if missing:
            raise ValueError("配音模式缺少全屏画面 " + "、".join(missing))
