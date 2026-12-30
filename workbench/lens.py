"""Validated object-relative framing shared by preview and editable media tracks."""
import math

MOVES=("hold","push_in","pull_out","pan_left","pan_right","pan_up","pan_down","reveal","rack_focus")
PROFILES={
    "spring":("peach","variety","weekend"),
    "snap":("swiss","typewriter","dispatch","shapes"),
    "settle":("console","focus","practice"),
    "coast":("night","story","column"),
    "float":("watercolor","glass","vlog"),
    "damped":("tutorial","sandbox","explain","verdict"),
}


def movement(pack):
    return next((key for key,ids in PROFILES.items() if str(pack).removeprefix("od-") in ids),"smooth")


def check(cam):
    if (not isinstance(cam,dict) or set(cam)-{"motion","focus","duration","trigger_word","hold_after","reason","easing","scale"}
        or cam.get("motion") not in MOVES or cam.get("easing","smooth") not in ("linear","smooth","soft")):
        raise ValueError("镜头动作或缓动无效")
    def number(x,lo,hi):
        return type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi
    point=cam.get("focus",[.5,.5])
    if not isinstance(point,list) or len(point)!=2 or not all(number(x,0,1) for x in point):
        raise ValueError("镜头中心需要两个 0 到 1 的坐标")
    for key,lo,hi in (("duration",.15,600),("hold_after",0,600),("scale",1,2.2)):
        if key in cam and not number(cam[key],lo,hi):
            raise ValueError("镜头时长或倍率超出范围")
    if any(not isinstance(cam.get(k,""),str) or len(cam.get(k,""))>200 for k in ("reason","trigger_word")):
        raise ValueError("镜头触发词或原因无效")


def offset(cam,text,tokens,start,end):
    word=cam.get("trigger_word","")
    if not word:
        return 0
    chars=[(c.lower(),t["start"]) for t in tokens if start<=t["start"]<end for c in t.get("t","") if c.isalnum()]
    needle="".join(c.lower() for c in word if c.isalnum())
    pos="".join(c for c,t in chars).find(needle)
    return max(0,chars[pos][1]-start) if needle and pos>=0 else end-start


def filter_for(cam,w,h,duration,start=0):
    if not cam:
        return ""
    check(cam)
    move=cam["motion"]
    span=min(cam.get("duration",3.4),duration-start-cam.get("hold_after",0))
    if move=="hold" or span<.15:
        return ""
    if move=="reveal":
        return f",eq=brightness='-.34*max(0,1-(t-{start})/{min(span,.65)})':eval=frame:enable='gte(t,{start})'"
    if move=="rack_focus":
        return f",gblur=sigma=5:enable='between(t,{start},{start+span*.25})',gblur=sigma=2:enable='between(t,{start+span*.25},{start+span*.55})'"
    u=f"clip((on-{round(start*30)})/{max(1,round(span*30)-1)},0,1)"
    p={"smooth":f"(.5-.5*cos(PI*{u}))","soft":f"(1-pow(1-{u},3))","linear":u}[cam.get("easing","smooth")]
    dx=round(cam.get("scale",1.13)-1,4)
    z=f"1+{dx}*{p}" if move=="push_in" else f"1+{dx}*(1-{p})" if move=="pull_out" else str(1+dx)
    x,y=cam.get("focus",[.5,.5])
    x={"pan_right":p,"pan_left":f"(1-{p})"}.get(move,x)
    y={"pan_down":p,"pan_up":f"(1-{p})"}.get(move,y)
    return (f",scale={w*2}:{h*2},zoompan=z='{z}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}'"
            f":d=1:s={w}x{h}:fps=30")
