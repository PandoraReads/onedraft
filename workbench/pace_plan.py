"""Apply one edit clock before source trimming and motion rendering."""
import rhythm
from track_motion import seconds, trigger
from page_state import page_payloads


def page_cues(data,start,clock,quiet):
    """Keep the older cumulative list templates in sync with the edited clock."""
    times=data.get("_item_times")
    if not times or not clock or not clock["beats"]:
        return data
    cues=sorted(set(times+[e[0] for e in data.get("_focus_times",[])]))
    def point(i,t):
        if not t or any(a<=start+t<b for a,b in quiet):
            return t
        left=cues[i-1] if i else 0
        right=cues[i+1] if i+1<len(cues) else data["_shot_seconds"]
        at=rhythm.target(clock,start+t,"motion",start+left+.01,start+right-.01)
        if any(min(at,start+t)<b and max(at,start+t)>=a for a,b in quiet):
            return t
        return round(at-start,4)
    mapped={t:point(i,t) for i,t in enumerate(cues)}
    def resolve(t):
        i=cues.index(t)
        if (i and mapped[cues[i-1]]>=mapped[t]) or (i+1<len(cues) and mapped[cues[i+1]]<=mapped[t]):
            return t
        return mapped[t]
    focuses={"_focus_times":[[resolve(at),idx] for at,idx in data["_focus_times"]]} if "_focus_times" in data else {}
    return {**data,**focuses,"_item_times":[resolve(t) for t in times]}


def lens_cue(cam,delay,start,end,clock):
    if not cam or not clock or cam.get("motion")=="hold" or cam.get("manual"):
        return cam,delay
    stop=end-cam.get("hold_after",0)
    span=min(cam.get("duration",3.4),stop-start-delay)
    if span<.3:
        return cam,delay
    at=rhythm.target(clock,start+delay,"word" if cam.get("trigger_word") else "camera",start,stop-.3)
    finish=rhythm.target(clock,start+delay+span,"camera",at+.3,stop)
    return {**cam,"duration":round(max(.3,finish-at),4)},round(at-start,4)


def project(p,doc,al,tokens):
    if rhythm.setting(p)=="natural":
        return doc,{},{}
    duration=max((a["span_end"] for a in al.values()),default=0)
    clock=rhythm.project_clock(p,duration,tokens,doc,al)
    return align({**doc,"record_mode":p.get("mode")},al,tokens,clock)


def align(doc,al,tokens,clock):
    shots=doc.get("motion_shots",[])
    materials=sorted(doc.get("materials",[]),key=lambda row:seconds(row,al)[0])
    spans={c["id"]:seconds(c,al) for c in materials}
    if not clock or not clock["beats"]:
        return doc,spans,{}
    quiet,key=rhythm.protected(doc,al)
    targets={s.get("target") for s in shots}
    def move(at,kind,low,high):
        t=rhythm.target(clock,at,kind,low,high,any(a<=at<b for a,b in key))
        return at if any(min(at,t)<=b and max(at,t)>=a for a,b in quiet) else t

    def boundary(i,c):
        a,b=spans[c["id"]]
        prev=materials[i-1] if i else None
        if c["id"] in targets or c.get("locks") or c.get("camera"):
            return a
        if prev and abs(spans[prev["id"]][1]-a)<.001:
            if prev["id"] in targets or prev.get("locks") or prev.get("camera"):
                return a
            left=spans[prev["id"]][0]
            delta=min((a-left)*.22,(b-a)*.22)
            return move(a,"picture",max(left+.55,a-delta),min(b-.55,a+delta))
        # No neighbouring clip can absorb an exposed edge on a full-screen voiceover.
        if c.get("mode","full")=="full" and doc.get("record_mode")=="tts":
            return a
        return move(a,"picture",a,b-.6)

    starts=[boundary(i,c) for i,c in enumerate(materials)]
    def interval(i,c):
        end=spans[c["id"]][1]
        adjacent=i+1<len(materials) and abs(spans[materials[i+1]["id"]][0]-end)<.001
        return starts[i],starts[i+1] if adjacent else end
    ranges={c["id"]:interval(i,c) for i,c in enumerate(materials)}
    def timed(shot):
        if shot.get("locks") or shot.get("legacy") or shot.get("layout")=="screen-annotate":
            return shot
        events=shot.get("events",[])
        if not events:
            return shot
        times=[trigger(e,al,tokens) for e in events]
        def event(e,t):
            if "offset" in e or e.get("manual"):
                return e
            line=al[e["at"]]
            neighbors=[abs(t-s) for s in times if abs(t-s)>.001]
            margin=min(neighbors,default=1)*.45
            at=move(t,"word" if e.get("word") else "motion",max(line["start"],t-margin),
                    min(line["span_end"]-.16,t+margin))
            if not rhythm.moved(at,t):
                return e
            return {**{k:v for k,v in e.items() if k!="word"},"offset":round(at-line["start"],4)}
        return {**shot,"events":[event(e,t) for e,t in zip(events,times)]}
    updated=[timed(s) for s in shots]
    changes=sum(a!=b for s,t in zip(shots,updated) for a,b in zip(s.get("events",[]),t.get("events",[])))
    def entrance(s):
        a,b=seconds(s,al)
        return move(a,"motion",a,b-.7),b
    resumed={s.get("resume") for s in shots}
    entrances={s["id"]:entrance(s) for s in shots if not s.get("events") and not s.get("locks")
               and not s.get("legacy") and not s.get("resume") and s["id"] not in resumed
               and s.get("layout")!="screen-annotate" and s.get("mode") in ("overlay","inset")}
    extra=sum(rhythm.moved(seconds(s,al)[0],entrances[s["id"]][0]) for s in shots if s["id"] in entrances)
    return {**doc,"motion_shots":updated},{**ranges,**entrances},{"动效":changes+extra,"素材":sum(
        rhythm.moved(spans[k][0],r[0]) for k,r in ranges.items())}


