"""抠好的人像（透明 PNG）→ 加贴纸描边。用法：person_outline.py 抠好的.png covers/assets/person/person
产出：<prefix>_white.png（白边 + 细黑线）、<prefix>_black.png（黑边）、<prefix>_cut.png（裁好无边）"""
import sys
from PIL import Image, ImageFilter, ImageChops
def grow(a, r):
    # 圆形膨胀：MaxFilter 迭代，近似圆
    out = a
    step = 7
    while r > 0:
        k = min(step, r * 2 + 1) | 1
        out = out.filter(ImageFilter.MaxFilter(k)); r -= k // 2
    return out
def main(src, pre, w=26, line=6):
    im = Image.open(src).convert("RGBA")
    a = im.split()[3].point(lambda v: 255 if v > 110 else 0)
    bb = a.getbbox(); pad = w + line + 4
    im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), im.height))
    W, H = im.width + 2 * pad, im.height + pad
    base = Image.new("RGBA", (W, H)); base.paste(im, (pad, pad), im)
    a = base.split()[3].point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 120 else 0)  # 抹掉碎发毛刺，描边更顺
    # 底边是画面切口，不描边：把最下面一行向下延伸
    a1 = grow(a, w).filter(ImageFilter.GaussianBlur(1.5)); a2 = grow(a, w + line).filter(ImageFilter.GaussianBlur(1.5))
    def sticker(fill, outer, a_in, a_out):
        o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if outer: o.paste(Image.new("RGBA", (W, H), outer), (0, 0), a_out)
        o.paste(Image.new("RGBA", (W, H), fill), (0, 0), a_in)
        o.alpha_composite(base); return o
    sticker((255, 255, 255, 255), (22, 19, 15, 255), a1, a2).save(f"{pre}_white.png")
    sticker((22, 19, 15, 255), None, grow(a, int(w * .7)).filter(ImageFilter.GaussianBlur(1.5)), None).save(f"{pre}_black.png")
    base.save(f"{pre}_cut.png")
if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
