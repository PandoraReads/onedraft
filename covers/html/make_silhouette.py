"""生成 HTML 封面模板用的通用「人像剪影」占位图（不含任何真人照片）。
产出 covers/assets/person/person_cut.png（浅色剪影）、person_white.png（白色 + 黑描边）、person_black.png（黑剪影）。
用户按 covers/README.md 换成自己的抠图后，这三个文件会被覆盖。
用法：python3 covers/html/make_silhouette.py
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

S = 4  # 超采样，缩小后边缘更顺
W, H = 900, 1200
INK = (22, 19, 15, 255)
HEAD, NECK, BODY = (255, 120, 645, 560), (385, 500, 515, 610), (120, 575, 780, 1240)


def _draw(d, k, color):
    """头 + 脖子 + 肩身的并集，整体向外扩 k 像素（k=0 就是本体）。"""
    ex = lambda b: ((b[0] - k) * S, (b[1] - k) * S, (b[2] + k) * S, (b[3] + k) * S)
    d.rounded_rectangle(ex(BODY), radius=(250 + k) * S, fill=color)
    d.rectangle(ex(NECK), fill=color)
    d.ellipse(ex(HEAD), fill=color)


def silhouette(fill, outline=None):
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if outline: _draw(d, 30, outline)   # 先画外扩一圈的描边
    _draw(d, 0, fill)
    return im.resize((W, H), Image.LANCZOS)


def main():
    out = Path(__file__).resolve().parents[1] / "assets" / "person"; out.mkdir(parents=True, exist_ok=True)
    silhouette(INK).save(out / "person_black.png")
    silhouette((255, 255, 255, 255), INK).save(out / "person_white.png")
    silhouette((214, 205, 192, 255)).save(out / "person_cut.png")
    print("written:", out)


if __name__ == "__main__":
    sys.exit(main())
