"""竖版标题预设：剪映原生文字（字体 + 描边 + 阴影 + 底色 + 入场动画），在剪映里可直接改。
title_segment(text, timerange, preset, center_y_px, canvas=(1080,1920))"""
import pyJianYingDraft as d
H = lambda hexs: tuple(int(hexs[i:i+2], 16) / 255 for i in (1, 3, 5))
PRESETS = {
  "荧光便签": dict(font="得意黑", color="#1E1E1E", size=15, border=None, shadow=None,
                 bg=dict(color="#FFD84D", style=1, alpha=1.0, round_radius=0.35, height=0.20, width=0.16), intro="弹入"),
  "综艺描边": dict(font="优设标题黑", color="#FFFFFF", size=16, border=("#111111", 75), shadow=("#000000", 0.55, 4, 8), bg=None, intro="放大震动"),
  "手帐描边": dict(font="庞门正道标题体", color="#2B2622", size=16, border=("#FFFFFF", 80), shadow=("#FFC93C", 1.0, 0, 9), bg=None, intro="逐字弹跳"),
  "撞色描边": dict(font="抖音美好体", color="#2F6FD6", size=16, border=("#FFFFFF", 75), shadow=("#1F2C3A", 0.6, 3, 8), bg=None, intro="波浪弹入"),
}
def title_segment(text, tr, preset, center_y, canvas=(1080, 1920)):
    P = PRESETS[preset]; W, Hh = canvas
    kw = dict(font=d.FontType[P["font"]],
              style=d.TextStyle(size=P["size"], bold=True, color=H(P["color"]), align=1, line_spacing=4),
              clip_settings=d.ClipSettings(transform_y=(Hh / 2 - center_y) / (Hh / 2)))
    if P["border"]: kw["border"] = d.TextBorder(color=H(P["border"][0]), width=P["border"][1])
    if P["shadow"]: kw["shadow"] = d.TextShadow(color=H(P["shadow"][0]), alpha=P["shadow"][1], diffuse=P["shadow"][2], distance=P["shadow"][3], angle=-45)
    if P["bg"]: kw["background"] = d.TextBackground(**P["bg"])
    seg = d.TextSegment(text, tr, **kw)
    seg.add_animation(d.TextIntro[P["intro"]])
    return seg

# ===== 常用（2026-12-03 在剪映里调出并指定）=====
FAVORITE_FONTS = ["新青年体", "抖音美好体"]
# 剪映"背景装饰/气泡"：缓存文件夹名即 ID（effect_id 与 resource_id 先按同一值写入，待在剪映里验证）
BUBBLES = {"云朵": "6821385568354570765", "爱心": "6821385441564955143"}
PRESETS.update({
  "常用·新青年体+云朵": dict(font="新青年体", color="#2B2622", size=16, border=("#FFFFFF", 60), shadow=None, bg=None, intro="弹入", bubble="云朵"),
  "常用·抖音美好体+爱心": dict(font="抖音美好体", color="#2B2622", size=16, border=("#FFFFFF", 60), shadow=None, bg=None, intro="波浪弹入", bubble="爱心"),
})
_old_title_segment = title_segment
def title_segment(text, tr, preset, center_y, canvas=(1080, 1920)):
    seg = _old_title_segment(text, tr, preset, center_y, canvas)
    b = PRESETS[preset].get("bubble")
    if b:
        seg.add_bubble(BUBBLES[b], BUBBLES[b])
    return seg
# 常用标题样式（按使用频率排序）：撞色描边（第四段，口碑最好）+ 两款常用字体组合
FAVORITE_TITLES = ["撞色描边", "常用·新青年体+云朵", "常用·抖音美好体+爱心"]
