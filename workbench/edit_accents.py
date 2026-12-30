"""Offline highlights for a centered presenter, plus the shared transition palette."""
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile

TRANSITIONS = (
    "叠化","叠加","模糊","横向模糊","渐变擦除","泛白","泛光","白光快闪",
    "推近","拉远","左移","右移","上移","下移","弹跳","开幕",
    "向左擦除","向右擦除","向上擦除","向下擦除","横向分割","斜向分割","矩形分割","圆形遮罩",
    "翻页","上下翻页","撕纸拉屏","水墨","画笔擦除","复古放映","故障拼贴","百叶窗",
)
# Keep the speaker's face and lower captions clear. These overlays do not use face tracking.
RETIRED = frozenset(("聚焦取景框","漫画冲击线","手绘强调线","科技扫描线"))
LOCAL = {
    "灵感闪光": ("发现|灵感|想到|原来|终于|窍门|惊喜", ("result","insight")),
    "疑问跳点": ("为什么|什么情况|怎么会|难道|吗|？", ("question",)),
}
# Keep the original cache keys so an existing project never plays another animation.
CACHE_ID = {"灵感闪光":2,"疑问跳点":4}


def matches(line):
    text = line.get("text") or ""
    return [name for name,(pattern,roles) in LOCAL.items()
            if re.search(pattern,text,re.I) or line.get("role") in roles]


def diversify(doc, cached, pinned=()):
    """Called only as part of writing a new script. Never add extra beats here."""
    if doc.get("record_mode","talking") != "talking":
        return doc
    def choose(line, used):
        fx = line.get("aroll_fx")
        name = fx.get("name") if isinstance(fx,dict) else fx
        if (not isinstance(name,str) or not name or name in pinned
                or (line.get("visual") or {}).get("type","aroll")!="aroll"):
            return line
        available = name in LOCAL or name in cached
        if available and name not in used:
            return line
        alt = next((n for n in matches(line) if n not in used),None)
        if alt:
            return {**line,"aroll_fx":{**fx,"name":alt} if isinstance(fx,dict) else alt}
        if available:
            return line
        return {k:v for k,v in line.items() if k!="aroll_fx"}
    lines = []
    used = set()
    for line in doc.get("lines",[]):
        item = choose(line,used)
        lines.append(item)
        fx = item.get("aroll_fx")
        name = fx.get("name") if isinstance(fx,dict) else fx
        if isinstance(name,str):
            used.add(name)
    return {**doc,"lines":lines}


def frame(name,w,h,t):
    from PIL import Image,ImageDraw
    img = Image.new("RGBA",(w,h))
    draw = ImageDraw.Draw(img)
    k = min(w,h)
    a = int(240*min(1,t*9,(1-t)*4))
    if a<=0:
        return img
    gold,white = (255,192,59,a),(255,253,246,a)
    cx,cy = w*.5,h*.398
    x = min(w*.37,k*.42)
    enter = 1-(1-min(1,t*3))**3
    def stroke(points,color,width=.007):
        draw.line(points,fill=color,width=max(1,round(k*width)),joint="curve")
    for side in (-1,1):
        if name=="灵感闪光":
            for i in range(3):
                px = cx+side*(x-k*.047*(i%2))
                py = cy+k*((i-1)*.125-.085*t-.075)
                r = k*(.038 if i==1 else .024)*enter*(1+.4*math.sin(10*t+i+side))
                draw.polygon([(px+r*math.cos(j*math.pi/4)*(1 if j%2==0 else .29),
                               py+r*math.sin(j*math.pi/4)*(1 if j%2==0 else .29)) for j in range(8)],
                             gold if i==1 else white)
        elif name=="疑问跳点":
            px = cx+side*(x-.04*k)
            py = cy-.18*k+.024*k*math.sin(9*t+side)
            r = k*.047*enter
            stroke([(px+r*math.cos(i*.12),py+r*math.sin(i*.12)) for i in range(27,66)]
                   +[(px,py+1.46*r)],gold if side==1 else white,.014)
            draw.ellipse((px-r*.2,py+r*1.8,px+r*.2,py+r*2.2),white)
    return img


def render(folder,name,aspect):
    width,height = {"16x9":(1280,720),"9x16":(720,1280),"3x4":(720,960),"1x1":(720,720)}[aspect]
    folder = Path(folder)/"presenter_accents"
    if folder.is_symlink():
        raise ValueError("人物强调素材目录无效")
    folder.mkdir(parents=True,exist_ok=True)
    path = folder/f"accent-v1-{aspect}-{CACHE_ID[name]}.mov"
    if path.is_symlink():
        raise ValueError("人物强调素材路径无效")
    if path.is_file() and path.stat().st_size:
        return path
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        dest = Path(tmp)/"accent.mov"
        cmd = ["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{width}x{height}",
               "-r","30","-i","pipe:0","-c:v","prores_ks","-profile:v","4444","-qscale:v","10",
               "-alpha_bits","8","-pix_fmt","yuva444p10le","-threads","3",str(dest)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            with proc.stdin as pipe:
                for i in range(27):
                    pipe.write(frame(name,width,height,i/26).tobytes())
            if proc.wait():
                raise RuntimeError(f"无法生成口播强调效果「{name}」")
        os.replace(dest,path)
    return path


def compose(tl,folder,relative):
    effects = [x for x in tl.get("effects",[]) if x.get("name") not in RETIRED]
    if len(effects)!=len(tl.get("effects",[])):
        tl = {**tl,"effects":effects}
    local = sorted((f for f in effects if f["name"] in LOCAL),key=lambda f:f["start"])
    if not local:
        return tl
    base = tl.get("aroll",{})
    covers = [(s[0],s[1]) for s in base.get("pip_spans",[])]
    covers += [(o.get("start",0),o.get("end",tl["duration"])) for o in tl.get("overlays",[])
               if o.get("presenter") or (not o.get("window") and o.get("blend","normal")=="normal"
               and (o.get("track") in ("隐藏口播","录屏","素材","版式","B-roll")
                    or o.get("track","").startswith("动效 ")))]
    overlays = []
    for i,fx in enumerate(local):
        start = max(0,fx["start"])
        end = min(round(start+.9,4),fx["end"],tl["duration"],
                  local[i+1]["start"] if i+1<len(local) else tl["duration"])
        if base.get("hide_video") or end-start<.2 or any(a<end and b>start for a,b in covers):
            continue
        path = render(folder,fx["name"],tl["canvas"])
        overlays.append({"src":relative(path),"track":"人物强调","blend":"alpha",
                         "start":start,"end":end,"why":fx.get("why",""),"accent":fx["name"]})
    return {**tl,"overlays":[*tl.get("overlays",[]),*overlays],
            "effects":[f for f in effects if f["name"] not in LOCAL]}
