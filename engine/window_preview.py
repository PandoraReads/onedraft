"""FFmpeg presenter layers, using the draft's window shapes and motion samples."""
from pathlib import Path
import subprocess
import sys
import tempfile

from preview_window import filters, geometry
from window_art import center, frame_asset
from window_style import frames, runs


def render(run, command, folder):
    """Keep large filter graphs below the host's command-line length limit."""
    pos = command.index("-filter_complex")
    graph = command[pos+1]
    if sys.platform == "win32":
        # CreateProcessW counts UTF-16 code units, including the terminating null.
        inline = len(subprocess.list2cmdline(command).encode("utf-16-le")) < 32767 * 2
    else:
        inline = len(graph.encode()) < 65536
    if inline:
        return run(command)
    stream = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=folder, suffix=".ffgraph", delete=False)
    try:
        with stream:
            stream.write(graph)
        try:
            return run([*command[:pos], "-/filter_complex", stream.name, *command[pos+2:]])
        except RuntimeError as error:
            if "Unrecognized option" not in str(error):
                raise
            return run([*command[:pos], "-filter_complex_script", stream.name, *command[pos+2:]])
    finally:
        Path(stream.name).unlink(missing_ok=True)


def expression(points,index,base):
    """Piecewise linear easing; use the frame clock, never edit the source PTS."""
    terms = []
    for a,b in zip(points,points[1:]):
        val,delta = a[index]-base,b[index]-a[index]
        if (not delta and not val) or b[0]<=a[0]:
            continue
        term = f"{val:.7f}+({delta:.7f})*(t-{a[0]:.7f})/{b[0]-a[0]:.7f}"
        terms.append(f"if(gte(t,{a[0]:.7f})*lt(t,{b[0]:.7f}),{term},0)")
    return "+".join([str(base),*terms])


def compose(label,source,base,spans,canvas,material,scale,camera,folder,k):
    """One stream per distinct mask, regardless of how many cuts the host spans."""
    if not all(material):
        raise ValueError("无法读取口播小窗的素材尺寸")
    groups = {}
    for start,end,cfg in runs(base,spans):
        groups.setdefault(tuple(sorted(cfg.items())),[]).append((start,end))
    prefix = "speaker"+str(k)+"_"
    graph,inputs=[],[]
    if not groups:
        return [f"[{source}]nullsink"],[],label,k
    if len(groups)>1:
        graph.append(f"[{source}]split={len(groups)}"+"".join(f"[{prefix}in{i}]" for i in range(len(groups))))
    for i,(items,ranges) in enumerate(groups.items()):
        cfg=dict(items)
        src=f"{prefix}in{i}" if len(groups)>1 else source
        key=prefix+str(i)
        w,h,*_=geometry(cfg,canvas,material,scale)
        x,y=center(cfg,canvas,w*scale,h*scale)
        crop,_=filters(cfg,canvas,material,scale,camera)
        path,pad=frame_asset(folder,cfg,w,h,scale)
        if path:
            inputs.extend(["-i",str(path)])
            graph.append(f"[{src}]{crop},pad=iw+{2*pad}:ih+{2*pad}:{pad}:{pad}:color=black@0[{key}face]")
            graph.append(f"[{key}face][{k}:v]overlay=format=rgb:eof_action=repeat,format=rgba[{key}framed]")
            k+=1
        else:
            graph.append(f"[{src}]{crop}[{key}framed]")
        points,steps=[],[]
        for start,end in ranges:
            samples=frames(cfg,end-start)
            points.extend((start+row[0],*row[1:]) for row in samples)
            for phase in ("in","out"):
                if cfg.get("anim_"+phase,"none")=="none":
                    continue
                duration = min((end-start)*(.44 if phase=="in" else .36),
                               cfg.get(phase+"_ms",420 if phase=="in" else 240)/1000)
                a = start if phase=="in" else end-duration
                steps.append(f"fade=t={phase}:alpha=1:st={a:.7f}:d={duration:.7f}:enable='between(t,{a:.7f},{a+duration:.7f})'")
        zoom=expression(points,3,1)
        dx,dy=expression(points,1,0),expression(points,2,0)
        if zoom!="1":
            steps.append(f"scale=w='2*round(iw*({zoom})/2)':h='2*round(ih*({zoom})/2)':eval=frame,setsar=1")
        graph.append(f"[{key}framed]"+(",".join(steps) or "null")+f"[{key}ready]")
        enabled="+".join(f"gte(t,{a:.7f})*lt(t,{b:.7f})" for a,b in ranges)
        pos=f"x='{x/scale:.5f}-w/2+{h}*({dx})':y='{y/scale:.5f}-h/2+{h}*({dy})'"
        graph.append(f"[{label}][{key}ready]overlay={pos}:enable='{enabled}':eof_action=pass[{key}out]")
        label=key+"out"
    return graph,inputs,label,k
