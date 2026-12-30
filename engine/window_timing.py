"""Validate exported presenter tracks against the requested shot, in timeline time."""
from bisect import bisect_right
from math import isclose

from window_style import runs

_US = 1_000_000


def _fail(at, reason):
    raise ValueError(f"小窗校验失败（成片第 {at:.3f} 秒）：{reason}")


def _interval(seg):
    target=seg["target_timerange"]
    return target["start"],target["start"]+target["duration"]


def _curves(seg):
    """Reconstruct playback times independently using the saved source in-point and speed."""
    source=seg["source_timerange"]
    start,end=_interval(seg)
    speed=seg.get("speed",1)
    if speed<=0 or abs((end-start)*speed-source["duration"])>5:
        _fail(start/_US,"素材时长与播放速度不匹配")
    curves={}
    for group in seg.get("common_keyframes",[]):
        rows=[]
        for key in group["keyframe_list"]:
            delta=key["time_offset"]-source["start"]
            if not 0<=delta<=source["duration"]:
                _fail(start/_US,"关键帧超出原片截取范围")
            at=(start+delta/speed)/_US
            if rows and at<=rows[-1][0]:
                _fail(at,"关键帧时间重复或倒序")
            rows.append((at,key["values"][0]))
        curves[group["property_type"]]=rows
    return curves


def _alpha(seg,keys,at):
    if not keys:
        return seg.get("clip",{}).get("alpha",1)
    i=bisect_right(keys,(at,float("inf")))
    if not i or i==len(keys):
        return keys[0 if not i else -1][1]
    (a,x),(b,y)=keys[i-1:i+1]
    return x+(y-x)*(at-a)/(b-a)


def _check_segment(seg,shot,curves):
    a,b,cfg=shot
    start,end=(v/_US for v in _interval(seg))
    if seg.get("visible") is False:
        _fail(start,"人物或边框被隐藏")
    # Verify every linear interval, including cuts made inside an entrance or exit.
    intro=min((b-a)*.44,cfg.get("in_ms",420)/1000) if cfg.get("anim_in","none")!="none" else 0
    outro=min((b-a)*.36,cfg.get("out_ms",240)/1000) if cfg.get("anim_out","none")!="none" else 0
    keys=curves.get("KFTypeAlpha",[])
    for at in (start,end,a+intro,b-outro,(a+b)/2,*(t for t,_ in keys)):
        if start<=at<=end:
            expected=max(0,min(1,(at-a)/intro if intro else 1,(b-at)/outro if outro else 1))
            if not isclose(_alpha(seg,keys,at),expected,abs_tol=.002):
                _fail(at,"透明度偏离入退场时间，讲解期间应保持可见")


def _pair(video,frame,shot,masks):
    at=_interval(video)[0]/_US
    if not masks.intersection(video.get("extra_material_refs",[])):
        _fail(at,"人物缺少原生蒙版")
    person=_curves(video)
    _check_segment(video,shot,person)
    cfg=shot[2]
    if not frame:
        if cfg.get("border_px") or cfg.get("shadow_opacity"):
            _fail(at,"边框或阴影未覆盖人物片段")
        return
    trim=_curves(frame)
    _check_segment(frame,shot,trim)
    for prop in set(person)|set(trim):
        p,t=person.get(prop,[]),trim.get(prop,[])
        if len(p)!=len(t) or any(abs(x[0]-y[0])>.00001 for x,y in zip(p,t)):
            _fail(at,"人物与边框关键帧未同步")


def check(tl,doc):
    """Both compiler and delivery check the actual native tracks, including external cameras."""
    base=tl.get("aroll") or []
    sources=[base] if isinstance(base,dict) else base
    main=[span for ar in sources for span in runs(ar.get("pip") or {},ar.get("pip_spans") or [])]
    extra=[(ov["start"],ov["end"],ov["presenter"]) for ov in tl.get("overlays",[]) if ov.get("presenter")]
    masks={mask["id"] for table in ("common_mask","masks") for mask in doc.get("materials",{}).get(table,[])}
    layers={t.get("name"):t.get("segments",[]) for t in doc.get("tracks",[]) if t.get("type")=="video"}
    for shots,name,rim in ((main,"口播小窗","小窗装饰"),(extra,"口播小窗素材","小窗素材装饰")):
        if not shots:
            continue
        clips=layers.get(name,[])
        frames={_interval(seg):seg for seg in layers.get(rim,[])}
        for video in clips:
            start,end=_interval(video)
            shot=next((s for s in shots if s[0]*_US<=start+2 and end<=s[1]*_US+2),None)
            if shot is None:
                _fail(start/_US,"人物片段超出指定时间")
            _pair(video,frames.pop((start,end),None),shot,masks)
        if frames:
            _fail(min(frames)[0]/_US,"边框缺少同一时段的人物")
        if not clips:
            _fail(shots[0][0],"缺少人物画面")
