"""竖版标题预设：剪映原生文字（字体 + 描边 + 阴影 + 底色 + 入场动画），在剪映里可直接改。
title_segment(text, timerange, preset, center_y_px, canvas=(1080,1920))"""
import pyJianYingDraft as d
H = lambda hexs: tuple(int(hexs[i:i+2], 16) / 255 for i in (1, 3, 5))
PRESETS = {
  "砖红批注": dict(font="字语叙黑体_粗体",color="#FFFFFF",size=14,border=None,shadow=None,
             bg=dict(color="#AC3D24",style=1,alpha=1.0,round_radius=.18,height=.18,width=.2),intro=None),
  "青玉结论": dict(font="字语叙黑体_粗体",color="#FFFFFF",size=14,border=None,shadow=None,
             bg=dict(color="#007960",style=1,alpha=1.0,round_radius=.18,height=.18,width=.2),intro=None),
  "青柠进度": dict(font="字语叙黑体_粗体",color="#132017",size=14,border=None,shadow=None,
             bg=dict(color="#C2F75A",style=1,alpha=1.0,round_radius=.18,height=.18,width=.2),intro=None),
  "蓝墨分区": dict(font="字语叙黑体_粗体",color="#FFFFFF",size=14,border=None,shadow=None,
             bg=dict(color="#235FB4",style=1,alpha=1.0,round_radius=.18,height=.18,width=.2),intro=None),
  "荧光便签": dict(font="得意黑", color="#1E1E1E", size=15, border=None, shadow=None,
                 bg=dict(color="#FFD84D", style=1, alpha=1.0, round_radius=0.35, height=0.20, width=0.16), intro="弹入"),
  "综艺描边": dict(font="优设标题黑", color="#FFFFFF", size=16, border=("#111111", 75), shadow=("#000000", 0.55, 4, 8), bg=None, intro="放大震动"),
  "手帐描边": dict(font="庞门正道标题体", color="#2B2622", size=16, border=("#FFFFFF", 80), shadow=("#FFC93C", 1.0, 0, 9), bg=None, intro="逐字弹跳"),
  "撞色描边": dict(font="抖音美好体", color="#2F6FD6", size=16, border=("#FFFFFF", 75), shadow=("#1F2C3A", 0.6, 3, 8), bg=None, intro="波浪弹入"),
}
def _base_title(text, tr, preset, center_y, canvas, settings):
    P = PRESETS[preset]; W, Hh = canvas
    kw = dict(font=d.FontType[P["font"]],
              style=d.TextStyle(size=P["size"], bold=True, color=H(P["color"]), align=1, line_spacing=4),
              clip_settings=d.ClipSettings(transform_x=2*settings.get("x",W/2)/W-1,transform_y=(Hh / 2 - center_y) / (Hh / 2)))
    if P["border"]: kw["border"] = d.TextBorder(color=H(P["border"][0]), width=P["border"][1])
    if P["shadow"]: kw["shadow"] = d.TextShadow(color=H(P["shadow"][0]), alpha=P["shadow"][1], diffuse=P["shadow"][2], distance=P["shadow"][3], angle=-45)
    if P["bg"]: kw["background"] = d.TextBackground(**P["bg"])
    seg = d.TextSegment(text, tr, **kw)
    if P.get("intro") and settings.get("anim_in") is None: seg.add_animation(d.TextIntro[P["intro"]])   # 12-11 重点词弹字：入场动画由导演稿里拖的文字动画决定
    return seg

# ===== 常用（2026-12-03 在剪映里调出并指定）=====
FAVORITE_FONTS = ["新青年体", "抖音美好体"]
# 剪映"背景装饰/气泡"：缓存文件夹名即 ID（effect_id 与 resource_id 先按同一值写入，待在剪映里验证）
BUBBLES = {"云朵": "6821385568354570765", "爱心": "6821385441564955143"}
PRESETS.update({
  "常用·新青年体+云朵": dict(font="新青年体", color="#2B2622", size=16, border=("#FFFFFF", 60), shadow=None, bg=None, intro="弹入", bubble="云朵"),
  "常用·抖音美好体+爱心": dict(font="抖音美好体", color="#2B2622", size=16, border=("#FFFFFF", 60), shadow=None, bg=None, intro="波浪弹入", bubble="爱心"),
})
def title_segment(text, tr, preset, center_y, canvas=(1080, 1920), settings=None):
    seg = _base_title(text, tr, preset, center_y, canvas,settings or {})
    b = PRESETS[preset].get("bubble")
    if b:
        seg.add_bubble(BUBBLES[b], BUBBLES[b])
    return seg
# 常用标题样式（按使用频率排序）：撞色描边（第四段，口碑最好）+ 两款常用字体组合
FAVORITE_TITLES = ["撞色描边", "常用·新青年体+云朵", "常用·抖音美好体+爱心"]