def footage_clock(P,pid,p,times,force=False):
    if rhythm.setting(p)=="natural":
        return None
    import cut_index
    def track(s):
        dur=s["end"]-s["start"]
        data=rhythm.music_span(cut_index.raw(P,pid,s["source"]),dur,s["in"],force=force)
        return {**data,**rhythm.metadata(data,-s["start"],s["end"]),
                **{k:[round(t+s["start"],4) for t in data[k]] for k in ("beats","accents")}}
    audio=[track(s) for s in times["sounds"] if s["role"]=="music" and s["volume"]>0]
    def merged(key):
        return sorted({t for d in audio for t in d[key]})
    words=[{**t,"end":t["start"]+.24} for t in times["words"]]
    c=rhythm.clock(p,times["duration"],merged("beats"),words,merged("accents"))
    return {**c,"downbeats":merged("downbeats"),"engine":" / ".join(sorted({d["engine"] for d in audio})),
            "bpm":audio[0]["bpm"] if audio and len({d["bpm"] for d in audio})==1 else 0,
            "sections":sorted([s for d in audio for s in d["sections"]],key=lambda s:s["start"])}


def footage(times,doc,clock,canvas=(1920,1080)):
    if not clock:
        return times
    rows=times["clips"]
    sounds=times["sounds"]
    anchors={s["anchor"] for s in sounds if s["role"]!="effect"}
    def flexible(c):
        return (c.get("basis","scene")=="scene" and not c["volume"] and not c.get("locks")
                and not any(c.get(k) for k in ("caption","voice","lines","transition"))
                and .35<c["speed"]<4.5 and c["end"]-c["start"]>=.85)
    def edge(a,b):
        at=b["start"]
        if not flexible(a) or not flexible(b) or b["id"] in anchors or clock["basis"]!="配乐强拍":
            return at
        drift=min(at-a["start"],b["end"]-at)*.10
        t=rhythm.target(clock,at,"picture",at-drift,at+drift)
        return round(round(t*30)/30,6) if t!=at else at
    edges=[0]+[edge(a,b) for a,b in zip(rows,rows[1:])]+[times["duration"]]
    def fit(i,c):
        a,b=edges[i:i+2]
        if (a,b)==(c["start"],c["end"]):
            return c
        return {**c,"start":a,"end":b,"speed":(c["out"]-c["in"])/(b-a)}
    clips=[fit(i,c) for i,c in enumerate(rows)]
    aligned={c["id"]:{"start":c["start"],"span_end":c["end"]} for c in clips}
    locked={c["id"] for c in rows if c.get("locks")}
    def protect(s):
        ids=[c["id"] for c in rows]
        span=ids[ids.index(s["from"]):ids.index(s["to"])+1]
        return {**s,"locks":True} if locked.intersection(span) else s
    shots=[protect(s) for s in doc.get("motions",[])]
    motion,ranges,counts=align({"lines":clips,"motion_shots":shots},aligned,times["words"],clock)
    payloads=page_payloads(motion,aligned,times["words"],canvas)
    def audio(s):
        if s["role"]!="effect" or s["anchor"] in locked:
            return s
        a,b=s["start"],s["end"]
        at=rhythm.target(clock,a,"sound",0,times["duration"]-(b-a))
        return {**s,"start":at,"end":at+(b-a)} if at!=a else s
    updated=[audio(s) for s in sounds]
    changes={**counts,"素材":sum(a["start"]!=b["start"] for a,b in zip(rows,clips)),
             "音效":sum(a!=b for a,b in zip(sounds,updated))}
    return {**times,"clips":clips,"sounds":updated,"payloads":payloads,"entrances":ranges,
            "rhythm":{**clock,"changes":changes,"aligned":sum(changes.values())}}
