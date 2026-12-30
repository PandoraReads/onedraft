"""Resolve presenter placement once on the cut clock for preview and Jianying."""
import math

from caption_flow import width
from face_samples import detect, protect, source_time
from preview_window import geometry
from window_art import center
from window_style import runs


def intersects(a,b):
    return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]


def active(zones,start,end):
    return [r for a,b,r in zones if a<end and b>start]


def window(cfg,canvas):
    w,h,*_=geometry(cfg,canvas,canvas,1)
    x,y=center(cfg,canvas,w,h)
    return {"x":round(x-w/2),"y":round(y-h/2),"w":w,"h":h}


def rect(win,canvas,cfg):
    w,h=canvas
    pad=max(18,cfg.get("border_px",0)+cfg.get("shadow_blur",0),win["h"]*.09)
    x,y=win["x"],win["y"]
    return [(x-pad)/w,(y-pad)/h,(x+win["w"]+pad)/w,(y+win["h"]+pad)/h]


def title_intervals(titles):
    spans=[]
    for t in sorted(titles,key=lambda x:x["start"]):
        if t.get("kw"):
            continue
        a,b=t["start"],t["end"]
        if spans and spans[-1][1]+.45>=a:
            spans[-1]=(spans[-1][0],max(spans[-1][1],b))
        else:
            spans.append((a,b))
    return spans


def split(a,b,cfg,intervals,canvas):
    corner=cfg.get("corner","br")
    if not corner.startswith("t"):
        return [(a,b,cfg)]
    times=sorted({a,b,*[t for pair in intervals for t in pair if a<t<b]})
    down={**cfg,"corner":"b"+corner[1:]}
    # Large lower windows can still reach a heading even after changing corner.
    safe=rect(window(down,canvas),canvas,down)[1]>.3
    for_title=lambda s,e:any(t<e and u>s for t,u in intervals)
    return [(s,e,down if for_title(s,e) else cfg) for s,e in zip(times,times[1:])
            if (safe or not for_title(s,e)) and e-s>=.04]


def position_windows(tl,canvas):
    base=tl.get("aroll",{})
    intervals=title_intervals(tl.get("titles",[]))
    if not intervals:
        return tl
    def main(span):
        a,b=span[:2]
        cfg={**base.get("pip",{}),**(span[2] if len(span)>2 else {})}
        parts=split(a,b,cfg,intervals,canvas)
        if parts==[(a,b,cfg)]:
            return [span]
        original=span[2] if len(span)>2 else {}
        return [[s,e,{**original,"corner":c["corner"]}] for s,e,c in parts]
    def external(ov):
        if not ov.get("presenter"):
            return [ov]
        a,b=ov["start"],ov["end"]
        parts=split(a,b,ov["presenter"],intervals,canvas)
        if parts==[(a,b,ov["presenter"])]:
            return [ov]
        return [{**ov,"presenter":c,"window":window(c,canvas),"start":s,"end":e,
                 "source_start":round(ov.get("source_start",0)+s-a,6)} for s,e,c in parts]
    spans=[part for span in base.get("pip_spans",[]) for part in main(span)]
    return {**tl,"aroll":{**base,"pip_spans":spans},
            "overlays":[part for o in tl.get("overlays",[]) for part in external(o)]}


