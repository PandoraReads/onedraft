"""包装预设：一整套「字幕 / 标题 / 版式出入场 / 章节 / 小窗 / 音效密度 / 背景音乐」规则。
预设文件：engine/presets/packaging/<id>.json（内置）；用户在素材库里上传的自定义预设放配置目录的 presets/packaging/（见 workbench/od_paths.py），
读的时候两边叠在一起。工作台在生成时间线时把选中的预设展开进 timeline.json，
compile.py 用这里的函数把它写成剪映原生效果（都能在剪映里继续改）。
动画 / 转场 / 花字 / 气泡都可以写名字或本机 ID（见 jy_meta.py）。
"""
import json, re
from pathlib import Path
import pyJianYingDraft as d
from pyJianYingDraft import text_segment as _ts
import jy_meta as J

ROOT = Path(__file__).resolve().parents[1]
PDIR = ROOT / "engine/presets/packaging"
H2 = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
DENSITY = {"low": (3.0, 8.0), "mid": (1.5, 4.0), "high": (0.8, 2.5)}   # 音效：两次之间最少间隔 / 同一音效最少间隔（秒）


def _preset_files():
    """全部预设文件：内置的 + 用户上传的（配置目录）。推剪映的子进程里 import 不到 od_paths，那边只用得到下面的纯函数，就只有内置的。"""
    try:
        import od_paths as OP
        return OP.packaging_preset_files()
    except Exception:
        return [(f, False) for f in sorted(PDIR.glob("*.json"))]


def list_presets():
    out = []
    for f, _ in _preset_files():
        try: p = json.loads(f.read_text(encoding="utf-8")); p.setdefault("id", f.stem); out.append(p)
        except Exception: pass
    return sorted(out, key=lambda p: (p.get("order", 99), p["id"]))


# 旧项目只保留编号映射，选择器和素材库只枚举当前文件。
REDIRECTS = json.loads((PDIR.parent / "packaging_redirects.json").read_text(encoding="utf-8"))


def _preset_path(pid):
    try:
        import od_paths as OP
        return OP.packaging_preset_path(pid)
    except Exception:
        return PDIR / f"{pid}.json"


def load(pid):
    if not isinstance(pid, str) or not re.fullmatch(r"[\w-]{1,96}", pid):
        return None
    pid = REDIRECTS.get(pid, pid)
    f = _preset_path(pid)
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def captions_of(P, variant=None):
    """套内字幕样式：没选就用第一个。返回字幕设置 dict。"""
    vs = P.get("caption_variants") or []
    v = next((x for x in vs if x.get("id") == variant), vs[0] if vs else None)
    return (v or {}).get("captions") or P.get("captions") or {}


class KwText(d.TextSegment):
    """字幕里的重点词换颜色（剪映同一条文字的多段样式）。"""
    kw_ranges = []; kw_color = None; kw_scale = 1.0

    def export_material(self):
        m = super().export_material()
        if not self.kw_ranges: return m
        c = json.loads(m["content"]); base = c["styles"][0]; n = len(self.text); styles = []; pos = 0
        for a, b in sorted(self.kw_ranges):
            if a > pos: styles.append(dict(base, range=[pos, a]))
            k = json.loads(json.dumps(base)); k["range"] = [a, b]
            k["fill"]["content"]["solid"]["color"] = list(H2(self.kw_color)); k["size"] = base["size"] * self.kw_scale
            styles.append(k); pos = b
        if pos < n: styles.append(dict(base, range=[pos, n]))
        c["styles"] = styles; m["content"] = json.dumps(c, ensure_ascii=False)
        return m


