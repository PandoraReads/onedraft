#!/usr/bin/env python3
"""生成应用图标：OneDraft.icns（旧格式）、OneDraft.icon（新格式）、OneDraft.ico（Windows），外加一张 1024 的 logo PNG（给介绍页用）。

图案和工作台网页的 favicon 是同一个：深色圆角方块，两根白色短柱、一根品牌渐变长柱、右上角一个红点。

为什么要两份：macOS 26 起，旧格式的 .icns 如果图案里有半透明的地方（实测 macOS 27.2），系统会把它缩小、垫在一块
银灰色玻璃底板上（这圈边是系统加的，图标文件里没有；以前两根白柱是半透明的，所以带了这圈边）。新格式
（Icon Composer 的 .icon）系统按原样渲染，圆角也是新系统的形状。打包时 build_macos.sh 用 Xcode 的 actool 把
OneDraft.icon 编译成 Assets.car 放进应用，新系统读它；.icns 留给旧系统（柱子压成不透明的，新系统读它也不垫底板）。
没有 Xcode 就只有 .icns。

.ico 只在 Windows 上用（资源管理器里的 OneDraft.exe、快捷方式、安装程序；窗口本身是包里 Chromium 的应用窗口，任务栏上是 Chromium 的图标）。
图标在 Windows 上没有系统加的底板，方块铺满整张画布、圆角外透明；Windows 自己不裁圆角，圆角是图里画的——每个尺寸都由 Pillow
从 1024 那张缩小，不会在 16 / 32 像素上看到锯齿。

用法：python3 desktop/make_icon.py <输出目录>        需要 Pillow；macOS 上生成 iconset 后调用系统的 iconutil
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

GRAD = ("#7C9BFF", "#F1A3CB", "#FFB27E")   # OneDraft 品牌渐变
DARK = (17, 17, 20, 255)                   # 圆角方块的底色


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


def draw_marks(im, o, k):
    """在 im 上画柱子和红点。o 是方块左上角在画布上的位置，k 是每一格（一共 64 格）多少像素。"""
    d = ImageDraw.Draw(im)
    def box(x, y, w, h): return (o + round(x * k), o + round(y * k), o + round((x + w) * k), o + round((y + h) * k))
    d.rounded_rectangle(box(15, 37, 6, 13), radius=round(3 * k), fill=(255, 255, 255, 140))
    d.rounded_rectangle(box(25, 31, 6, 19), radius=round(3 * k), fill=(255, 255, 255, 204))
    g = gradient(im.size, GRAD)
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle(box(36, 20, 7, 30), radius=round(3.5 * k), fill=255)
    im.paste(g, (0, 0), mask)
    d.ellipse(box(35.5, 9.5, 8, 8), fill=(240, 49, 62, 255))


def logo(size, tile_ratio=0.806, transparent_outside=True, solid_marks=False):
    """macOS 图标的规范：圆角方块只占画布的约 80%，四周留白；tile_ratio=1 时铺满（网页 / 介绍页用）。
    solid_marks=True：柱子先压实在深色方块上再输出（给系统的 .icns 用）。直接往方块上画的话，两根半透明的白柱
    在图里是透的：旧系统上会透出桌面或访达的背景色，macOS 26 起还会因此被系统垫上底板。新格式的 .icon 是系统把
    柱子层叠在底色上，没有这个问题。"""
    S = size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0) if transparent_outside else DARK)
    side = round(S * tile_ratio); o = (S - side) // 2
    tile = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(tile).rounded_rectangle((o, o, o + side, o + side), radius=round(side * 18 / 64), fill=DARK)
    if solid_marks:
        im.alpha_composite(tile)
        marks_on = Image.new("RGBA", (S, S), (0, 0, 0, 0)); draw_marks(marks_on, o, side / 64); im.alpha_composite(marks_on)
    else:
        draw_marks(tile, o, side / 64); im.alpha_composite(tile)
    return im


def icon_composer(out, size=1024):
    """新格式图标 OneDraft.icon：一个文件夹，icon.json 说明怎么分层，Assets 里是各层的图。
    排在前面的组盖在上面：图案一组，深色底一组。玻璃、投影、高光都关掉，只要原来的样子。
    深色底铺满整张画布、自己不画圆角，圆角由系统按它的图标形状裁。"""
    d = out / "OneDraft.icon"
    if d.exists(): shutil.rmtree(d)
    (d / "Assets").mkdir(parents=True)
    Image.new("RGBA", (size, size), DARK).save(d / "Assets/Background.png")
    marks(size).save(d / "Assets/Marks.png")
    def layer(png): return {"hidden": False, "layers": [{"image-name": png, "name": png[:-4]}],
                            "shadow": {"kind": "none", "opacity": 0.5}, "specular": False, "translucency": {"enabled": False, "value": 0.5}}
    fill = "srgb:" + ",".join(f"{v / 255:.5f}" for v in DARK[:3]) + ",1.00000"
    (d / "icon.json").write_text(json.dumps({
        "fill": {"automatic-gradient": fill},
        "groups": [layer("Marks.png"), layer("Background.png")],
        "supported-platforms": {"squares": ["macOS"]}}, indent=2) + "\n", encoding="utf-8")
    return d


def marks(size):
    """只有柱子和红点的一张透明图（新格式图标的前景层）。"""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw_marks(im, 0, size / 64)
    return im


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "desktop/icon"); out.mkdir(parents=True, exist_ok=True)
    logo(1024, 1.0).convert("RGB").save(out / "logo-1024.png")
    logo(256, 1.0).convert("RGB").save(out / "logo-256.png")
    ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)
    logo(1024, 1.0, True, True).save(out / "OneDraft.ico", sizes=[(s, s) for s in ICO_SIZES])
    if sys.platform != "darwin":
        print("已生成：", out / "OneDraft.ico", out / "logo-1024.png")
        return   # iconutil 和新格式的 .icon 只有 macOS 用得上
    iconset = out / "OneDraft.iconset"
    if iconset.exists(): shutil.rmtree(iconset)
    iconset.mkdir()
    for s in (16, 32, 128, 256, 512):
        logo(s, solid_marks=True).save(iconset / f"icon_{s}x{s}.png"); logo(s * 2, solid_marks=True).save(iconset / f"icon_{s}x{s}@2x.png")
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out / "OneDraft.icns")], check=True)
    shutil.rmtree(iconset)
    icon_composer(out)
    print("已生成：", out / "OneDraft.icns", out / "OneDraft.icon", out / "OneDraft.ico", out / "logo-1024.png")


if __name__ == "__main__":
    main()
