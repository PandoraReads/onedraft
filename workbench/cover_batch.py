"""Validate author-approved image counts and local covers before saving them."""
import io
import json
from pathlib import Path
from uuid import uuid4

from PIL import Image, ImageOps

MAX_UPLOAD = 16*1024*1024


def sizes(doc):
    landscape = doc.get("aspect")=="16x9" or "B站" in json.dumps(doc.get("platform"),ensure_ascii=False)
    return ["1024x1536","1536x1024"] if landscape else ["1024x1536"]


def items(rows,spec):
    if not isinstance(rows,list) or len(rows)!=3*len(spec):
        raise ValueError("封面提示词数量与已确认张数不符，已停止生图")
    result = []
    for size in spec:
        group = [i for i in rows if isinstance(i,dict) and i.get("size")==size]
        if len(group)!=3:
            raise ValueError("每种画幅需要 3 款封面，已停止生图")
        for index,item in enumerate(group,1):
            prompt = item.get("prompt")
            if not isinstance(prompt,str) or not prompt.strip():
                raise ValueError("封面提示词为空，已停止生图")
            result.append({"size":size,"id":("v" if size=="1024x1536" else "h")+str(index),"prompt":prompt.strip()})
    return result


def image(raw):
    if not raw or len(raw)>MAX_UPLOAD:
        raise ValueError("封面文件需要小于 16 MB")
    try:
        with Image.open(io.BytesIO(raw),formats=("JPEG","PNG","WEBP")) as im:
            if im.width*im.height>32000000:
                raise ValueError("封面像素过多")
            return ImageOps.exif_transpose(im).convert("RGBA" if "A" in im.getbands() else "RGB")
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError("请使用有效的 PNG、JPEG 或 WebP 图片") from exc


def upload(folder,raw):
    from delivery_guard import output
    im = image(raw)
    dest = Path(folder)/"cover"
    if dest.is_symlink():
        raise ValueError("封面目录无效")
    dest.mkdir(exist_ok=True)
    with output(dest/f"local-{uuid4().hex}.png",exclusive=True) as path:
        im.save(path,format="PNG")
    return {"ok":True}