def caption_segment(text, tr, cap, canvas, keywords=()):
    """一条字幕。cap：timeline 里的 captions（含预设展开后的 font / size / color / stroke / bg / keywords / anim_in / anim_out）。"""
    W, H = canvas
    size_custom = bool(cap.get("size_custom"))
    font_custom = bool(cap.get("font_custom"))
    lo = cap.get("landscape") if W > H else None   # 横版单独设定（在剪映里调好的值原样写进来），字号不再自动缩
    if lo:
        lo_eff = {k: v for k, v in lo.items() if not ((k == "size" and size_custom) or (k == "font" and font_custom))}
        cap = {**cap, **lo_eff}
    y = cap.get("y", H - 160 if W > H else 1330)
    size = float(cap.get("size", 11.5)) * (1.0 if (size_custom or not (W > H and not lo)) else cap.get("landscape_scale", 0.78))   # 自定义字号按剪映实际字号直出；未自定义时横版按 landscape_scale 缩小
    ty = cap["y_ui"] / H if cap.get("y_ui") is not None else (H / 2 - y) / (H / 2)   # y_ui = 剪映「位置 Y」的数值
    sc_ = float(cap.get("scale", 1.0))
    kw = dict(style=d.TextStyle(size=size, color=H2(cap.get("color", "#2B2622")), bold=cap.get("bold", True), align=1),
              clip_settings=d.ClipSettings(transform_y=ty, scale_x=sc_, scale_y=sc_))
    if cap.get("font") and cap["font"] != "系统":   # 系统 = 剪映默认字体
        try: kw["font"] = d.FontType[cap["font"]]
        except KeyError: pass
    st = cap.get("stroke", {"color": cap.get("border", "#FFFFFF"), "width": 26})
    if st: kw["border"] = d.TextBorder(color=H2(st["color"]), width=st.get("width", 26))
    sh = cap.get("shadow")
    if sh:
        if isinstance(sh, dict):
            kw["shadow"] = d.TextShadow(color=H2(sh.get("color", "#000000")), alpha=float(sh.get("alpha", 0.45)),
                                        diffuse=float(sh.get("diffuse", 16)), distance=float(sh.get("distance", 5)), angle=float(sh.get("angle", -45)))
        elif isinstance(sh, (list, tuple)) and len(sh) >= 4:
            kw["shadow"] = d.TextShadow(color=H2(sh[0]), alpha=float(sh[1]), diffuse=float(sh[2]), distance=float(sh[3]), angle=float(sh[4]) if len(sh) > 4 else -45)
    bg = cap.get("bg")
    if bg: kw["background"] = d.TextBackground(color=bg["color"], alpha=bg.get("alpha", 1.0), round_radius=bg.get("round", 0.3),
                                                height=bg.get("height", 0.16), width=bg.get("width", 0.18), style=1)
    seg = KwText(text, tr, **kw)
    kc = (cap.get("keywords") or {}).get("color")
    if kc and keywords:
        rng = []
        for w in sorted(set(k for k in keywords if k), key=len, reverse=True):
            for m_ in re.finditer(re.escape(w), text):
                a, b = m_.span()
                if not any(a < y2 and b > x2 for x2, y2 in rng): rng.append((a, b))
        seg.kw_ranges = rng; seg.kw_color = kc; seg.kw_scale = (cap.get("keywords") or {}).get("scale", 1.0)
    if cap.get("huazi"): seg.add_effect(J.huazi_id(cap["huazi"]))
    if cap.get("bubble"): b_ = J.bubble_id(cap["bubble"]); seg.add_bubble(b_, b_)   # 12-11 字幕也能套气泡底框
    if cap.get("karaoke"):
        seg.add_animation(d.TextIntro.卡拉OK, int(tr.duration * float(cap.get("karaoke_ratio", 0.95))))
    elif cap.get("anim_in"):
        try: J.text_anim(seg, cap["anim_in"], "in", cap.get("anim_dur", 0.3))
        except Exception: pass
    if cap.get("anim_out"):
        try: J.text_anim(seg, cap["anim_out"], "out", cap.get("anim_out_dur", 0.3))
        except Exception: pass
    return seg


def style_title(seg, t, canvas=None):
    """标题追加：花字 / 气泡 / 出场动画（入场动画由标题样式自带）；横版字号缩小。"""
    if canvas and canvas[0] > canvas[1]: seg.style.size *= t.get("landscape_scale", 0.75)
    if t.get("huazi"): seg.add_effect(J.huazi_id(t["huazi"]))
    if t.get("bubble"): b = J.bubble_id(t["bubble"]); seg.add_bubble(b, b)
    if t.get("anim_in"):   # 12-11 重点词弹字：导演稿里拖的入场动画
        try: J.text_anim(seg, t["anim_in"], "in", 0.5)
        except Exception: pass
    if t.get("anim_out"):
        try: J.text_anim(seg, t["anim_out"], "out", 0.4)
        except Exception: pass
    if t.get("anim_loop"):   # 循环动画要最后加
        try: J.text_anim(seg, t["anim_loop"], "loop")
        except Exception: pass
    return seg


def overlay_anim(seg, ov):
    """版式 / 录屏叠加层的入场、出场动画。"""
    for k, dr in (("anim_in", "in"), ("anim_out", "out")):
        if ov.get(k):
            try: J.video_anim(seg, ov[k], dr, ov.get(k + "_dur", 0.4))
            except Exception: pass
    return seg
