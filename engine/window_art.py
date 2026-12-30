"""Shared window geometry, anti-aliased frame and native placement."""
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from preview_window import geometry
from window_style import frames, sample


def center(cfg, canvas, w, h):
    width,height = canvas
    corner = cfg.get("corner","br")
    m = cfg.get("margin_px",48)
    top = corner.startswith("t")
    # Leave room for short-video controls and lower subtitles on vertical projects.
    vertical = max(m, height*(.09 if top else .16)) if height>width and "in_ms" in cfg else m
    if top and cfg.get("chapter_top"):
        vertical=max(vertical,height*.09)
    x = width/2 if corner.endswith("c") else m+w/2 if corner.endswith("l") else width-m-w/2
    return x,vertical+h/2 if top else height-vertical-h/2


def radius(cfg,w,h):
    return min(w,h)*(.5 if cfg.get("shape")=="circle" else cfg.get("round_corner",32)/200)


def frame_asset(folder,cfg,w,h,scale=1):
    """Cache a centered, hollow RGBA outline and shadow in its owning project/draft."""
    edge=cfg.get("border_px",0)/scale
    opacity=cfg.get("shadow_opacity",0)/100
    if not edge and not opacity:
        return None,0
    blur=cfg.get("shadow_blur",0)/scale
    dy=cfg.get("shadow_y",0)/scale
    pad=2*int((edge+(abs(dy)+blur*1.6 if opacity else 0))/2+2)
    size=(w+2*pad,h+2*pad)
    rad = radius(cfg,w,h)
    outline,shadow = cfg.get("border_color","#ffffff"),cfg.get("shadow_color","#172236")
    token=json.dumps([w,h,rad,edge,opacity,blur,dy,outline,shadow])
    file = Path(folder)/("presenter-"+hashlib.sha256(token.encode()).hexdigest()[:20]+".png")
    if file.is_file():
        return file,pad
    file.parent.mkdir(parents=True,exist_ok=True)
    def mask(extra,offset=0):
        layer=Image.new("L",tuple(s*3 for s in size),0)
        left,top=pad-extra,pad-extra+offset
        box=(left,top,left+w+2*extra-1/3,top+h+2*extra-1/3)
        ImageDraw.Draw(layer).rounded_rectangle(tuple(round(x*3) for x in box),round((rad+extra)*3),fill=255)
        return layer.resize(size,Image.Resampling.LANCZOS)
    def tint(color,alpha):
        image=Image.new("RGBA",size,color)
        image.putalpha(alpha)
        return image
    inner = mask(0)
    outer = mask(edge)
    shade = mask(edge,dy).filter(ImageFilter.GaussianBlur(blur/2)).point(lambda x:round(x*opacity))
    back = tint(shadow,ImageChops.subtract(shade,outer))
    rim = tint(outline,ImageChops.subtract(outer,inner))
    Image.alpha_composite(back,rim).save(file)
    return file,pad


def presenter_segment(material,cfg,canvas,source,target,start,end,folder,speed=1):
    """Keep the original video and its native mask editable independently of the rim."""
    import pyJianYingDraft as d
    dims=material.width,material.height
    video=d.VideoSegment(material,target,source_timerange=source,speed=speed,volume=0)
    place_native(video,cfg,canvas,dims,start,end)
    w,h,*_=geometry(cfg,canvas,dims,1)
    asset,pad=frame_asset(folder,cfg,w,h)
    if not asset:
        return video,None
    rim=d.VideoSegment(d.VideoMaterial(str(asset)),video.target_timerange,volume=0)
    place_native(rim,cfg,canvas,dims,start,end,pad)
    return video,rim


def place_native(seg,cfg,canvas,material,start,end,pad=None):
    """Sample on the shared shot clock, then write on each material's own clock."""
    import pyJianYingDraft as d
    W,H=canvas
    w,h,margin,_,_=geometry(cfg,canvas,material,1)
    x,y=center(cfg,canvas,w,h)
    tx,ty=x*2/W-1,1-y*2/H
    if pad is None:
        from pip import pip
        pip(seg,canvas,material,cfg.get("corner","br"),cfg.get("shape","roundrect"),
            size_px=h,margin_px=margin,face_dy=cfg.get("face_dy",0),ratio=cfg.get("ratio",.75),
            round_corner=cfg.get("round_corner",32))
        size=seg.clip_settings.scale_x
        shift=-cfg.get("face_dy",0)*min(W/material[0],H/material[1])*size*2/H
    else:
        size=max((w+2*pad)/W,(h+2*pad)/H)
        shift=0
    seg.clip_settings=d.ClipSettings(scale_x=size,scale_y=size,transform_x=tx,transform_y=ty+shift)
    tr=seg.target_timerange
    keys=frames(cfg,end-start)
    src=seg.source_timerange
    first=tr.start/1e6-start
    offsets=sorted({0,tr.duration,*(round((row[0]-first)*1e6) for row in keys
                                  if 0<(row[0]-first)*1e6<tr.duration)})
    poses=[(offset,*sample(keys,first+offset/1e6)[1:]) for offset in offsets]
    # A cut inside a steady shot needs only the mask, never an exit key.
    if all(row[1:]==(0,0,1,1) for row in poses):
        return
    for offset,dx,dy,scale,alpha in poses:
        # A trimmed video starts at its source in-point. The PNG starts at zero.
        # Using the actual lengths also accounts for retiming and cut rounding.
        when=src.start+round(offset*src.duration/tr.duration)
        prop=d.KeyframeProperty
        seg.add_keyframe(prop.position_x,when,tx+dx*h*2/W)
        seg.add_keyframe(prop.position_y,when,ty-dy*h*2/H+shift*scale)
        seg.add_keyframe(prop.uniform_scale,when,size*scale)
        seg.add_keyframe(prop.alpha,when,alpha)
