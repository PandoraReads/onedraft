"""Convert one motivated camera decision per visible shot into cut-clock zoom spans."""
import re

from track_motion import trigger

MOVES = ("push_in", "punch_in", "pull_out")
GUIDANCE = (
    "仅为 talking 的真人主画面规划运镜。每个连续 shot 只在变化发生那一句填写一次"
    " camera（hold、push_in、punch_in 或 pull_out）、camera_word（本句原词，可空）、"
    "camera_why（景别变化要让观众看到什么）。hold 表示整镜保持。"
    "例如连续三句同属 L1 镜头，L2 在关键词处推近，L3 停在近景，不要逐句重推。"
)


def enabled(context):
    return context.get("mode") == "talking" and any(
        row.get("id") == "camera" for row in context.get("selected", [])
    )


def mode(value):
    name = value.get("mode") if isinstance(value, dict) else value
    return name if name in (*MOVES, "hold") else ""


def _blocked(doc, lines):
    positions = {line["id"]: i for i, line in enumerate(lines)}
    plain = (doc.get("edit_design") or {}).get("plain_lines") or []

    def occupied(lane, clip):
        if lane == "aroll_shots":
            return clip.get("mode") in ("pip", "hidden") or bool(clip.get("source"))
        return clip.get("mode", "full") == "full" or clip.get("layout") == "screen-annotate"

    return set(plain) | {
        line["id"]
        for lane in ("materials", "screen_shots", "aroll_shots", "motion_shots")
        for clip in doc.get(lane) or []
        if isinstance(clip, dict) and occupied(lane, clip)
        and clip.get("from") in positions and clip.get("to") in positions
        for line in lines[positions[clip["from"]]:positions[clip["to"]] + 1]
    }


def plan(doc, context, shots, decisions):
    """A planned cue belongs to its first line. Deleting the cue removes the entire move."""
    lines = doc.get("lines", [])
    clean = [{k: v for k, v in line.items() if k != "camera"} for line in lines]
    static = re.search(r"(?:全片|全程|整片)(?:保持|采用|使用)?(?:固定机位|固定镜头|静止画面|不运镜)|^(?:禁止|不要|取消)运镜[。！! ]*$",
                       str(context.get("visual_req", "")).strip())
    if context.get("mode") != "talking" or static:
        return {**doc, "lines": clean}
    if not enabled(context):
        return doc

    positions = {line["id"]: i for i, line in enumerate(lines)}
    blocked = _blocked(doc, lines)
    key = (doc.get("edit_design") or {}).get("key_line")
    vertical = doc.get("aspect") == "9x16"
    groups = shots or [{"from": row["id"], "to": row["id"]} for row in lines]

    def cue(shot):
        group = lines[positions[shot["from"]]:positions[shot["to"]] + 1]
        ids = [line["id"] for line in group]
        choices = [(lid, mode(decisions.get(lid, {}).get("camera"))) for lid in ids]
        if any(move == "hold" for _, move in choices):
            return {}
        authored = [(line["id"], mode(line.get("camera"))) for line in group]
        if not any(move for _, move in choices) and any(move == "hold" for _, move in authored):
            return {}
        def visible(lid):
            return lid not in blocked and decisions.get(lid, {}).get("suit") in (None, "", "aroll")
        candidates = [(lid, move) for lid, move in choices + authored if move in MOVES and visible(lid)]
        if candidates:
            lid, move = candidates[0]
        elif key in ids and visible(key):
            lid, move = key, "push_in"
        else:
            return {}
        first = ids.index(lid)
        stop = next((i for i in range(first + 1, len(ids)) if not visible(ids[i])), len(ids))
        item = decisions.get(lid, {})
        row = group[first]
        previous = row.get("camera") if isinstance(row.get("camera"), dict) else {}
        word = item.get("camera_word") or previous.get("word") or ""
        why = item.get("camera_why") or previous.get("why") or item.get("why") or (
            "让观众看清关键判断时的表情" if lid == key else "随口播调整景别")
        near = 1.08 if vertical else 1.10
        scale = {"punch_in": {"scale": 1.12 if vertical else 1.15},
                 "push_in": {"from": 1.0, "to": near}, "pull_out": {"from": near, "to": 1.0}}[move]
        return {lid: {"mode": move, "planned": True, "until": ids[stop-1],
                      "word": word if isinstance(word, str) and word in row.get("text", "") else "",
                      "why": str(why)[:120], **scale}}

    cues = {lid: camera for shot in groups for lid, camera in cue(shot).items()}
    return {**doc, "lines": [{**line, "camera": cues[line["id"]]} if line["id"] in cues else line
                              for line in clean]}


def resolve(doc, timeline, aligned, tokens):
    """Use actual on-screen boundaries after track switches and automatic picture-in-picture."""
    base = timeline["aroll"]
    if base.get("hide_video") or "camfx" in timeline.get("track_mutes", []):
        return []
    manual = base.get("camera_spans", [])
    masks = [(s[0], s[1]) for s in base.get("pip_spans", [])] + [
        (item["start"], item["end"]) for item in timeline.get("overlays", [])
        if not item.get("window") and not item.get("blend") and "end" in item
        and item.get("track") not in ("章节条", "装饰框")
    ]
    lines = doc.get("lines", [])
    indices = {row["id"]: i for i, row in enumerate(lines)}
    blocked = (doc.get("edit_design") or {}).get("plain_lines") or []
    boundaries = [(aligned[lid]["start"], aligned[lid]["span_end"]) for lid in blocked if lid in aligned]

    def clipped_end(start, end, obstacles):
        return min([end] + [a for a,b in obstacles if start < b and a < end])

    def spans(index, row):
        cam = row.get("camera")
        lid = row["id"]
        if not isinstance(cam, dict) or not cam.get("planned") or mode(cam) not in MOVES or lid not in aligned:
            return []
        if not isinstance(cam.get("until", lid), str) or not isinstance(cam.get("word", ""), str):
            return []
        fields = ("scale",) if mode(cam) == "punch_in" else ("from", "to")
        if not all(type(cam.get(k)) in (int,float) and 1 <= cam[k] <= 1.3 for k in fields):
            return []
        stop = indices.get(cam.get("until"), index)
        stop = next((j - 1 for j in range(index+1, stop+1)
                     if lines[j].get("camera") or lines[j]["id"] not in aligned), stop)
        last = lines[max(index, stop)]["id"]
        at = trigger({"at":lid, "word":cam.get("word") or ""}, aligned, tokens)
        end = clipped_end(at, min(timeline["duration"], aligned[last]["span_end"]), masks + boundaries)
        move = mode(cam)
        if end-at < (.65 if move == "punch_in" else 1.2):
            return []
        common = {"id":lid, "start":round(at, 3), "end":round(end, 3)}
        if move == "punch_in":
            return [{**common,"mode":move,"scale":cam["scale"]}]
        # Ease the viewer into a steady close-up instead of restarting the zoom at each cut.
        finish = round(at + min(4.0, (end-at)*.78), 3)
        ramp = {**common,"mode":move,"from":cam["from"],"to":cam["to"],"end":finish}
        if move == "pull_out":
            return [ramp]
        return [ramp, {**common,"start":finish,"mode":"punch_in","scale":cam["to"],"phase":"hold"}]

    planned = [s for i,row in enumerate(lines) for s in spans(i,row)]
    return sorted([*manual, *planned], key=lambda s:s["start"])
