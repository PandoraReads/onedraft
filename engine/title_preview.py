"""Lightweight ASS proxy for native title sizing and timing."""
import re

from native_titles import PRESETS


def color(value):
    return "&H"+value[5:7]+value[3:5]+value[1:3]+"&"


def dialogue(row,width,height,ts):
    base=PRESETS.get(row.get("preset")) or PRESETS["撞色描边"]
    txt=str(row["text"]).replace("\\","＼").replace("{","｛").replace("}","｝").replace("\r","").replace("\n",r"\N")
    end=row["end"]
    ms=round((end-row["start"])*1000)
    scale=.75 if width>height else 1
    size=float(row.get("size") or base["size"]*scale)
    font_size=max(7,round(size*min(width,height)/160))
    x,y=round(row["x"]/3) if "x" in row else width//2,round(row.get("y",265)/3)
    edge=base.get("border") or []
    bg=base.get("bg") or {}
    outline=edge[0] if edge else bg.get("color","#27262B")
    stroke=2 if edge or bg else 1
    tags=rf"\an5\pos({x},{y})\fs{font_size}\b1\1c{color(base['color'])}\3c{color(outline)}\bord{stroke}"
    intro=row.get("anim_in",base.get("intro"))
    outro=row.get("anim_out")
    loop=row.get("anim_loop")
    first=min(500,ms//3) if intro and intro!="none" else 0
    last=min(400,ms//3) if outro and outro!="none" else 0
    if first or last:
        tags+=rf"\fad({first},{last})"
    if first and re.search("弹|缩|放|震",intro):
        tags+=rf"\fscx76\fscy76\t(0,{first},\fscx100\fscy100)"
    if loop and loop!="none":
        for offset in range(first,ms-last-500,650):
            tags+=rf"\t({offset},{offset+250},\fscx104\fscy104)\t({offset+250},{offset+500},\fscx100\fscy100)"
    return f"Dialogue: 1,{ts(row['start'])},{ts(end)},S,,0,0,0,,{{{tags}}}{txt}"