# ===== 12-04 晚：给新包装套装配的标题样式 =====
PRESETS.update({
  "瑞士红条": dict(font="字语叙黑体_粗体", color="#FFFFFF", size=15, border=None, shadow=None,
                bg=dict(color="#E63A2E", style=1, alpha=1.0, round_radius=0.05, height=0.20, width=0.16), intro="向右擦除"),
  "暖纸宋体": dict(font="思源粗宋", color="#3A2E25", size=16, border=("#FFF8EC", 70), shadow=("#B5552B", 0.35, 2, 5), bg=None, intro="逐字显影"),
  "玻璃白卡": dict(font="字语叙黑体_粗体", color="#1E2240", size=15, border=None, shadow=None,
                bg=dict(color="#FFFFFF", style=1, alpha=0.78, round_radius=0.5, height=0.22, width=0.18), intro="模糊发光"),
  "杏桃圆体": dict(font="仓耳舒圆体W02", color="#FFFFFF", size=16, border=("#C8643C", 75), shadow=("#8A3E1E", 0.35, 2, 5), bg=None, intro="弹入"),
  "水彩文楷": dict(font="LXGWWenKai_Bold", color="#2B2622", size=16, border=("#FFFFFF", 70), shadow=("#7FB3D5", 0.5, 2, 6), bg=None, intro="晕开"),
  "黄底黑字": dict(font="得意黑", color="#111111", size=16, border=None, shadow=None,
                bg=dict(color="#FFD60A", style=1, alpha=1.0, round_radius=0.15, height=0.22, width=0.18), intro="放大震动"),
})
PRESETS.update({
  "黄色手写大字": dict(font="庞门正道粗书体", color="#F5C542", size=18, border=("#161616", 45), shadow=("#000000", 0.5, 3, 6), bg=None, intro="弹入"),
})

# ===== 12-07：对标拆解 dbs13（极短速记·顶部常驻标题条）=====
PRESETS.update({
  "黄字粗衬线": dict(font="思源粗宋", color="#F7D046", size=14, border=("#2A1E12", 60), shadow=("#000000", 0.55, 3, 5), bg=None, intro="弹入"),
})


# 12-11 导演稿「重点词」弹字：白字黑描边打底，外观交给拖进来的花字，入场 / 循环动画交给拖进来的文字动画
PRESETS["重点词"] = dict(font="抖音美好体", color="#FFFFFF", size=20, border=("#111111", 70), shadow=("#000000", 0.45, 3, 6), bg=None, intro="弹入")
PRESETS["重点词·无动画"] = dict(PRESETS["重点词"], intro=None)

PRESETS = {
  "砖红批注": dict(font="字语叙黑体_粗体",color="#FFFFFF",size=14,border=None,shadow=None,
             bg=dict(color="#AC3D24",style=1,alpha=1.0,round_radius=.18,height=.18,width=.2),intro=None),
  "青玉结论": dict(font="字语叙黑体_粗体",color="#FFFFFF",size=14,border=None,shadow=None,
             bg=dict(color="#007960",style=1,alpha=1.0,round_radius=.18,height=.18,width=.2),intro=None),
  "青柠进度": dict(font="字语叙黑体_粗体",color="#132017",size=14,border=None,shadow=None,
             bg=dict(color="#C2F75A",style=1,alpha=1.0,round_radius=.18,height=.18,width=.2),intro=None),
  "蓝墨分区": dict(font="字语叙黑体_粗体",color="#FFFFFF",size=14,border=None,shadow=None,
             bg=dict(color="#235FB4",style=1,alpha=1.0,round_radius=.18,height=.18,width=.2),intro=None),
    **PRESETS,
    "夜幕白宋": dict(font="思源粗宋", color="#FAFAF7", size=15, border=("#131316", 24),
                  shadow=("#000000", 0.5, 5, 5), bg=None, intro="渐显"),
    "蓝光选区": dict(font="字语叙黑体_粗体", color="#FFFFFF", size=14, border=None, shadow=None,
                  bg=dict(color="#195FD1", style=1, alpha=1.0, round_radius=0.16, height=0.18, width=0.18),
                  intro="向右擦除"),
    "墨绿金签": dict(font="思源粗宋", color="#F4C45A", size=15, border=None, shadow=None,
                  bg=dict(color="#13261E", style=1, alpha=0.96, round_radius=0.04, height=0.2, width=0.18),
                  intro="逐字显影"),
    "剪贴黄签": dict(font="得意黑", color="#161616", size=16, border=None, shadow=None,
                  bg=dict(color="#FFDE58", style=1, alpha=1.0, round_radius=0.03, height=0.2, width=0.2),
                  intro="弹入"),
    "薄荷题签": dict(font="仓耳舒圆体W02", color="#F6FFF9", size=14, border=None, shadow=None,
                  bg=dict(color="#116653", style=1, alpha=1.0, round_radius=0.32, height=0.2, width=0.18),
                  intro="向上滑动"),
    "黑金字幕": dict(font="字语叙黑体_粗体", color="#E9D7A5", size=15, border=None, shadow=None,
                 bg=dict(color="#0D0D0C", style=1, alpha=0.94, round_radius=0.04, height=0.18, width=0.18),
                 intro="居中打字"),
    "几何蓝标": dict(font="优设标题黑", color="#FFFFFF", size=15, border=None, shadow=None,
                  bg=dict(color="#1E4FA3", style=1, alpha=1.0, round_radius=0, height=0.2, width=0.2),
                  intro="向上擦除"),
}
