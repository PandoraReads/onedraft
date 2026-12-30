"""Template capabilities and narration-relative timing. This module has no project I/O."""
import json
import math
import re

# Start and interval (seconds) of the existing template's entrance tweens.
BOARDS = {"lesson-board", "transfer-board", "evidence-focus"}
EXTENDED = {"lesson-board": ["replace","compare","connect","hide","recall","hold","transform"],
            "transfer-board": ["trace","simulate","hide","recall","hold"],
            "evidence-focus": ["compare","hide","recall","hold"]}
OBJECTS = {"timeline","evidence-timeline","workflow-flow","phrase-gloss","compare-card"}
STEPS = {
    **{name: ("items", .4, 1.4) for name in BOARDS},
    "recipe": ("items", 1.3, .9), "instruction-manual": ("steps", .6, .45),
    "quadrant": ("items", 1.7, .35), "data-blocks": ("labels", .6, .45),
    "quest-list": ("quests", 1.4, .5), "receipt": ("items", 1.25, .45),
    "numbered-list": ("items", 1.3, .9), "boil-list": ("items", .6, .4),
    "brick-stack": ("blocks", .5, .45), "proof-steps": ("steps", 1.1, .9),
    "bo-checklist": ("items", .3, .18), "bo-timeline": ("events", .5, .25),
    "evidence-timeline": ("events", .8, .55),
    "assembly-steps": ("steps", 1.3, 1), "workflow-flow": ("nodes", 1.2, 1),
    "data-bar": ("bars", 1.3, .55), "timeline": ("events", 1.5, .8),
    "recap": ("items", 1.4, .7), "tool-card": ("features", 2.6, .45),
    "funnel": ("stages", 1, .8), "framework": ("items", 1.3, .8),
    "phrase-gloss": ("pairs", .25, .44),
    "math-derive": ("steps", .5, 1), "chat-thread": ("messages", 1.5, .75),
}
PARTS = {"definition-card": ["术语", "释义", "例句"], "compare-card": ["左侧", "右侧", "结论"]}
ANNOTATIONS = ["circle", "box", "highlight", "underline", "arrow", "label", "spotlight"]
DIRECT = BOARDS | {"numbered-list", "boil-list", "brick-stack", "bo-checklist", "bo-timeline", "evidence-timeline"}
LIMITS = {"bo-checklist":6, "bo-timeline":5, "evidence-timeline":6, "instruction-manual":9, "phrase-gloss": 3, "boil-list": 6, "numbered-list": 6, "brick-stack": 7, "assembly-steps": 6}


def capabilities(layout, html=""):
    name = layout["name"]
    special = name == "screen-annotate"
    fixed = name in {"vertical-frame", "chapter-bar", "brand-outro", "color-wipe"}
    alpha = special or (not fixed and ("OCInk.init" in html or "bg-transparent" in html))
    modes = ["overlay"] if special else ["full"] if fixed else ["full", "inset"] + (["overlay"] if alpha else [])
    fields = {v["id"]: v.get("default") for v in layout.get("vars", []) if v["id"] != "bg"}
    inputs = sorted({"list" if isinstance(v, list) or str(v).lstrip().startswith("[") else
                     "object" if isinstance(v, dict) or str(v).lstrip().startswith("{") else
                     "number" if isinstance(v, (int, float)) else "text" for v in fields.values()})
    events = ANNOTATIONS if special else (["reveal"] if name in STEPS or name in PARTS else [])
    if name in BOARDS:
        modes = ["full","inset"] + (["overlay"] if name == "lesson-board" else [])
    if name in OBJECTS:
        events=events+["focus","hide","recall","compare","hold"]+(["replace"] if name in ("timeline","phrase-gloss") else [])
    if name == "numbered-list" or name in BOARDS:
        events = events + ["focus"] + EXTENDED.get(name,[])
    return {**({"resume":True} if "reveal" in events else {}), "modes": modes, "continuity": "events" if events else "hold",
            "events": events, "items": STEPS.get(name, ("",))[0], "parts": PARTS.get(name, []),
            "inputs": inputs, "targets": [] if fixed else ["image", "video", "aroll", "screen"],
            "position": layout.get("slot") or "body"}


def decoded(value):
    if isinstance(value, str) and value.strip().startswith(("[", "{")):
        try:
            return json.loads(value)
        except ValueError:
            return value
    return value


