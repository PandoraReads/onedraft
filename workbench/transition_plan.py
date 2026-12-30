"""One non-repeating palette for narration, screencasts and footage-first projects."""
from chapter_policy import seconds

SHORT = 90
PALETTE = {
    "screen": ("向左擦除","推近","横向分割","拉远","渐变擦除","矩形分割","圆形遮罩","横向模糊","向上擦除","叠化"),
    "vlog": ("叠化","左移","泛光","推近","复古放映","拉远","模糊","翻页","渐变擦除","圆形遮罩","水墨","画笔擦除"),
    "quiet": ("叠化","渐变擦除","模糊","泛白","横向模糊"),
}


def name(value):
    raw = value.get("name") if isinstance(value,dict) else value
    return raw.strip() if isinstance(raw,str) else ""


def style(kind,mode):
    if mode=="screencast":
        return "screen"
    if kind=="vlog":
        return "vlog"
    return "screen" if kind=="tutorial" else "quiet"


def unique(wanted,used,group):
    key = name(wanted)
    if key and key not in used:
        return key
    return next((n for n in PALETTE[group] if n not in used),"")


def check_manual(lines,lid,value):
    chosen=name(value)
    if chosen:
        other=next((l["id"] for l in lines if l["id"]!=lid and name(l.get("transition"))==chosen),None)
        if other:
            raise ValueError(f"「{chosen}」已用于 {other}，同片请换一个转场或保留直切")
        return {**(value if isinstance(value,dict) else {}),"name":chosen,"manual":True}
    return None


def script(doc,kind,chosen_ids=None):
    length = seconds(doc.get("target_duration"))
    design = doc.get("edit_design") or {}
    protected = {design.get("key_line"),*design.get("plain_lines",[])}
    group = style(kind,doc.get("record_mode"))
    used = {name(l.get("transition")) for l in doc.get("lines",[])
            if chosen_ids is not None and l.get("id") not in chosen_ids}
    def apply(i,line):
        if chosen_ids is not None and line.get("id") not in chosen_ids:
            return line
        if not line.get("transition"):
            return line
        clean = {k:v for k,v in line.items() if k!="transition"}
        if not i or (0<length<=SHORT) or line.get("id") in protected:
            return clean
        old = line["transition"]
        chosen = unique(old,used,group)
        if not chosen:
            return clean
        used.add(chosen)
        attrs = {k:v for k,v in old.items() if k!="manual"} if isinstance(old,dict) else {}
        return {**line,"transition":{**attrs,"name":chosen} if attrs else chosen}
    return {**doc,"lines":[apply(i,l) for i,l in enumerate(doc.get("lines",[]))]}


def pick(candidates,duration,group):
    gap = {"vlog":24,"screen":35,"quiet":55}[group]
    cap = min(len(PALETTE[group]),max(1,int(duration/(gap*1.5)))) if duration else len(PALETTE[group])
    result = []
    used = set()
    ordered = sorted(candidates,key=lambda t:(not bool(t.get("manual")),not bool(t.get("why")),t["at"]))
    for row in ordered:
        at = row["at"]
        if len(result)>=cap:
            break
        if at<.5 or (duration and duration-at<.5):
            continue
        if any(abs(t["at"]-at)<gap for t in result):
            continue
        chosen = unique(row.get("name"),used,group)
        if chosen:
            used.add(chosen)
            result.append({**row,"name":chosen})
    return sorted(result,key=lambda t:t["at"])


def timeline(p,sc,tl,chapters,settings,lines,screen):
    override = ((p.get("pkg_over") or {}).get("chapter") or {}).get("transition")
    duration = tl.get("duration",0)
    if override in ("",[]):
        return []
    kind = p.get("video_type")
    if not kind or kind=="auto":
        kind = (sc or {}).get("video_type")
    group = style(kind,"screencast" if screen else p.get("mode"))
    if 0<duration<=SHORT and not override:
        return pick([r for r in lines if r.get("manual")],duration,group)
    raw = settings.get("transition")
    order = raw if isinstance(raw,list) else str(raw or "").split(" / ")
    pool = [name(n) for n in order if name(n)]
    if not pool and duration>SHORT and group!="quiet" and p.get("packaging")!="none":
        pool = list(PALETTE[group])
    # Chapter numbers may be repeated on every spoken sentence.
    marks = [at for i,(key,at) in enumerate(chapters) if at>.5 and (not i or key!=chapters[i-1][0])]
    candidates = [{"at":round(at,2),"name":pool[i%len(pool)],"dur":settings.get("transition_dur")}
                  for i,at in enumerate(marks) if pool]
    explicit = [{**x,"dur":x.get("dur") or settings.get("transition_dur")} for x in lines]
    return pick([*explicit,*candidates],duration,group)


def footage(p,clips,duration):
    preference = ((p.get("pkg_over") or {}).get("chapter") or {}).get("transition")
    if preference in ("",[]) or (duration<=SHORT and not preference):
        return []
    group = style(p.get("video_type","vlog"),p.get("mode"))
    if any(c.get("basis")=="screen" for c in clips):
        group="screen"
    pool = preference if isinstance(preference,list) else [preference] if preference else PALETTE[group]
    def change(a,b):
        return (not a.get("locks") and not b.get("locks")
                and (b.get("transition") or a["source"]!=b["source"] or a.get("basis")!=b.get("basis"))
                and min(x["end"]-x["start"] for x in (a,b))>=.8)
    points = [b for a,b in zip(clips,clips[1:]) if change(a,b)]
    candidates = [{"at":c["start"],"name":c.get("transition") or pool[i%len(pool)],"dur":.35,
                   "why":"导演稿" if c.get("transition") else ""} for i,c in enumerate(points)]
    return pick(candidates,duration,group)
