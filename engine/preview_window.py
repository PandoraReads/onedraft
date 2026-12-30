"""Geometry for previewing the native narration mask in a reduced canvas."""


def camera_filter(spans, width, height):
    """Linear, center-anchored zoom on the cut timebase, before overlays."""
    terms = []
    for span in spans:
        a,b = float(span["start"]),float(span["end"])
        mode = span["mode"]
        if b <= a or mode not in ("push_in","pull_out","punch_in"):
            continue
        if mode=="punch_in":
            scale = str(float(span.get("scale",1.15)))
        else:
            start = float(span.get("from",1 if mode=="push_in" else 1.12))
            end = float(span.get("to",1.12 if mode=="push_in" else 1))
            scale = f"{start}+({end-start:.8f})*(in/30-{a})/{b-a:.8f}"
        terms.append(f"if(gte(in/30,{a})*lt(in/30,{b}),({scale})-1,0)")
    if not terms:
        return "null"
    # Supersample only the small preview to reduce stepping at subpixel speeds.
    zoom = "1+" + "+".join(terms)
    return (f"fps=30,scale={2*width}:{2*height},format=yuv444p,"
            f"zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
            f"d=1:s={width}x{height}:fps=30,setsar=1")


def mask(material, shape, ratio=.75, height=.5):
    w,h = material
    if shape=="circle":
        height = min(height,w/h*.98)
        return height, height*h/w
    return height,min(.98,height*h*ratio/w)


def geometry(config,canvas,material,scale):
    shape = config.get("shape","roundrect")
    height,width = mask(material,shape,float(config.get("ratio",.75)))
    w,h = material
    default = 420 if canvas[1]>canvas[0] else 360
    pixels = float(config.get("size_px",default))
    even = lambda x:max(2,round(x/scale/2)*2)
    return (even(pixels*width*w/(height*h)),even(pixels),
            round(float(config.get("margin_px",48))/scale),height,width)


def filters(config,canvas,material,scale,camera=False):
    w,h,margin,mh,mw = geometry(config,canvas,material,scale)
    # A camera is scaled proportionally. A main video is already letterboxed.
    aspect = material[0]/material[1]
    ratio = canvas[0]/canvas[1]
    fw = 1 if camera else min(1,aspect/ratio)
    fh = 1 if camera else min(1,ratio/aspect)
    dy = fh * float(config.get("face_dy",0))/material[1]
    crop = f"crop=iw*{fw*mw:.8f}:ih*{fh*mh:.8f}:(iw-ow)/2:(ih-oh)/2-ih*({dy:.8f})"
    corner = config.get("corner","br")
    x = "(W-w)/2" if corner in ("bc","tc") else str(margin) if corner in ("bl","tl") else f"W-w-{margin}"
    y = str(margin) if corner in ("tl","tr","tc") else f"H-h-{margin}"
    radius = min(w,h)*(.5 if config.get("shape")=="circle" else config.get("round_corner",32)/200)
    def distance(axis,extent):
        return f"pow(max(abs({axis}+.5-{extent}/2)-{extent}/2+{radius},0),2)"
    alpha = f"if(lte({distance('X','W')}+{distance('Y','H')},{radius**2}),255,0)"
    chain = f"{crop},scale={w}:{h},setsar=1,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{alpha}'"
    return chain, f"x={x}:y={y}"
