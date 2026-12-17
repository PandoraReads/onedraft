#!/usr/bin/env python3
"""生成应用图标 OneDraft.icns（给 PyInstaller 用）和一张 1024 的 logo PNG（给介绍页用）。

图案和工作台网页的 favicon 是同一个：深色圆角方块，两根白色短柱、一根品牌渐变长柱、右上角一个红点。
用法：python3 desktop/make_icon.py <输出目录>        需要 Pillow；生成 iconset 后调用系统的 iconutil
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

GRAD = ("#7C9BFF", "#F1A3CB", "#FFB27E")   # OneDraft 品牌渐变


def gradient(size, colors):
    """对角线渐变图。"""
    w, h = size
    im = Image.new("RGB", (w, h)); px = im.load()
    c = [tuple(int(x[i:i + 2], 16) for i in (1, 3, 5)) for x in colors]
    for y in range(h):
        for x in range(w):
            t = (x / max(w - 1, 1) + y / max(h - 1, 1)) / 2 * (len(c) - 1)
            k = min(int(t), len(c) - 2); f = t - k
            px[x, y] = tuple(round(c[k][j] + (c[k + 1][j] - c[k][j]) * f) for j in range(3))
    return im


def logo(size, tile_ratio=0.806, transparent_outside=True):
    """macOS 图标的规范：圆角方块只占画布的约 80%，四周留白；tile_ratio=1 时铺满（网页 / 介绍页用）。"""
    S = size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0) if transparent_outside else (17, 17, 20, 255))
    side = round(S * tile_ratio); o = (S - side) // 2
    tile = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(tile)
    d.rounded_rectangle((o, o, o + side, o + side), radius=round(side * 18 / 64), fill=(17, 17, 20, 255))
    k = side / 64
    def box(x, y, w, h): return (o + round(x * k), o + round(y * k), o + round((x + w) * k), o + round((y + h) * k))
    d.rounded_rectangle(box(15, 37, 6, 13), radius=round(3 * k), fill=(255, 255, 255, 140))
    d.rounded_rectangle(box(25, 31, 6, 19), radius=round(3 * k), fill=(255, 255, 255, 204))
    g = gradient((S, S), GRAD)
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).rounded_rectangle(box(36, 20, 7, 30), radius=round(3.5 * k), fill=255)
    tile.paste(g, (0, 0), mask)
    d.ellipse(box(35.5, 9.5, 8, 8), fill=(240, 49, 62, 255))
    im.alpha_composite(tile)
    return im


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "desktop/icon"); out.mkdir(parents=True, exist_ok=True)
    logo(1024, 1.0).convert("RGB").save(out / "logo-1024.png")
    logo(256, 1.0).convert("RGB").save(out / "logo-256.png")
    iconset = out / "OneDraft.iconset"
    if iconset.exists(): shutil.rmtree(iconset)
    iconset.mkdir()
    for s in (16, 32, 128, 256, 512):
        logo(s).save(iconset / f"icon_{s}x{s}.png"); logo(s * 2).save(iconset / f"icon_{s}x{s}@2x.png")
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out / "OneDraft.icns")], check=True)
    shutil.rmtree(iconset)
    print("已生成：", out / "OneDraft.icns", out / "logo-1024.png")


if __name__ == "__main__":
    main()