def zones_for(tl,canvas,speaker,path,cuts):
    base=tl.get("aroll",{})
    duration=tl["duration"]
    zones=[(a,b,rect(window(cfg,canvas),canvas,cfg))
           for a,b,cfg in runs(base.get("pip",{}),base.get("pip_spans",[]))]
    zones += [(o["start"],o["end"],rect(o["window"],canvas,o["presenter"]))
              for o in tl.get("overlays",[]) if "presenter" in o and o.get("window")]
    if not speaker or base.get("hide_video"):
        return zones
    # A sentence may cross a retimed cut, a camera change or the edge of a window.
    covers=[(o["start"],o["end"]) for o in tl.get("overlays",[])
            if not o.get("window") and o.get("blend","normal")=="normal"
            and (o.get("track") in ("录屏","素材","版式","B-roll","隐藏口播")
                 or o.get("track","").startswith("动效 "))]
    marks={0,duration}
    for a,b in [*covers,*[(a,b) for a,b,_ in zones]]:
        marks.update([a,b])
    end=0
    for cut in cuts:
        end+=(cut["src_end"]-cut["src_start"])/cut.get("speed",1)
        if .04<end<duration-.04:
            marks.add(end)
    ordered=sorted(x for x in marks if 0<=x<=duration)
    need_auto=bool(tl.get("sticker_auto",{}).get("density") not in (None,"off"))
    times=[(t["start"],t["end"]) for t in tl.get("titles",[])]
    times+=[(s["at"],s["at"]+float(s.get("dur",1.6))) for s in tl.get("stickers",[])]
    intervals=[]
    for a,b in zip(ordered,ordered[1:]):
        if active(zones,a,b) or any(x<=a and b<=y for x,y in covers):
            continue
        n=max(1,math.ceil((b-a)/.65))
        for i in range(n):
            start,stop=a+(b-a)*i/n,a+(b-a)*(i+1)/n
            if need_auto or any(t<stop and u>start for t,u in times):
                intervals.append((start,stop))
    samples=[source_time(cuts,(a+b)/2) for a,b in intervals]
    faces=[]
    for i in range(0,len(samples),100):
        batch=samples[i:i+100]
        data=detect(path,batch,canvas[0]/canvas[1])
        faces.extend(data if len(data)==len(batch) else [[] for _ in batch])
    for (a,b),boxes in zip(intervals,faces):
        zoom=max([1]+[max(float(s.get(k,1)) for k in ("scale","from","to"))
                      for s in base.get("camera_spans",[]) if s["start"]<b and s["end"]>a])
        bounds=[protect(box,zoom) for box in boxes] or [[.22,.21,.78,.61]]
        zones.extend((a,b,r) for r in bounds)
    return zones


def title(row,canvas,blocked):
    from native_titles import PRESETS
    w,h=canvas
    base=PRESETS.get(row.get("preset"),PRESETS["撞色描边"])
    font=float(row.get("size") or base["size"]*(.75 if w>h else 1))
    lines=str(row["text"]).splitlines() or [""]
    cols=max(1,max(width(x) for x in lines))
    for factor in (1,.86,.7,.55):
        size=min(font*factor,135/cols)
        dx=min(.47,(cols+.6)*size/300)
        dy=(len(lines)+.42)*size*w/(320*h)+.012
        for y in (row.get("y",265)/h,.14,.635,.735,.82,.09,.26,.47,.91):
            for x in (.5,dx+.035,.965-dx):
                bounds=[x-dx,y-dy,x+dx,y+dy]
                if bounds[1]<.035 or bounds[3]>.965 or any(intersects(bounds,r) for r in blocked):
                    continue
                return {**row,"x":round(x*w),"y":round(y*h),"bounds":bounds,
                        **({"size":size} if size!=font else {})}
    return None


def plan(tl,canvas,speaker,path,cuts):
    view=position_windows(tl,canvas)
    zones=zones_for(view,canvas,speaker,path,cuts)
    if not zones:
        return view
    titles=[]
    excluded=list(zones)
    if any(o.get("track")=="章节条" for o in view.get("overlays",[])):
        excluded.append((0,view["duration"],[0,0,1,.095]))
    for key in ("captions","captions_bi"):
        cap=view.get(key)
        if cap and cap.get("src"):
            y=.69 if canvas[1]>canvas[0] else .88
            if cap.get("y_ui") is not None:
                n=float(cap["y_ui"])
                y=.5-(n/canvas[1] if abs(n)>2 else n)/2
            excluded.append((0,view["duration"],[0,y-.05,1,y+.05]))
    for row in sorted(view.get("titles",[]),key=lambda t:bool(t.get("kw"))):
        a,b=row["start"],row["end"]
        placed=title(row,canvas,active(excluded,a,b))
        if placed:
            titles.append(placed)
            excluded.append((a,b,placed["bounds"]))
    return {**view,"titles":sorted(titles,key=lambda r:r["start"]),"presenter_zones":zones,
            "sticker_exclusions":excluded[len(zones):]}


def sticker(tl,start,end,pos,scale):
    blocked=active(tl.get("presenter_zones",[]),start,end)
    if not blocked:
        return (*pos,scale)
    blocked+=active(tl.get("sticker_exclusions",[]),start,end)
    for size in (min(scale,.46),min(scale,.29),min(scale,.19)):
        margin=size*.5+.02
        for px,py in (pos,(-pos[0],pos[1]),(.58,.56),(-.58,.56),(.71,0),(-.71,0),
                      (.7,-.44),(-.7,-.44),(0,.68),(0,-.5)):
            x,y=(px+1)*.5,(1-py)*.5
            bounds=(x-margin,y-margin,x+margin,y+margin)
            if min(x,y,1-x,1-y)>=margin and not any(intersects(bounds,r) for r in blocked):
                return px,py,size
    return None
