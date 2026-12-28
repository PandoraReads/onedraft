"""Dynamic Background Card generator (seamless 6s loop MP4 + RGBA cutout bezel PNG).

Zero Playwright dependency: uses NumPy + Pillow + FFmpeg rawvideo pipe, cached by MD5.
Supports 4 built-in templates across 9x16, 16x9, 3x4, 1x1 canvases:
  - aurora-card     : 流光渐变 + 极简圆角框
  - grid-tape       : 手帐网格纸 + 胶带框
  - macos-window    : 浅色渐变 + macOS 窗口框
  - dark-viewfinder : 暗色微粒 + 复古取景框
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CANVAS = {
    "9x16": (1080, 1920),
    "16x9": (1920, 1080),
    "3x4": (1080, 1440),
    "1x1": (1080, 1080),
}

TEMPLATES = [
    {
        "id": "aurora-card",
        "name": "流光极简框",
        "desc": "深色流光渐变 + 极简玻璃圆角框",
    },
    {
        "id": "grid-tape",
        "name": "手帐胶带框",
        "desc": "暖白手帐网格纸 + 半透明胶带拍立得框",
    },
    {
        "id": "macos-window",
        "name": "macOS 窗口",
        "desc": "浅色柔和渐变 + macOS 磨砂窗口框",
    },
    {
        "id": "dark-viewfinder",
        "name": "复古取景框",
        "desc": "暗色微粒氛围 + 相机取景器 HUD 框",
    },
    {
        "id": "cyber-grid",
        "name": "科技脉冲网格",
        "desc": "深蓝脉冲光格 + 霓虹青科技 HUD 框",
    },
    {
        "id": "editorial-paper",
        "name": "杂志画报框",
        "desc": "暖米白美术纸微光 + 极细黑线双框排印",
    },
    {
        "id": "sunset-glow",
        "name": "日落氛围光",
        "desc": "暖橘粉紫流动光晕 + 柔白玻璃卡片框",
    },
    {
        "id": "neon-glass",
        "name": "赛博霓虹玻璃",
        "desc": "深紫品红流动极光 + 霓虹发光圆角框",
    },
]

VALID_TEMPLATES = {t["id"] for t in TEMPLATES}

BEZEL_STYLES = [
    {"id": "aurora-card", "name": "玻璃圆角框"},
    {"id": "macos-window", "name": "macOS 窗口框"},
    {"id": "grid-tape", "name": "手帐拍立得框"},
    {"id": "dark-viewfinder", "name": "复古取景器 HUD"},
    {"id": "cyber-grid", "name": "科技脉冲双角框"},
    {"id": "editorial-paper", "name": "杂志极细双线框"},
    {"id": "sunset-glow", "name": "柔白玻璃卡片框"},
    {"id": "neon-glass", "name": "霓虹发光圆角框"},
    {"id": "none", "name": "无边框（仅保留背景）"},
]
VALID_BEZELS = {b["id"] for b in BEZEL_STYLES}

import sys as _sys

ROOT_DIR = Path(__file__).resolve().parents[2]
_WB_DIR = str(ROOT_DIR / "workbench")
if _WB_DIR not in _sys.path:
    _sys.path.insert(0, _WB_DIR)
try:
    import od_paths as _OP
    CUSTOM_DIR = _OP.custom_bg_cards_dir()
except Exception:
    _OP = None
    CUSTOM_DIR = ROOT_DIR / "motion" / "bg_cards"
CUSTOM_INDEX = CUSTOM_DIR / "index.json"
ALLOWED_VIDEO_EXTS = {".mp4", ".mov", ".webm", ".m4v", ".gif"}
ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def _load_custom_index() -> list[dict]:
    if not CUSTOM_INDEX.exists():
        return []
    try:
        data = json.loads(CUSTOM_INDEX.read_text(encoding="utf-8"))
        return [x for x in data if isinstance(x, dict) and x.get("id") and x.get("file")] if isinstance(data, list) else []
    except Exception:
        return []


def _save_custom_index(items: list[dict]):
    CUSTOM_DIR.mkdir(parents=True, exist_ok=True)
    CUSTOM_INDEX.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def list_custom_cards() -> list[dict]:
    out = []
    for it in _load_custom_index():
        fp = CUSTOM_DIR / it["file"]
        if not fp.exists():
            continue
        item = dict(it)
        item["custom"] = True
        item["file_url"] = f"/files/motion/bg_cards/{it['file']}"
        if it.get("thumb") and (CUSTOM_DIR / it["thumb"]).exists():
            item["thumb_url"] = f"/files/motion/bg_cards/{it['thumb']}"
        elif it.get("media_type") == "image":
            item["thumb_url"] = item["file_url"]
        else:
            item["thumb_url"] = ""
        out.append(item)
    return out


def get_custom_card(cid: str) -> dict | None:
    for it in list_custom_cards():
        if it["id"] == cid:
            return it
    return None


def list_all_templates() -> list[dict]:
    built = [dict(t, custom=False) for t in TEMPLATES]
    return built + list_custom_cards()


def save_custom_card(name: str, filename: str, data: bytes, bezel_style: str = "aurora-card", desc: str = "") -> dict:
    import time
    ext = Path(filename or "").suffix.lower()
    if ext in ALLOWED_VIDEO_EXTS:
        media_type = "video"
    elif ext in ALLOWED_IMAGE_EXTS:
        media_type = "image"
    else:
        raise ValueError("仅支持上传 MP4 / MOV / WebM / GIF 视频，或 PNG / JPG / WebP 图片")
    if not data:
        raise ValueError("上传文件为空")
    if bezel_style not in VALID_BEZELS:
        bezel_style = "aurora-card"
    CUSTOM_DIR.mkdir(parents=True, exist_ok=True)
    cid = "custom-" + hashlib.md5(f"{time.time()}|{filename}|{len(data)}".encode()).hexdigest()[:8]
    saved_name = f"{cid}{ext}"
    dst = CUSTOM_DIR / saved_name
    dst.write_bytes(data)
    thumb_name = f"thumb_{cid}.jpg"
    thumb_path = CUSTOM_DIR / thumb_name
    try:
        if media_type == "video":
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-frames:v", "1",
                 "-vf", "scale=480:-2", "-q:v", "4", str(thumb_path)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        else:
            im = Image.open(dst).convert("RGB")
            im.thumbnail((480, 480), Image.Resampling.LANCZOS)
            im.save(thumb_path, format="JPEG", quality=86)
    except Exception:
        thumb_name = ""
    clean_name = (name or Path(filename).stem or "自定义背景卡").strip()[:32]
    entry = {
        "id": cid,
        "name": clean_name,
        "desc": (desc or ("自定义动态视频背景" if media_type == "video" else "自定义静态图片背景")).strip()[:64],
        "file": saved_name,
        "thumb": thumb_name,
        "media_type": media_type,
        "bezel_style": bezel_style,
        "uploaded_at": time.strftime("%Y-%m-%d %H:%M"),
    }
    items = _load_custom_index()
    items.insert(0, entry)
    _save_custom_index(items)
    return get_custom_card(cid) or dict(entry, custom=True)


def update_custom_card(cid: str, name: str | None = None, bezel_style: str | None = None, desc: str | None = None) -> dict:
    items = _load_custom_index()
    found = None
    for it in items:
        if it["id"] == cid:
            if name is not None and str(name).strip():
                it["name"] = str(name).strip()[:32]
            if bezel_style in VALID_BEZELS:
                it["bezel_style"] = bezel_style
            if desc is not None:
                it["desc"] = str(desc).strip()[:64]
            found = it
            break
    if not found:
        raise ValueError(f"找不到自定义背景卡：{cid}")
    _save_custom_index(items)
    return get_custom_card(cid) or found


def delete_custom_card(cid: str) -> dict:
    items = _load_custom_index()
    kept, removed = [], None
    for it in items:
        if it["id"] == cid:
            removed = it
        else:
            kept.append(it)
    if not removed:
        raise ValueError(f"找不到自定义背景卡：{cid}")
    for k in ("file", "thumb"):
        fn = removed.get(k)
        if fn:
            try:
                (CUSTOM_DIR / fn).unlink(missing_ok=True)
            except OSError:
                pass
    _save_custom_index(kept)
    return {"ok": True, "id": cid}

RATIO_MAP = {
    "1:1": 1.0,
    "3:4": 3.0 / 4.0,
    "4:3": 4.0 / 3.0,
    "16:9": 16.0 / 9.0,
    "9:16": 9.0 / 16.0,
}

# Bump when visual rendering changes to auto-invalidate render cache
RENDER_VER = "v1"

_FONT_CANDIDATES = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]

_MONO_CANDIDATES = [
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/SFNSMono.ttf",
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def _load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = _MONO_CANDIDATES if mono else _FONT_CANDIDATES
    for path in candidates:
        p = Path(path)
        if not p.exists():
            continue
        try:
            # PingFang.ttc index 2 is Semibold / Medium depending on macOS version; try index 1/2 safely
            idx = 0
            if bold and p.name == "PingFang.ttc":
                for try_idx in (2, 1, 0):
                    try:
                        return ImageFont.truetype(str(p), size, index=try_idx)
                    except Exception:
                        continue
            return ImageFont.truetype(str(p), size, index=idx)
        except Exception:
            continue
    return ImageFont.load_default()


def normalize_cfg(raw: dict | None) -> dict:
    raw = raw if isinstance(raw, dict) else {}
    tpl = str(raw.get("template") or "aurora-card").strip()
    if tpl not in VALID_TEMPLATES and not get_custom_card(tpl):
        tpl = "aurora-card"
    fr = str(raw.get("frame_ratio") or "auto").strip()
    if fr != "auto" and fr not in RATIO_MAP:
        fr = "auto"
    fit = str(raw.get("fit") or "cover").strip()
    if fit not in ("cover", "contain"):
        fit = "cover"
    valign = str(raw.get("valign") or "top").strip()
    if valign not in ("top", "center"):
        valign = "top"
    bmode = str(raw.get("broll_mode") or "auto").strip()
    if bmode not in ("auto", "frame", "full"):
        bmode = "auto"
    return {
        "enabled": bool(raw.get("enabled")),
        "template": tpl,
        "frame_ratio": fr,
        "fit": fit,
        "valign": valign,
        "broll_mode": bmode,
        "title": str(raw.get("title") or "").strip()[:48],
        "brand": str(raw.get("brand") or "").strip()[:48],
    }


def compute_window(cfg: dict, aspect: str, src_dims: tuple[int, int] = (0, 0)) -> dict:
    """Compute the simulated video frame rectangle {x, y, w, h} on the target canvas."""
    c = normalize_cfg(cfg)
    W, H = CANVAS.get(aspect, CANVAS["9x16"])

    # Determine target frame aspect ratio
    if c["frame_ratio"] in RATIO_MAP:
        ratio = RATIO_MAP[c["frame_ratio"]]
    else:
        vw, vh = src_dims or (0, 0)
        if vw > 0 and vh > 0:
            ratio = max(9.0 / 16.0, min(16.0 / 9.0, vw / vh))
        else:
            ratio = 1.0 if H >= W else (4.0 / 3.0)

    cc = get_custom_card(c["template"])
    btpl = cc.get("bezel_style", "aurora-card") if cc else c["template"]
    is_macos = btpl == "macos-window"
    is_tape = btpl == "grid-tape"

    if aspect == "9x16":
        mx = 76
        top_m = 220 if not is_macos else 255
        bot_m = 360 if c["valign"] == "top" else 220
    elif aspect == "3x4":
        mx = 76
        top_m = 165 if not is_macos else 200
        bot_m = 250 if c["valign"] == "top" else 165
    elif aspect == "16x9":
        mx = 150
        top_m = 115 if not is_macos else 148
        bot_m = 155 if c["valign"] == "top" else 115
    else:  # 1x1
        mx = 88
        top_m = 125 if not is_macos else 160
        bot_m = 175 if c["valign"] == "top" else 125

    if is_tape:
        top_m += 18
        mx += 10

    avail_w = max(200, W - 2 * mx)
    avail_h = max(200, H - top_m - bot_m)

    if avail_w / avail_h >= ratio:
        wh = avail_h
        ww = round(wh * ratio)
    else:
        ww = avail_w
        wh = round(ww / ratio)

    ww = max(160, (int(ww) // 2) * 2)
    wh = max(160, (int(wh) // 2) * 2)

    x = ((W - ww) // 2) // 2 * 2
    if c["valign"] == "top":
        y = top_m + int((avail_h - wh) * 0.42)
    else:
        y = (H - wh) // 2
        if is_macos:
            y = max(y, top_m)
    y = max(40, min(H - wh - 40, (int(y) // 2) * 2))

    return {"x": int(x), "y": int(y), "w": int(ww), "h": int(wh)}


# ───────────────────────── Dynamic Loop Video Renderer ─────────────────────────

def _render_loop_mp4(template: str, W: int, H: int, out_path: Path, seconds: int = 6, fps: int = 30):
    """Render a mathematically seamless looping background MP4 via NumPy + FFmpeg."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(".tmp.mp4")

    # Half-resolution render upscaled cleanly by FFmpeg (fast + smooth anti-aliased gradients)
    rw = max(160, (W // 2) // 2 * 2)
    rh = max(160, (H // 2) // 2 * 2)
    n_frames = seconds * fps

    # Normalized coordinate grids in [0, 1]
    xs = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :]  # (1, rw)
    ys = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]  # (rh, 1)
    aspect_corr = float(rw) / float(rh)

    # Pre-generate subtle static grain to prevent 8-bit gradient banding
    rng = np.random.default_rng(42)
    grain = rng.uniform(-1.6, 1.6, size=(rh, rw, 1)).astype(np.float32)

    # Precompute template-specific static helpers
    grid_mask = None
    particles = None
    if template == "grid-tape":
        # Architectural journal grid + subtle dot accents
        step = max(22, int(round(min(rw, rh) / 19)))
        gx = (np.arange(rw) % step == 0)[None, :]
        gy = (np.arange(rh) % step == 0)[:, None]
        grid_mask = (gx | gy).astype(np.float32)[:, :, None]
        # Floating subtle pastel crosses/sparkles (10 items)
        p_rng = np.random.default_rng(108)
        particles = [
            (
                float(p_rng.uniform(0.06, 0.94)),
                float(p_rng.uniform(0.06, 0.94)),
                float(p_rng.uniform(0.02, 0.05)),
                float(p_rng.uniform(0.0, 2 * math.pi)),
                float(p_rng.uniform(0.008, 0.015)),
            )
            for _ in range(10)
        ]
    elif template == "dark-viewfinder":
        # Floating micro bokeh particles (28 items)
        p_rng = np.random.default_rng(2026)
        particles = [
            (
                float(p_rng.uniform(0.04, 0.96)),
                float(p_rng.uniform(0.04, 0.96)),
                float(p_rng.uniform(0.018, 0.055)),
                float(p_rng.uniform(0.0, 2 * math.pi)),
                float(p_rng.uniform(0.003, 0.009)),
                float(p_rng.uniform(0.25, 0.75)),
            )
            for _ in range(28)
        ]

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{rw}x{rh}", "-r", str(fps),
        "-i", "-",
        "-vf", f"scale={W}:{H}:flags=bicubic",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(tmp_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    try:
        for i in range(n_frames):
            t = 2.0 * math.pi * (i / n_frames)

            if template == "aurora-card":
                # Deep midnight indigo base
                base = np.empty((rh, rw, 3), dtype=np.float32)
                base[:, :, 0] = 11.0 + 7.0 * (1.0 - ys)
                base[:, :, 1] = 13.0 + 9.0 * (1.0 - ys)
                base[:, :, 2] = 28.0 + 16.0 * (1.0 - ys)

                blobs = [
                    (0.24 + 0.16 * math.cos(t),        0.22 + 0.11 * math.sin(t),        0.48, (118.0, 82.0, 245.0), 0.72),
                    (0.78 + 0.14 * math.sin(t + 1.2),  0.30 + 0.13 * math.cos(t + 0.8),  0.46, (34.0, 198.0, 232.0), 0.60),
                    (0.66 + 0.17 * math.cos(t + 2.4),  0.78 + 0.10 * math.sin(t + 1.8),  0.52, (226.0, 92.0, 174.0), 0.52),
                    (0.22 + 0.13 * math.sin(t + 3.6),  0.74 + 0.12 * math.cos(t + 2.6),  0.46, (72.0, 108.0, 240.0), 0.56),
                ]
                img = base
                for cx, cy, rad, col, alpha in blobs:
                    dx = (xs - cx) * aspect_corr
                    dy = ys - cy
                    w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * alpha
                    img[:, :, 0] += w * col[0]
                    img[:, :, 1] += w * col[1]
                    img[:, :, 2] += w * col[2]
                img += grain

            elif template == "grid-tape":
                # Warm cream paper base (#F6F1E7)
                img = np.empty((rh, rw, 3), dtype=np.float32)
                img[:, :, 0] = 246.0 - 4.0 * ys
                img[:, :, 1] = 241.0 - 4.0 * ys
                img[:, :, 2] = 231.0 - 5.0 * ys

                # Soft drifting warm pastel watercolor washes
                washes = [
                    (0.20 + 0.12 * math.cos(t),        0.18 + 0.10 * math.sin(t),        0.46, (252.0, 224.0, 206.0), 0.42),
                    (0.82 + 0.10 * math.sin(t + 1.4),  0.80 + 0.11 * math.cos(t + 0.9),  0.50, (214.0, 234.0, 218.0), 0.44),
                    (0.78 + 0.11 * math.cos(t + 2.6),  0.22 + 0.09 * math.sin(t + 2.1),  0.42, (250.0, 236.0, 198.0), 0.40),
                ]
                for cx, cy, rad, col, alpha in washes:
                    dx = (xs - cx) * aspect_corr
                    dy = ys - cy
                    w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * alpha
                    img[:, :, 0] = img[:, :, 0] * (1.0 - w) + col[0] * w
                    img[:, :, 1] = img[:, :, 1] * (1.0 - w) + col[1] * w
                    img[:, :, 2] = img[:, :, 2] * (1.0 - w) + col[2] * w

                # Overlay architectural grid lines
                if grid_mask is not None:
                    grid_col = np.array([224.0, 214.0, 198.0], dtype=np.float32)
                    img = img * (1.0 - 0.55 * grid_mask) + grid_col * (0.55 * grid_mask)

                # Soft floating warm dots
                if particles:
                    for px, py, amp, ph, rad in particles:
                        cx = px + amp * math.cos(t + ph)
                        cy = py + amp * math.sin(t + ph)
                        dx = (xs - cx) * aspect_corr
                        dy = ys - cy
                        w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * 0.28
                        img[:, :, 0] = img[:, :, 0] * (1.0 - w) + 212.0 * w
                        img[:, :, 1] = img[:, :, 1] * (1.0 - w) + 178.0 * w
                        img[:, :, 2] = img[:, :, 2] * (1.0 - w) + 148.0 * w
                img += grain * 0.6

            elif template == "macos-window":
                # Airy Apple-style soft pastel mesh gradient
                img = np.empty((rh, rw, 3), dtype=np.float32)
                img[:, :, 0] = 236.0 + 10.0 * (1.0 - ys)
                img[:, :, 1] = 241.0 + 8.0 * (1.0 - ys)
                img[:, :, 2] = 250.0 + 4.0 * (1.0 - ys)

                blobs = [
                    (0.18 + 0.15 * math.cos(t),        0.16 + 0.12 * math.sin(t),        0.54, (172.0, 212.0, 255.0), 0.58),
                    (0.84 + 0.14 * math.sin(t + 1.1),  0.24 + 0.11 * math.cos(t + 0.7),  0.52, (224.0, 194.0, 255.0), 0.54),
                    (0.76 + 0.16 * math.cos(t + 2.3),  0.84 + 0.10 * math.sin(t + 1.9),  0.56, (180.0, 240.0, 224.0), 0.50),
                    (0.20 + 0.12 * math.sin(t + 3.5),  0.80 + 0.12 * math.cos(t + 2.8),  0.52, (255.0, 214.0, 226.0), 0.46),
                ]
                for cx, cy, rad, col, alpha in blobs:
                    dx = (xs - cx) * aspect_corr
                    dy = ys - cy
                    w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * alpha
                    img[:, :, 0] = img[:, :, 0] * (1.0 - w) + col[0] * w
                    img[:, :, 1] = img[:, :, 1] * (1.0 - w) + col[1] * w
                    img[:, :, 2] = img[:, :, 2] * (1.0 - w) + col[2] * w
                img += grain * 0.5

            elif template == "dark-viewfinder":
                # Deep filmic charcoal (#0B0D12)
                img = np.empty((rh, rw, 3), dtype=np.float32)
                img[:, :, 0] = 11.0 + 4.0 * (1.0 - ys)
                img[:, :, 1] = 13.0 + 5.0 * (1.0 - ys)
                img[:, :, 2] = 18.0 + 7.0 * (1.0 - ys)

                # Subtle drifting ambient film light leaks
                glows = [
                    (0.18 + 0.14 * math.cos(t),        0.24 + 0.10 * math.sin(t),        0.48, (46.0, 88.0, 118.0), 0.42),
                    (0.84 + 0.12 * math.sin(t + 1.7),  0.76 + 0.11 * math.cos(t + 1.2),  0.50, (124.0, 74.0, 42.0), 0.34),
                ]
                for cx, cy, rad, col, alpha in glows:
                    dx = (xs - cx) * aspect_corr
                    dy = ys - cy
                    w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * alpha
                    img[:, :, 0] += w * col[0]
                    img[:, :, 1] += w * col[1]
                    img[:, :, 2] += w * col[2]

                # Floating dust / bokeh micro-particles
                if particles:
                    for px, py, amp, ph, rad, br in particles:
                        cx = px + amp * math.cos(t + ph)
                        cy = py + amp * math.sin(t + ph)
                        dx = (xs - cx) * aspect_corr
                        dy = ys - cy
                        pulse = 0.72 + 0.28 * math.sin(t + ph * 2.0)
                        w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * (br * pulse)
                        img[:, :, 0] += w * 235.0
                        img[:, :, 1] += w * 224.0
                        img[:, :, 2] += w * 204.0
                img += grain * 1.1

            elif template == "cyber-grid":
                img = np.zeros((rh, rw, 3), dtype=np.float32)
                img[:, :, 0] = 7.0 + 6.0 * (1.0 - ys)
                img[:, :, 1] = 12.0 + 12.0 * (1.0 - ys)
                img[:, :, 2] = 24.0 + 22.0 * (1.0 - ys)
                orbs = [
                    (0.20 + 0.16 * math.cos(t), 0.25 + 0.12 * math.sin(t), 0.45, (14.0, 165.0, 233.0), 0.35),
                    (0.82 + 0.14 * math.sin(t + 1.2), 0.78 + 0.12 * math.cos(t), 0.48, (99.0, 102.0, 241.0), 0.38),
                ]
                for cx, cy, rad, col, alpha in orbs:
                    dx = (xs - cx) * aspect_corr
                    dy = ys - cy
                    w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * alpha
                    img[:, :, 0] += w * col[0]
                    img[:, :, 1] += w * col[1]
                    img[:, :, 2] += w * col[2]
                step = max(24.0, min(rw, rh) / 14.0)
                gx = np.abs(((xs * rw + (i / n_frames) * step) % step) - step * 0.5)
                gy = np.abs(((ys * rh + (i / n_frames) * step) % step) - step * 0.5)
                line_m = np.clip(1.0 - np.minimum(gx, gy) / 1.8, 0.0, 1.0)
                pulse_wave = 0.45 + 0.55 * np.exp(-((ys - ((i / n_frames) % 1.0)) ** 2) / 0.04)
                gm = line_m * (0.14 + 0.22 * pulse_wave)
                img[:, :, 0] += gm * 56.0
                img[:, :, 1] += gm * 218.0
                img[:, :, 2] += gm * 255.0
                img += grain * 0.5

            elif template == "editorial-paper":
                img = np.zeros((rh, rw, 3), dtype=np.float32)
                img[:, :, 0] = 244.0 - 5.0 * ys
                img[:, :, 1] = 239.0 - 6.0 * ys
                img[:, :, 2] = 230.0 - 7.0 * ys
                sun_x = 0.25 + 0.25 * math.sin(t)
                sun_y = 0.18 + 0.10 * math.cos(t)
                dx = (xs - sun_x) * aspect_corr
                dy = ys - sun_y
                sun = np.exp(-(dx * dx + dy * dy) / 0.55) * 14.0
                img[:, :, 0] += sun * 1.0
                img[:, :, 1] += sun * 0.88
                img[:, :, 2] += sun * 0.62
                weave = (np.sin(xs * rw * 0.85) * 0.5 + np.sin(ys * rh * 0.85) * 0.5) * 1.6
                img[:, :, 0] += weave
                img[:, :, 1] += weave
                img[:, :, 2] += weave
                img += grain * 0.65

            elif template == "sunset-glow":
                img = np.zeros((rh, rw, 3), dtype=np.float32)
                img[:, :, 0] = 36.0 + 48.0 * (1.0 - ys)
                img[:, :, 1] = 20.0 + 28.0 * (1.0 - ys)
                img[:, :, 2] = 48.0 + 24.0 * ys
                orbs = [
                    (0.22 + 0.18 * math.cos(t),        0.22 + 0.14 * math.sin(t),        0.55, (251.0, 146.0, 60.0),  0.65),
                    (0.78 + 0.16 * math.sin(t + 1.0),  0.42 + 0.16 * math.cos(t + 0.7),  0.54, (244.0, 114.0, 182.0), 0.58),
                    (0.45 + 0.18 * math.cos(t + 2.5),  0.80 + 0.12 * math.sin(t + 1.8),  0.56, (167.0, 139.0, 250.0), 0.52),
                ]
                for cx, cy, rad, col, alpha in orbs:
                    dx = (xs - cx) * aspect_corr
                    dy = ys - cy
                    w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * alpha
                    img[:, :, 0] += w * col[0]
                    img[:, :, 1] += w * col[1]
                    img[:, :, 2] += w * col[2]
                img += grain * 0.7

            elif template == "neon-glass":
                img = np.zeros((rh, rw, 3), dtype=np.float32)
                img[:, :, 0] = 15.0 + 16.0 * (1.0 - ys)
                img[:, :, 1] = 8.0 + 10.0 * ys
                img[:, :, 2] = 34.0 + 24.0 * (1.0 - ys)
                orbs = [
                    (0.24 + 0.22 * math.sin(t),        0.30 + 0.14 * math.cos(t),        0.48, (217.0, 70.0, 239.0),  0.56),
                    (0.76 + 0.20 * math.cos(t + 1.4),  0.68 + 0.16 * math.sin(t + 0.8),  0.50, (34.0, 211.0, 238.0),  0.48),
                    (0.50 + 0.16 * math.sin(t + 2.8),  0.16 + 0.10 * math.cos(t + 2.0),  0.44, (139.0, 92.0, 246.0),  0.50),
                ]
                for cx, cy, rad, col, alpha in orbs:
                    dx = (xs - cx) * aspect_corr
                    dy = ys - cy
                    w = np.exp(-(dx * dx + dy * dy) / (rad * rad)) * alpha
                    img[:, :, 0] += w * col[0]
                    img[:, :, 1] += w * col[1]
                    img[:, :, 2] += w * col[2]
                img += grain * 0.65

            frame_u8 = np.clip(img, 0, 255).astype(np.uint8)
            proc.stdin.write(frame_u8.tobytes())
    finally:
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise RuntimeError(f"bg_card ffmpeg render failed (rc={rc}): {err[:400]}")

    tmp_path.replace(out_path)


def _prepare_custom_loop_mp4(src_path: Path, media_type: str, W: int, H: int, out_path: Path):
    """Convert a user-uploaded video/GIF or image into a clean WxH 30fps loopable MP4."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(".tmp.mp4")
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,format=yuv420p"
    if media_type == "image":
        cmd = [
            "ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(src_path), "-t", "6",
            "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp_path),
        ]
    else:
        cmd = [
            "ffmpeg", "-v", "error", "-y", "-i", str(src_path),
            "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp_path),
        ]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise RuntimeError(f"custom bg_card ffmpeg failed: {r.stderr.decode('utf-8', errors='ignore')[:300]}")
    tmp_path.replace(out_path)


# ───────────────────────── RGBA Cutout Bezel PNG Renderer ─────────────────────────

def _draw_centered_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill, shadow_fill=None):
    if not text:
        return
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    tx = cx - tw / 2.0
    if shadow_fill is not None:
        draw.text((tx, y + 2), text, font=font, fill=shadow_fill)
    draw.text((tx, y), text, font=font, fill=fill)


def _punch_rounded_cutout(canvas: Image.Image, box: tuple[int, int, int, int], radius: int):
    """Anti-aliased (2x supersampled) transparent rounded-rectangle cutout on an RGBA image."""
    W, H = canvas.size
    scale = 2
    mask = Image.new("L", (W * scale, H * scale), 255)
    md = ImageDraw.Draw(mask)
    x0, y0, x1, y1 = box
    md.rounded_rectangle(
        [x0 * scale, y0 * scale, x1 * scale, y1 * scale],
        radius=radius * scale,
        fill=0,
    )
    mask = mask.resize((W, H), Image.Resampling.LANCZOS)
    # Multiply existing alpha with mask
    r, g, b, a = canvas.split()
    a_np = (np.asarray(a, dtype=np.float32) * (np.asarray(mask, dtype=np.float32) / 255.0)).astype(np.uint8)
    canvas.putalpha(Image.fromarray(a_np, mode="L"))


def _add_drop_shadow(W: int, H: int, box: tuple[int, int, int, int], radius: int,
                     offset_y: int = 18, blur: int = 34, alpha: int = 115, color=(0, 0, 0)) -> Image.Image:
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    x0, y0, x1, y1 = box
    sd.rounded_rectangle([x0, y0 + offset_y, x1, y1 + offset_y], radius=radius, fill=(color[0], color[1], color[2], alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur))


def _render_bezel_png(cfg: dict, W: int, H: int, win: dict, out_path: Path):
    """Render pixel-perfect transparent-cutout Bezel PNG matching canvas size."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(".tmp.png")

    cc = get_custom_card(cfg["template"])
    tpl = cc.get("bezel_style", "aurora-card") if cc else cfg["template"]
    title = cfg.get("title", "")
    brand = cfg.get("brand", "")
    x, y, w, h = win["x"], win["y"], win["w"], win["h"]
    cut_box = (x, y, x + w, y + h)
    s = min(W, H) / 1080.0  # responsive scale factor

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    if tpl == "aurora-card":
        r = max(18, int(round(30 * s)))
        # Soft dark elevation shadow around video window
        shadow = _add_drop_shadow(W, H, cut_box, radius=r, offset_y=int(18 * s), blur=int(36 * s), alpha=130)
        canvas = Image.alpha_composite(canvas, shadow)

        # Subtle luminous outer rim
        rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rim)
        pad = max(3, int(round(4 * s)))
        rd.rounded_rectangle(
            [x - pad, y - pad, x + w + pad, y + h + pad],
            radius=r + pad,
            fill=(255, 255, 255, 36),
            outline=(255, 255, 255, 130),
            width=max(2, int(round(2 * s))),
        )
        canvas = Image.alpha_composite(canvas, rim)
        # Punch crisp transparent window
        _punch_rounded_cutout(canvas, cut_box, radius=r)

        # Crisp inner hairline highlight along rounded rim
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle(
            [x - 1, y - 1, x + w + 1, y + h + 1],
            radius=r,
            outline=(255, 255, 255, 115),
            width=max(2, int(round(2 * s))),
        )
        canvas = Image.alpha_composite(canvas, ov)

        td = ImageDraw.Draw(canvas)
        if title:
            f_title = _load_font(int(round(40 * s)), bold=True)
            ty = max(int(36 * s), y - int(84 * s))
            _draw_centered_text(td, W / 2.0, ty, title, f_title, (248, 250, 255, 245), (0, 0, 0, 120))
        if brand:
            f_brand = _load_font(int(round(26 * s)), bold=False)
            by = min(H - int(58 * s), y + h + int(34 * s))
            _draw_centered_text(td, W / 2.0, by, brand, f_brand, (226, 232, 245, 195), (0, 0, 0, 100))

    elif tpl == "grid-tape":
        r = max(10, int(round(14 * s)))
        mat = max(16, int(round(22 * s)))
        mat_bot = max(24, int(round(34 * s)))
        outer_box = (x - mat, y - mat, x + w + mat, y + h + mat_bot)

        # Soft warm paper drop shadow
        shadow = _add_drop_shadow(W, H, outer_box, radius=r + 6, offset_y=int(14 * s), blur=int(26 * s), alpha=72, color=(68, 54, 40))
        canvas = Image.alpha_composite(canvas, shadow)

        # Crisp warm-white polaroid mat card
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle(
            outer_box,
            radius=r + 6,
            fill=(255, 253, 249, 252),
            outline=(218, 206, 188, 230),
            width=max(2, int(round(2 * s))),
        )
        canvas = Image.alpha_composite(canvas, card)
        _punch_rounded_cutout(canvas, cut_box, radius=r)

        # Subtle inner photo border
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle(
            [x - 1, y - 1, x + w + 1, y + h + 1],
            radius=r,
            outline=(205, 192, 174, 180),
            width=max(1, int(round(1.5 * s))),
        )
        canvas = Image.alpha_composite(canvas, ov)

        # Two translucent angled washi tape strips at top-left and top-right corners
        tape_w = int(round(138 * s))
        tape_h = int(round(38 * s))
        for side, angle, col in (
            ("left", -24, (176, 198, 174, 196)),   # sage washi tape
            ("right", 22, (232, 182, 146, 196)),   # warm terracotta washi tape
        ):
            tape = Image.new("RGBA", (tape_w, tape_h), (0, 0, 0, 0))
            td_t = ImageDraw.Draw(tape)
            td_t.rectangle([0, 0, tape_w, tape_h], fill=col)
            # Subtle diagonal stripe texture on tape
            for sx in range(-tape_h, tape_w + tape_h, max(10, int(14 * s))):
                td_t.line([(sx, 0), (sx + tape_h, tape_h)], fill=(255, 255, 255, 42), width=max(2, int(3 * s)))
            rot = tape.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
            cx_t = outer_box[0] + int(22 * s) if side == "left" else outer_box[2] - int(22 * s)
            cy_t = outer_box[1] + int(6 * s)
            canvas.alpha_composite(rot, (int(cx_t - rot.width / 2), int(cy_t - rot.height / 2)))

        td = ImageDraw.Draw(canvas)
        if title:
            f_title = _load_font(int(round(38 * s)), bold=True)
            ty = max(int(34 * s), outer_box[1] - int(74 * s))
            _draw_centered_text(td, W / 2.0, ty, title, f_title, (56, 48, 40, 245))
        if brand:
            f_brand = _load_font(int(round(24 * s)), bold=False)
            by = min(H - int(52 * s), outer_box[3] + int(22 * s))
            _draw_centered_text(td, W / 2.0, by, brand, f_brand, (124, 110, 96, 215))

    elif tpl == "macos-window":
        r_out = max(18, int(round(22 * s)))
        tb_h = max(44, int(round(56 * s)))
        border = max(2, int(round(3 * s)))
        outer_box = (x - border, y - tb_h, x + w + border, y + h + border)

        # Soft macOS elevation shadow
        shadow = _add_drop_shadow(W, H, outer_box, radius=r_out, offset_y=int(22 * s), blur=int(38 * s), alpha=86, color=(20, 32, 56))
        canvas = Image.alpha_composite(canvas, shadow)

        # Frosted light window chrome
        win_img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wd = ImageDraw.Draw(win_img)
        wd.rounded_rectangle(
            outer_box,
            radius=r_out,
            fill=(250, 251, 254, 242),
            outline=(255, 255, 255, 235),
            width=max(2, int(round(2 * s))),
        )
        # Subtle outer grey stroke
        wd.rounded_rectangle(
            outer_box,
            radius=r_out,
            outline=(15, 23, 42, 42),
            width=max(1, int(round(1.5 * s))),
        )
        # Titlebar bottom divider
        wd.line([(x, y - 1), (x + w, y - 1)], fill=(15, 23, 42, 26), width=max(1, int(round(1.5 * s))))

        # 3 macOS traffic light buttons
        dot_r = max(6, int(round(8.5 * s)))
        dot_y = y - tb_h // 2
        dot_x0 = x + int(round(26 * s))
        dot_gap = int(round(28 * s))
        for idx, (fill_c, rim_c) in enumerate((
            ((255, 95, 86, 255), (224, 68, 62, 255)),
            ((255, 189, 46, 255), (222, 161, 35, 255)),
            ((39, 201, 63, 255), (26, 171, 41, 255)),
        )):
            cx_d = dot_x0 + idx * dot_gap
            wd.ellipse([cx_d - dot_r, dot_y - dot_r, cx_d + dot_r, dot_y + dot_r], fill=fill_c, outline=rim_c, width=1)

        # Optional title centered inside macOS titlebar
        if title:
            f_tb = _load_font(int(round(24 * s)), bold=True)
            bbox = wd.textbbox((0, 0), title, font=f_tb)
            th = bbox[3] - bbox[1]
            _draw_centered_text(wd, x + w / 2.0, dot_y - th / 2.0 - bbox[1], title, f_tb, (51, 65, 85, 235))

        canvas = Image.alpha_composite(canvas, win_img)
        # Cutout the video area cleanly (square top edge flush with titlebar, rounded bottom corners)
        # We punch a rounded cutout for the bottom and square top via mask
        scale = 2
        mask = Image.new("L", (W * scale, H * scale), 255)
        md = ImageDraw.Draw(mask)
        r_in = max(12, r_out - border)
        md.rounded_rectangle([x * scale, y * scale, (x + w) * scale, (y + h) * scale], radius=r_in * scale, fill=0)
        # Fill top corners of cutout square so video meets titlebar cleanly
        md.rectangle([x * scale, y * scale, (x + w) * scale, (y + r_in) * scale], fill=0)
        mask = mask.resize((W, H), Image.Resampling.LANCZOS)
        r_c, g_c, b_c, a_c = canvas.split()
        a_np = (np.asarray(a_c, dtype=np.float32) * (np.asarray(mask, dtype=np.float32) / 255.0)).astype(np.uint8)
        canvas.putalpha(Image.fromarray(a_np, mode="L"))

        if brand:
            td = ImageDraw.Draw(canvas)
            f_brand = _load_font(int(round(25 * s)), bold=False)
            by = min(H - int(54 * s), outer_box[3] + int(28 * s))
            _draw_centered_text(td, W / 2.0, by, brand, f_brand, (51, 65, 85, 190))

    elif tpl == "dark-viewfinder":
        r = max(6, int(round(8 * s)))
        shadow = _add_drop_shadow(W, H, cut_box, radius=r, offset_y=int(14 * s), blur=int(32 * s), alpha=150)
        canvas = Image.alpha_composite(canvas, shadow)

        # Crisp dark border + punch transparent center
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(frame)
        pad = max(10, int(round(14 * s)))
        fd.rounded_rectangle(
            [x - pad, y - pad, x + w + pad, y + h + pad],
            radius=r + 4,
            fill=(16, 19, 26, 200),
            outline=(255, 255, 255, 45),
            width=max(1, int(round(1.5 * s))),
        )
        canvas = Image.alpha_composite(canvas, frame)
        _punch_rounded_cutout(canvas, cut_box, radius=r)

        # Viewfinder L-shaped corner brackets & subtle HUD
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hud)
        blen = max(24, int(round(36 * s)))
        bwid = max(3, int(round(4 * s)))
        bpad = max(14, int(round(18 * s)))
        bx0, by0, bx1, by1 = x - bpad, y - bpad, x + w + bpad, y + h + bpad
        bcol = (242, 236, 224, 230)
        # Top-left
        hd.line([(bx0, by0 + blen), (bx0, by0), (bx0 + blen, by0)], fill=bcol, width=bwid)
        # Top-right
        hd.line([(bx1 - blen, by0), (bx1, by0), (bx1, by0 + blen)], fill=bcol, width=bwid)
        # Bottom-left
        hd.line([(bx0, by1 - blen), (bx0, by1), (bx0 + blen, by1)], fill=bcol, width=bwid)
        # Bottom-right
        hd.line([(bx1 - blen, by1), (bx1, by1), (bx1, by1 - blen)], fill=bcol, width=bwid)

        # Top-left REC dot + label above frame
        f_hud = _load_font(int(round(20 * s)), bold=True, mono=True)
        hud_y = max(int(24 * s), by0 - int(34 * s))
        dot_r = max(5, int(round(6.5 * s)))
        hd.ellipse([bx0 + 2, hud_y + int(6 * s) - dot_r, bx0 + 2 + dot_r * 2, hud_y + int(6 * s) + dot_r], fill=(239, 68, 68, 245))
        hd.text((bx0 + dot_r * 2 + int(10 * s), hud_y - int(4 * s)), "REC", font=f_hud, fill=(242, 236, 224, 225))

        # Top-right camera spec HUD
        spec_txt = "4K  30FPS  ISO 400"
        sb = hd.textbbox((0, 0), spec_txt, font=f_hud)
        hd.text((bx1 - (sb[2] - sb[0]), hud_y - int(4 * s)), spec_txt, font=f_hud, fill=(214, 208, 196, 175))

        canvas = Image.alpha_composite(canvas, hud)

        td = ImageDraw.Draw(canvas)
        if title:
            f_title = _load_font(int(round(36 * s)), bold=True)
            ty = max(int(28 * s), by0 - int(86 * s))
            _draw_centered_text(td, W / 2.0, ty, title, f_title, (246, 242, 234, 245), (0, 0, 0, 140))
        if brand:
            f_brand = _load_font(int(round(22 * s)), bold=False, mono=True)
            by = min(H - int(48 * s), by1 + int(22 * s))
            _draw_centered_text(td, W / 2.0, by, brand, f_brand, (214, 208, 196, 185), (0, 0, 0, 130))

    elif tpl == "cyber-grid":
        rad = max(12, int(round(18 * s)))
        pad = max(8, int(round(12 * s)))
        outer = (x - pad, y - pad, x + w + pad, y + h + pad)
        canvas = Image.alpha_composite(canvas, _add_drop_shadow(W, H, outer, radius=rad + 4, offset_y=0, blur=max(16, int(24 * s)), alpha=95))
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(frame)
        fd.rounded_rectangle(outer, radius=rad + 4, fill=(8, 18, 36, 170), outline=(56, 189, 248, 220), width=max(2, int(round(2.5 * s))))
        cl = max(24, int(round(36 * s)))
        cw = max(4, int(round(5 * s)))
        bx0, by0, bx1, by1 = outer[0] - 4, outer[1] - 4, outer[2] + 4, outer[3] + 4
        col_c = (34, 211, 238, 250)
        for pts in [
            [(bx0, by0 + cl), (bx0, by0), (bx0 + cl, by0)],
            [(bx1 - cl, by0), (bx1, by0), (bx1, by0 + cl)],
            [(bx0, by1 - cl), (bx0, by1), (bx0 + cl, by1)],
            [(bx1 - cl, by1), (bx1, by1), (bx1, by1 - cl)],
        ]:
            fd.line(pts, fill=col_c, width=cw, joint="curve")
        canvas = Image.alpha_composite(canvas, frame)
        _punch_rounded_cutout(canvas, cut_box, rad)
        td = ImageDraw.Draw(canvas)
        if title:
            f_title = _load_font(int(round(38 * s)), bold=True)
            _draw_centered_text(td, W / 2.0, max(int(36 * s), outer[1] - int(72 * s)), title, f_title, (224, 242, 254, 248), (0, 0, 0, 140))
        if brand:
            f_brand = _load_font(int(round(22 * s)), bold=False, mono=True)
            _draw_centered_text(td, W / 2.0, min(H - int(52 * s), outer[3] + int(24 * s)), brand, f_brand, (125, 211, 252, 210), (0, 0, 0, 120))

    elif tpl == "editorial-paper":
        pad = max(14, int(round(20 * s)))
        outer = (x - pad, y - pad, x + w + pad, y + h + pad)
        canvas = Image.alpha_composite(canvas, _add_drop_shadow(W, H, outer, radius=2, offset_y=max(6, int(10 * s)), blur=max(12, int(18 * s)), alpha=55))
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(frame)
        fd.rectangle(outer, fill=(252, 249, 243, 245), outline=(28, 25, 23, 220), width=max(2, int(round(2.5 * s))))
        inner_rule = (outer[0] + 6, outer[1] + 6, outer[2] - 6, outer[3] - 6)
        fd.rectangle(inner_rule, outline=(28, 25, 23, 120), width=max(1, int(round(1.2 * s))))
        canvas = Image.alpha_composite(canvas, frame)
        _punch_rounded_cutout(canvas, cut_box, 2)
        td = ImageDraw.Draw(canvas)
        if title:
            f_title = _load_font(int(round(40 * s)), bold=True)
            _draw_centered_text(td, W / 2.0, max(int(36 * s), outer[1] - int(78 * s)), title, f_title, (28, 25, 23, 240))
        if brand:
            f_brand = _load_font(int(round(22 * s)), bold=False, mono=True)
            _draw_centered_text(td, W / 2.0, min(H - int(52 * s), outer[3] + int(22 * s)), brand, f_brand, (87, 83, 78, 200))

    elif tpl == "sunset-glow":
        rad = max(22, int(round(32 * s)))
        pad = max(12, int(round(16 * s)))
        outer = (x - pad, y - pad, x + w + pad, y + h + pad)
        canvas = Image.alpha_composite(canvas, _add_drop_shadow(W, H, outer, radius=rad + 6, offset_y=max(10, int(14 * s)), blur=max(20, int(30 * s)), alpha=110))
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(frame)
        fd.rounded_rectangle(outer, radius=rad + 6, fill=(255, 248, 242, 72), outline=(255, 237, 213, 225), width=max(2, int(round(3 * s))))
        canvas = Image.alpha_composite(canvas, frame)
        _punch_rounded_cutout(canvas, cut_box, rad)
        td = ImageDraw.Draw(canvas)
        if title:
            f_title = _load_font(int(round(40 * s)), bold=True)
            _draw_centered_text(td, W / 2.0, max(int(36 * s), outer[1] - int(74 * s)), title, f_title, (255, 251, 247, 248), (60, 20, 40, 130))
        if brand:
            f_brand = _load_font(int(round(24 * s)), bold=False)
            _draw_centered_text(td, W / 2.0, min(H - int(54 * s), outer[3] + int(24 * s)), brand, f_brand, (255, 237, 213, 215), (60, 20, 40, 120))

    elif tpl == "neon-glass":
        rad = max(20, int(round(28 * s)))
        pad = max(10, int(round(14 * s)))
        outer = (x - pad, y - pad, x + w + pad, y + h + pad)
        canvas = Image.alpha_composite(canvas, _add_drop_shadow(W, H, outer, radius=rad + 6, offset_y=0, blur=max(22, int(32 * s)), alpha=115))
        frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(frame)
        fd.rounded_rectangle(outer, radius=rad + 6, fill=(24, 12, 46, 150), outline=(232, 121, 249, 235), width=max(3, int(round(3.5 * s))))
        inner_o = (outer[0] + 4, outer[1] + 4, outer[2] - 4, outer[3] - 4)
        fd.rounded_rectangle(inner_o, radius=rad + 3, outline=(34, 211, 238, 175), width=max(1, int(round(1.5 * s))))
        canvas = Image.alpha_composite(canvas, frame)
        _punch_rounded_cutout(canvas, cut_box, rad)
        td = ImageDraw.Draw(canvas)
        if title:
            f_title = _load_font(int(round(40 * s)), bold=True)
            _draw_centered_text(td, W / 2.0, max(int(36 * s), outer[1] - int(74 * s)), title, f_title, (250, 232, 255, 250), (20, 6, 40, 150))
        if brand:
            f_brand = _load_font(int(round(22 * s)), bold=False, mono=True)
            _draw_centered_text(td, W / 2.0, min(H - int(52 * s), outer[3] + int(24 * s)), brand, f_brand, (165, 243, 252, 215), (20, 6, 40, 130))

    elif tpl == "none":
        td = ImageDraw.Draw(canvas)
        if title:
            f_title = _load_font(int(round(40 * s)), bold=True)
            _draw_centered_text(td, W / 2.0, max(int(36 * s), y - int(74 * s)), title, f_title, (255, 255, 255, 245), (0, 0, 0, 140))
        if brand:
            f_brand = _load_font(int(round(24 * s)), bold=False)
            _draw_centered_text(td, W / 2.0, min(H - int(52 * s), y + h + int(24 * s)), brand, f_brand, (255, 255, 255, 210), (0, 0, 0, 120))

    canvas.save(tmp_path, format="PNG", optimize=True)
    tmp_path.replace(out_path)


# ───────────────────────── Public Cached Entrypoint ─────────────────────────

def render_bg_card(cfg: dict, aspect: str, src_dims: tuple[int, int] = (0, 0), cache_dir: Path | None = None) -> dict:
    """Ensure loop MP4 and cutout bezel PNG exist in cache_dir and return paths + window geometry."""
    c = normalize_cfg(cfg)
    W, H = CANVAS.get(aspect, CANVAS["9x16"])
    win = compute_window(c, aspect, src_dims)

    if cache_dir is None:
        cache_dir = (_OP.WORK / "render_cache" / "bgcard") if _OP is not None else (ROOT_DIR / "_work" / "render_cache" / "bgcard")
    cache_dir.mkdir(parents=True, exist_ok=True)

    cc = get_custom_card(c["template"])
    if cc:
        src_p = CUSTOM_DIR / cc["file"]
        st_ = src_p.stat()
        loop_key = hashlib.md5(f"{RENDER_VER}|custom|{cc['id']}|{st_.st_size}|{int(st_.st_mtime)}|{aspect}".encode()).hexdigest()[:12]
        loop_path = cache_dir / f"loop_{cc['id']}_{aspect}_{loop_key}.mp4"
        if not loop_path.exists() or loop_path.stat().st_size < 1024:
            _prepare_custom_loop_mp4(src_p, cc.get("media_type", "video"), W, H, loop_path)
        bezel_tag = f"custom:{cc['id']}:{cc.get('bezel_style', 'aurora-card')}"
    else:
        loop_key = hashlib.md5(f"{RENDER_VER}|{c['template']}|{aspect}".encode()).hexdigest()[:12]
        loop_path = cache_dir / f"loop_{c['template']}_{aspect}_{loop_key}.mp4"
        if not loop_path.exists() or loop_path.stat().st_size < 1024:
            _render_loop_mp4(c["template"], W, H, loop_path)
        bezel_tag = c["template"]

    # Bezel PNG depends on template/bezel_style + aspect + window + title + brand + RENDER_VER
    bezel_sig = json.dumps({
        "v": RENDER_VER,
        "t": bezel_tag,
        "a": aspect,
        "w": win,
        "title": c["title"],
        "brand": c["brand"],
    }, ensure_ascii=False, sort_keys=True)
    bezel_key = hashlib.md5(bezel_sig.encode()).hexdigest()[:12]
    bezel_path = cache_dir / f"bezel_{c['template']}_{aspect}_{bezel_key}.png"
    if not bezel_path.exists() or bezel_path.stat().st_size < 256:
        _render_bezel_png(c, W, H, win, bezel_path)

    return {
        "loop": loop_path,
        "bezel": bezel_path,
        "window": win,
        "fit": c["fit"],
        "cfg": c,
    }
