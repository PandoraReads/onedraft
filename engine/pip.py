"""口播小窗：剪映原生蒙版 + 缩放 + 位移。
pip(seg, canvas, material, corner, shape, size_px, margin_px)
  corner: tl / tr / bl / br
  shape:  circle 圆窗 | roundrect 圆角方窗（3:4 竖向）
  size_px: 圆窗=直径；方窗=窗口高度（画布像素）
蒙版中心默认在素材中心；人像偏上时用 face_dy（素材像素，正=向上）微调。"""
import pyJianYingDraft as d
def pip(seg, canvas, material, corner="br", shape="circle", size_px=320, margin_px=40, mask_h=0.5, round_corner=32, face_dy=0, ratio=0.75):
    """corner：tl/tr/bl/br 四角，bc/tc 下方 / 上方居中；ratio：圆角矩形窗口的宽高比（默认 3:4 竖向）。"""
    W, H = canvas; w, h = material
    f = min(W / w, H / h)                       # 剪映"适应画布"时的缩放
    if shape == "circle":
        mask_h = min(mask_h, w / h * 0.98)      # 圆的直径不能超过素材宽度
        seg.add_mask(d.MaskType.圆形, size=mask_h, center_y=face_dy, feather=0)
        win_w = win_h = size_px
    else:
        rect_w = min(0.98, mask_h * h * ratio / w)   # 窗口宽高比 ratio（默认 3:4 竖向）
        seg.add_mask(d.MaskType.矩形, size=mask_h, rect_width=rect_w, round_corner=round_corner, center_y=face_dy)
        win_h = size_px; win_w = size_px * rect_w * w / (mask_h * h)
    s = size_px / (mask_h * h * f)
    cx = W / 2 if corner in ("bc", "tc") else margin_px + win_w / 2 if corner in ("tl", "bl") else W - margin_px - win_w / 2
    cy = margin_px + win_h / 2 if corner in ("tl", "tr", "tc") else H - margin_px - win_h / 2
    # 蒙版中心随 face_dy 偏移后，画面上的偏移量 = face_dy * f * s（向上为正）
    tx = (cx - W / 2) / (W / 2)
    ty = (H / 2 - cy) / (H / 2) - face_dy * f * s / (H / 2)
    seg.clip_settings = d.ClipSettings(scale_x=s, scale_y=s, transform_x=tx, transform_y=ty)
    return seg
