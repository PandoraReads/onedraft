"""Keep a terminal full-screen brand card independent of the narration cuts."""
import track_plan
import track_switches

# Match the natural duration of brand-outro in motion/tools/render_motion.py.
CARD_SECONDS = 3.0


def terminal_card(project, doc):
    lines = (doc or {}).get("lines") or []
    if not lines:
        return None
    last = lines[-1]
    if track_plan.active(doc):
        hidden = track_switches.hidden_clips(project, doc)
        return next((shot["id"] for shot in doc.get("motion_shots", [])
                     if shot.get("layout") == "brand-outro" and shot.get("mode", "full") == "full"
                     and shot["to"] == last["id"] and shot["id"] not in hidden), None)
    visual = last.get("visual") or {}
    if (visual.get("type") == "layout" and visual.get("layout") == "brand-outro"
            and "motion:1" not in project.get("track_mutes", [])):
        return last["id"]
    return None


def schedule(rows, project, doc, duration, speech_end=0):
    """Return a fresh projection, including when an old project is muted or re-edited."""
    if not rows or not duration:
        return rows
    old = rows[-1].get("outro")
    if old:
        rows = [*rows[:-1], old["original"]]
        if len(rows)>1:
            rows = [*rows[:-2], {**rows[-2], "span_end":old["prior_end"]}, rows[-1]]
    card = terminal_card(project, doc)
    if not card or rows[-1]["id"] != doc["lines"][-1]["id"]:
        return rows
    shot = next((s for s in doc.get("motion_shots", []) if s["id"] == card), None)
    first = shot["from"] if shot else rows[-1]["id"]
    start = next((r["start"] for r in rows if r["id"] == first), None)
    if start is None:
        return rows
    last = rows[-1]
    prior_end = rows[-2]["span_end"] if len(rows)>1 else 0
    silent = str(doc["lines"][-1].get("text") or "").strip() in ("", "—", "-")
    if silent and first == last["id"]:
        # Use the pause after the last word first. Extend only what is missing.
        start = min(duration, max(start, speech_end, duration-CARD_SECONDS))
    start = round(min(start,duration),2)
    end = round(max(duration,start+CARD_SECONDS),2)
    marker = {"id":card, "start":start, "original":last, "prior_end":prior_end}
    prefix = rows[:-1]
    if silent and first == last["id"]:
        if prefix:
            prefix = [*prefix[:-1], {**prefix[-1],"span_end":start}]
        last = {k:v for k,v in last.items() if k!="guess"}
        last = {**last, "start":start, "end":end}
    return [*prefix, {**last, "span_end":end, "outro":marker}]


def length(cuts):
    return round(sum((c["src_end"]-c["src_start"])/c.get("speed",1) for c in cuts),2)


def verify(timeline, media_duration):
    card = timeline.get("outro")
    if not card:
        return
    layer = next((v for v in timeline["overlays"] if v.get("clip_id")==card["id"]
                  or (v.get("track")=="版式" and abs(v["start"]-card["start"])<.01)), None)
    if (not layer or layer["end"]-layer["start"] < CARD_SECONDS-.04
            or media_duration(layer["src"]) < CARD_SECONDS-.04):
        raise ValueError("品牌片尾不足 3 秒，请切换到最新动效版本或点击「生成预览」重新渲染")