def markers(name, data):
    if name == "definition-card":
        return [.7, 1.6, 2.3 + .35 * len(decoded(data.get("marks") or []))]
    if name == "compare-card":
        def point_count(side):
            value = decoded(data.get(side))
            return len(value.get("points") or []) if isinstance(value, dict) else 0
        first = 1.9 if data.get("reveal") == "skeleton" else 1.3
        second = first + 1.2 + point_count("left") * .45
        return [first, second, second + .8 + point_count("right") * .45]
    if name not in STEPS:
        return []
    key, start, step = STEPS[name]
    rows = decoded(data.get(key))
    if not isinstance(rows, list):
        return []
    if name == "framework" and data.get("mode") == "quadrant":
        start = 1.9
    if name == "chat-thread":
        start = 1.5 if data.get("title") else .8
    result = []
    for row in rows[:LIMITS.get(name, 100)]:
        result.append(round(start, 4))
        if name == "math-derive" and isinstance(row, list) and len(row) == 2:
            start += .6 + max(.4, len(str(row[1])) * .05)
        elif name == "chat-thread" and isinstance(row, dict):
            start += .75 + (.75 if row.get("from") != "me" else 0)
        else:
            start += step
    return result


def seconds(clip, aligned):
    try:
        start, end = aligned[clip["from"]]["start"], aligned[clip["to"]]["span_end"]
    except KeyError as exc:
        raise ValueError(f"片段 {clip['id']} 缺少对齐时间，请重新对齐文案") from exc
    if not 0 <= start < end or not math.isfinite(end):
        raise ValueError(f"片段 {clip['id']} 的对齐时间无效")
    return start, end


def trigger(event, aligned, tokens):
    row = aligned[event["at"]]
    start = row["start"]
    word = event.get("word", "").strip()
    if not word and "offset" in event:
        return start + event["offset"]
    if not word:
        return start
    chars = [(c.lower(), t["start"]) for t in tokens if start <= t["start"] < row["span_end"]
             for c in t.get("t", "") if c.isalnum()]
    needle = re.sub(r"[\W_]", "", word).lower()
    pos = "".join(c for c, _ in chars).find(needle)
    return chars[pos][1] if needle and pos >= 0 else start


def annotation(event, start, end, canvas):
    w, h = canvas
    x, y, width, height = [round(event.get(key, default) * scale / 100)
                           for key, default, scale in (("x", 30, w), ("y", 36, h), ("w", 40, w), ("h", 18, h))]
    action = event["action"]
    label = event.get("label") or ("看这里" if action == "arrow" else "")
    obj = {"in": start, "out": end, "type": {"spotlight": "box", "arrow": "label"}.get(action, action),
           "x": x, "y": y, "w": width, "h": height, "label": label,
           "lx": min(x, w * .72), "ly": max(0, y - round(h * .1)) if action != "label" else y}
    if action == "spotlight":
        return {**obj, "preset": "spotlight"}
    if action == "arrow":
        return {**obj, "arrow": {"to": [x + width / 2, y + height / 2]}}
    return obj


def payload(shot, aligned, tokens, canvas, sequence=None, span=None):
    start, end = seconds(shot, aligned)
    duration = round(end - start, 3)
    name = shot["layout"]
    events = sorted([(round(trigger(e, aligned, tokens) - start, 3), e)
                     for e in shot.get("events", [])], key=lambda pair: pair[0])
    data = {**shot.get("data", {}), "_shot_seconds": duration}
    if sequence is not None:
        events, duration = sequence, span
    if name in BOARDS:
        return {**data, "_page_events":[[at,e["action"],e["index"],*([e["label"]] if e.get("label") else [])] for at,e in events]}
    if name == "screen-annotate" and events:
        marks = [annotation(event, at, min(duration, at + event["duration"]) if event.get("duration")
                            else next((t for t,_ in events[i+1:] if t>at), duration), canvas)
                 for i, (at, event) in enumerate(events)]
        return {**data, "annotations": marks, "duration": duration, "bg": "transparent"}
    points = markers(name, data)
    reveals = {e["index"]: at for at, e in events if e["action"] == "reveal"}
    focuses = [[at, e["index"]] for at, e in events if e["action"] == "focus"]
    if name in OBJECTS and any(e["action"]!="reveal" for at,e in events):
        data={**data,"_object_events":[[at,e["action"],e["index"],e.get("label","")] for at,e in events]}
    if not reveals and not focuses:
        return data
    # A partial cue list can keep the template's opening, but may never reveal later items early.
    times = []
    for i, point in enumerate(points, 1):
        next_at = min((t for k, t in reveals.items() if k > i), default=duration)
        base = point if not times else times[-1] + point - points[i - 2]
        if sequence is not None and reveals:
            t = next((v for k,v in reveals.items() if k >= i), duration+1)
        elif i == 1 and reveals.get(1) == 0:
            t = min(point, next_at * .4)
        else:
            t = reveals.get(i, min(base, next_at * .88))
        if times and t < times[-1]:
            t = times[-1]
        times.append(round(t, 3))
    if name in DIRECT:
        return {**data, "_item_times": times, "_focus_times": focuses}
    return {**data, "_shot_cues": list(map(list, zip(times, points)))}
