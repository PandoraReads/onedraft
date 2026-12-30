"""Presenter styling and one continuous animation clock for preview and export."""
import re
from bisect import bisect_left

# Fraction of the phase, horizontal/vertical travel in window heights, scale.
REST = (0,0,1)
ENTER = {
    "none": ((0,*REST),(1,*REST)),
    "fade": ((0,*REST),(1,*REST)),
    "rise": ((0,0,.23,1),(.36,0,.075,1),(.72,0,.014,1),(1,*REST)),
    "slide": ((0,.36,0,1),(.32,.14,0,1),(.65,.025,0,1),(1,*REST)),
    "drop": ((0,0,-.25,1),(.46,0,-.04,1),(.7,0,.018,1),(1,*REST)),
    "zoom": ((0,0,0,.76),(.42,0,0,.935),(.78,0,0,.99),(1,*REST)),
    "pop": ((0,0,.07,.65),(.3,0,.01,.96),(.52,0,0,1.045),(.77,0,0,.99),(1,*REST)),
}
EXIT = {
    "none": ENTER["none"], "fade": ENTER["fade"],
    "sink": ((0,*REST),(.4,0,.018,1),(.7,0,.06,1),(1,0,.16,1)),
    "slide": ((0,*REST),(.48,.04,0,1),(1,.28,0,1)),
    "shrink": ((0,*REST),(.45,0,0,.97),(1,0,0,.78)),
}
DEFAULTS = dict(shape="roundrect", corner="br", size_px=360, margin_px=48, round_corner=32,
                border_px=0,border_color="#FFFFFF",shadow_color="#172236",shadow_opacity=0,
                shadow_blur=24,shadow_y=10,anim_in="none",anim_out="none",in_ms=420,out_ms=240)
CORNERS = ("tl","tc","tr","bl","bc","br")
OPTIONS = {"corner":CORNERS,"portrait_corner":CORNERS,"shape":("circle","roundrect"),
           "anim_in":tuple(ENTER),"anim_out":tuple(EXIT)}
LIMITS = {"size_px":(160,740),"margin_px":(0,160),"round_corner":(0,100),"border_px":(0,24),
          "shadow_opacity":(0,100),"shadow_blur":(0,64),"shadow_y":(-36,48),
          "in_ms":(100,1200),"out_ms":(100,1200),"ratio":(.45,1.5),"face_dy":(-1000,1000)}


def validate(cfg):
    if not isinstance(cfg,dict):
        raise ValueError("小窗设置格式有误")
    for key,value in cfg.items():
        if key in OPTIONS:
            ok = value in OPTIONS[key]
        elif key in LIMITS:
            lo,hi = LIMITS[key]
            ok = type(value) in (int,float) and lo<=value<=hi
        elif key in ("border_color","shadow_color"):
            ok = isinstance(value,str) and re.fullmatch(r"#[0-9a-fA-F]{6}",value)
        elif key=="on_broll":
            ok = type(value) is bool
        else:
            ok = False
        if not ok:
            raise ValueError("请检查口播小窗参数 "+str(key)[:30])


def resolve(base,override,tall):
    """Old or imported packages may not have any of the decoration settings."""
    fallback = {**DEFAULTS,"size_px":420 if tall else 360}
    preset = {k:v for k,v in (base or {}).items() if k in (*DEFAULTS,"ratio","face_dy") and v is not None}
    if tall and (base or {}).get("portrait_corner"):
        preset = {**preset,"corner":base["portrait_corner"]}
    config = {**fallback,**preset,**override}
    validate(config)
    return config


def runs(base, spans):
    result = []
    for span in sorted(spans,key=lambda s:s[0]):
        start,end = span[:2]
        override = span[2] if len(span)>2 and isinstance(span[2],dict) else {}
        cfg = {**base,**override}
        if result and start<=result[-1][1]+.0005 and cfg==result[-1][2]:
            result[-1]=(result[-1][0],max(end,result[-1][1]),cfg)
        else:
            start = max(start,result[-1][1] if result else 0)
            if start<end:
                result.append((start,end,cfg))
    return result


def frames(cfg,length):
    """Seconds, x, y, scale and alpha. Reserve a steady middle even on short shots."""
    entry,exit_ = cfg.get("anim_in","none"),cfg.get("anim_out","none")
    intro = min(length*.44,cfg.get("in_ms",420)/1000)
    outro = min(length*.36,cfg.get("out_ms",240)/1000)
    direction = -1 if cfg.get("corner","br").endswith("l") else 1

    def phase(points,start,span,kind,reverse):
        for u,x,y,scale in points:
            alpha = (1-u if reverse else u) if kind!="none" else 1
            yield (round(start+span*u,7),direction*x,y,scale,alpha)
    return [*phase(ENTER[entry],0,intro,entry,False),*phase(EXIT[exit_],length-outro,outro,exit_,True)]


def sample(points,time):
    idx = bisect_left([p[0] for p in points],time)
    if not idx or idx==len(points):
        return points[0 if not idx else -1]
    a,b=points[idx-1:idx+1]
    fraction=(time-a[0])/(b[0]-a[0])
    return (time,*(x+(y-x)*fraction for x,y in zip(a[1:],b[1:])))


def schema():
    return {"defaults":DEFAULTS,"enter":ENTER,"exit":EXIT,"limits":LIMITS}
