"""Editorial chapters are independent from the on-screen navigation bar."""
import hashlib
import json
import re
from pathlib import Path


def seconds(value):
    if isinstance(value,(int,float)):
        return value
    text = str(value or "").strip()
    if re.fullmatch(r"\d+:\d{1,2}",text):
        m,s = map(int,text.split(":"))
        return 60*m+s
    match = re.fullmatch(r"(?:(\d+(?:\.\d+)?)\s*(?:分钟|分|min))?\s*(\d+(?:\.\d+)?)?\s*(?:秒|s)?",text)
    return (60*float(match[1] or 0)+float(match[2] or 0)) if match else 0


def enabled(project,script,duration):
    override = ((project.get("pkg_over") or {}).get("chapter") or {}).get("style")
    if override in ("top-bar","top_bar","none"):
        return override!="none"
    kind = project.get("video_type")
    if not kind or kind=="auto":
        kind = (script or {}).get("video_type")
    return kind=="tutorial" and duration>180


def plan(doc,kind):
    length = seconds(doc.get("target_duration"))
    # A standalone chapter-bar shot would show navigation only within that shot.
    def clean(line):
        v=line.get("visual") or {}
        if v.get("layout")=="chapter-bar":
            return {**line,"visual":{"type":"aroll",**({"title":v["title"]} if v.get("title") else {})}}
        return line
    result = {**doc,"chapter_bar":{"enabled":enabled({"video_type":kind},doc,length),
                                  "estimated_seconds":length,"mode":"auto"},
              "lines":[clean(line) for line in doc.get("lines",[])]}
    if "motion_shots" in doc:
        result = {**result,"motion_shots":[s for s in doc["motion_shots"] if s.get("layout")!="chapter-bar"]}
    return result


def ranges(script,marks,duration):
    """Start the opening chapter at frame zero. Keep only ordered, timed sections."""
    names = (script or {}).get("chapters") or []
    if not names or duration<=0:
        return []
    cues = [(1,0)]
    for k,t in sorted(marks,key=lambda item:item[1]):
        index = int(k) if str(k).isdigit() else 0
        if cues[-1][0]<index<=len(names) and cues[-1][1]<t<duration:
            cues.append((index,t))
    return [(str(names[k-1]),start,end) for (k,start),(_,end) in zip(cues,[*cues[1:],(0,duration)])]


def _header_only(path):
    # Some browser captures repeat the fixed header near the bottom of the viewport.
    from PIL import Image
    with Image.open(path) as image:
        upper=image.crop((0,0,image.width,image.height//5)).convert("RGBA")
        if upper.getchannel("A").getextrema()[0] or not upper.getchannel("A").getbbox():
            raise ValueError("章节条缺少透明背景或内容，请重新渲染版式")
        clean=Image.new("RGBA",image.size)
        clean.paste(upper,(0,0))
    clean.save(path)


def prepare(P,pid,p,script,marks,duration):
    if not enabled(p,script,duration):
        return []
    parts = ranges(script,marks,duration)
    if not parts:
        return []
    names=[row[0] for row in parts]
    css,aspect=P._style_css(p),p["aspect"]
    folder=P.W(pid)/"layouts"
    folder.mkdir(exist_ok=True)
    token=json.dumps([Path(css).read_text(),aspect,names,"header-alpha-v2"],ensure_ascii=False)
    signature=hashlib.sha256(token.encode()).hexdigest()[:20]
    stamp=folder/"chapter.sig"
    cached=stamp.is_file() and stamp.read_text()==signature
    if not cached:
        stamp.unlink(missing_ok=True)
    layers=[]
    for i,(_,start,end) in enumerate(parts,1):
        dest=folder/f"chapter_{i}.png"
        if not cached or not dest.is_file() or not dest.stat().st_size:
            P.snapshot_layout("chapter-bar",css,aspect,{"chapters":names,"current":i,"bg":"transparent"},str(dest))
            _header_only(dest)
        if not dest.is_file() or not dest.stat().st_size:
            raise ValueError("章节条生成不完整，请重新渲染版式")
        layers.append((dest,start,end))
    if not cached:
        stamp.write_text(signature,encoding="utf-8")
    return layers
