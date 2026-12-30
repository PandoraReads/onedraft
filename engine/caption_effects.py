"""Resolve text effects without changing subtitle text or timing."""
import re

FIELDS = ("huazi", "anim_in", "anim_loop", "anim_out")


def keyword_titles(line, tokens, start, end, portrait):
    """Keep words on a single independent track, even when token anchors coincide."""
    if end <= start:
        return []
    effects = line.get("kw_fx") or {}
    text = (line.get("text") or "").casefold()
    def position(word):
        pos = text.find(word.casefold())
        return pos if pos>=0 else len(text)

    words = sorted((w for w,fx in effects.items() if w and isinstance(fx,dict)
                    and any(fx.get(k) for k in FIELDS)), key=position)
    if not words:
        return []

    def strip(value):
        return re.sub(r"[\s，。？！；、,.?!;：:“”\"'（）()《》—…·「」]", "", value or "").casefold()

    chars = [(ch,t["start"]) for t in tokens if start-.4<=t.get("start",-1)<=end+.4 for ch in strip(t.get("t"))]
    spoken = "".join(ch for ch,_ in chars)
    count = len(words)
    gap = min(.25,(end-start)/count)
    def anchors():
        previous = start-gap
        for i,word in enumerate(words):
            match = spoken.find(strip(word)) if strip(word) else -1
            at = chars[match][1] if match>=0 else start+(end-start)*i/count
            previous = min(end-gap*(count-i), max(previous+gap, at))
            yield previous

    times = [*anchors(), end]
    def title(i,word):
        fx = effects[word]
        at = times[i]
        until = min(times[i+1],at+max(.01,float(fx.get("dur",1.6))))
        return {"text":word, "preset":"重点词·无动画" if "anim_in" in fx else "重点词",
                "kw":True, "_own":True, "start":round(at,6), "end":round(until,6),
                "y":760 if portrait else 400, **{k:fx.get(k) for k in FIELDS}}

    return [title(i,w) for i,w in enumerate(words)]


def key(row):
    # Filtered translations have different indices from their source captions.
    start, end = (round(float(row[name])*1_000_000) for name in ("start","end"))
    return f"{start}:{end}:{row.get('text', '')}"


def edit(style, row, effects, all_clips):
    selected = {field:effects.get(field) or ("" if field=="huazi" else "none") for field in FIELDS}
    if all_clips:
        return {**{k:v for k,v in style.items() if k!="clip_fx"}, **selected}
    return {**style, "clip_fx":{**(style.get("clip_fx") or {}), key(row):selected}}


def resolve(base, style):
    """Empty selections explicitly override a preset, including karaoke intros."""
    values = {k:style[k] if style[k] and style[k]!="none" else None for k in FIELDS
              if k in style and (k=="huazi" or style[k])}
    karaoke = values.get("anim_in")=="卡拉OK"
    intro = {"karaoke":karaoke, "anim_in":None if karaoke else values["anim_in"]} if "anim_in" in values else {}
    landscape = base.get("landscape")
    horizontal = ({"landscape":{k:v for k,v in landscape.items() if k not in values and k not in intro}}
                  if landscape and values else {})
    return {**base, **horizontal, **values, **intro,
            **({"clip_fx":style["clip_fx"]} if style.get("clip_fx") else {})}


def for_segment(cap, row):
    entries = cap.get("clip_fx")
    current = entries.get(key(row)) if entries else None
    return resolve(cap,current) if current else cap
