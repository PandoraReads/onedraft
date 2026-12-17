#!/usr/bin/env python3
"""生成示例项目的素材：示例导演稿 + 合成的示例口播（macOS 系统语音，不含真人声音）+ 口播占位画面。

用法（macOS，需要 ffmpeg 和 Pillow）：
    python3 tools/make_demo_assets.py <目标项目目录>     # 例如 /tmp/demo/projects/demo-first-video

会在目标目录写好 script.json、project.json、raw/口播.mp4。之后用工作台跑一遍流水线，就成了首次启动载入的示例项目：
    ONEDRAFT_DATA_DIR=<数据目录> python3 onedraft.py run demo-first-video transcribe roughcut captions align layouts broll timeline preview
"""
import json, pathlib, subprocess, sys

import os
PID = "demo-first-video"
VOICE = os.environ.get("DEMO_VOICE", "Tingting")   # macOS 自带的中文语音（say -v '?' 可列出）；没有就换成别的 zh_CN 语音。环境变量 DEMO_VOICE / DEMO_RATE 可以临时换语音、语速
GAP = 0.5                   # 句子之间的停顿（秒）
RATE = os.environ.get("DEMO_RATE", "")   # 语速（字 / 分钟），留空用这个语音的默认值
TAIL = 4.0                 # 最后一句说完以后留多久（秒）：给片尾卡用

TOPIC = "口播视频怎么从稿子走到成片：导演稿是什么"
CHAPTERS = ["为什么卡住", "导演稿是什么", "怎么写", "照着剪"]
LINES = [  # (role, 口播原句, 画面, 情绪)
    ("hook", "想做口播视频，最难的不是剪，是不知道每一句话该配什么画面。",
     {"type": "aroll", "title": {"text": "剪辑卡在哪？", "preset": "撞色描边"}}, "直击痛点"),
    ("pain", "很多人卡在这一步：稿子写完了，对着时间线发呆，素材堆了一堆，不知道从哪下手。",
     {"type": "layout", "layout": "pain-solution", "data": {
         "title": "稿子写完了，然后呢？",
         "pains": [{"text": "对着时间线发呆"}, {"text": "素材堆了一堆，不知道用哪个", "level": "warn"}, {"text": "改一句话，重剪一遍"}],
         "solution": {"name": "导演稿", "desc": "先写清楚每一句配什么画面", "points": ["一句口播，一个画面决定", "剪辑照着执行，不靠临场感觉"]}}}, "共鸣"),
    ("concept", "我的办法是，先把稿子变成一份导演稿。",
     {"type": "layout", "layout": "chapter-bar", "data": {"chapters": CHAPTERS, "current": 2, "bg": "green"}}, "转折"),   # 叠在口播上的章节条
    ("concept", "导演稿就是一张契约，每一句口播配什么画面、什么版式，全写得清清楚楚。",
     {"type": "layout", "layout": "definition-card", "data": {
         "term": "导演稿", "alias": "script.json", "definition": "给每一句口播写清楚画面的契约，剪辑照着执行",
         "marks": ["每一句口播", "契约"], "example": "讲三个步骤的那句 → 配一张编号清单", "label": "概念"}}, "讲清楚"),
    ("point", "写它只要三步：先断句，再标出每句的重点词，最后按内容选版式。",
     {"type": "layout", "layout": "numbered-list", "data": {
         "title": "写导演稿只要三步",
         "items": [{"text": "断句", "sub": "一句一个画面决定"}, {"text": "标重点词", "sub": "字幕高亮、上大字"}, {"text": "选版式", "sub": "数字、对比、步骤各有归处"}], "highlight": 2}}, "干脆"),
    ("point", "有数字的用数据卡，有对比的用左右分屏，讲步骤的用清单，讲情绪的就出镜。",
     {"type": "layout", "layout": "framework", "data": {
         "title": "一句话是什么性格，就配什么版式", "mode": "quadrant", "axes": {"x": ["讲内容", "讲情绪"], "y": ["静态", "动态"]},
         "items": [{"text": "情绪", "sub": "出镜"}, {"text": "步骤", "sub": "编号清单"}, {"text": "数字", "sub": "数据卡"}, {"text": "对比", "sub": "左右分屏"}], "highlight": 0}}, "如数家珍"),
    ("proof", "一条六十秒的口播也就十来句话，每一句做一个画面决定，工作量其实很有限。",
     {"type": "layout", "layout": "data-bar", "data": {"title": "一条 60 秒的口播大约有", "mode": "big", "big": "10 句", "caption": "一句一个画面决定"}}, "算给他看"),
    ("proof", "比如同一句口播：以前要翻一下午素材，现在看一眼导演稿，就知道该去哪儿找。",
     {"type": "layout", "layout": "compare-card", "data": {
         "title": "同一个下午，两种剪法", "mode": "wrong_right",
         "left": {"name": "以前", "points": ["翻一下午素材", "凭感觉挑画面", "改一句重剪一遍"]},
         "right": {"name": "现在", "points": ["看一眼导演稿", "每句画面已定", "重跑一次流水线"]}, "winner": "right", "verdict": "先写清楚，再动手"}}, "释然"),
    ("summary", "说到底，工具不替你做判断，它只是让你把判断一次写清楚。", {"type": "aroll"}, "收住"),
    ("summary", "剪辑不再靠感觉，而是照着契约执行。",
     {"type": "aroll", "title": {"text": "照契约执行", "preset": "撞色描边"}}, "笃定"),
    ("summary", "下次打开剪辑软件之前，先把导演稿写好。", {"type": "aroll"}, "叮嘱"),
    ("outro", "—",
     {"type": "layout", "layout": "brand-outro", "data": {"brand": "你的账号名", "tag": "一条视频的诞生", "slogan": "先把每句话的画面写清楚", "bg": "dark"}}, "收尾"),
]
CHAPTER_OF = [1, 1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 4, 4]
KEYWORDS = [["最难", "每一句话", "画面"], ["稿子写完了", "时间线", "素材"], ["导演稿"], ["契约", "每一句口播", "版式"], ["断句", "重点词", "选版式"],
            ["数据卡", "分屏", "清单", "出镜"], ["十来句话", "画面决定"], ["翻一下午素材", "导演稿"], ["一次写清楚"], ["照着契约执行"], ["导演稿"], []]   # 字幕高亮词，都出自原句


def script():
    lines = [{"id": f"L{i + 1}", "role": role, "text": text, "chapter": CHAPTER_OF[i], "keywords": KEYWORDS[i], "emotion": emo, "visual": visual}
             for i, (role, text, visual, emo) in enumerate(LINES)]
    return {
        "id": "demo-first-video", "mode": "own", "topic": TOPIC, "topic_type": "经验分享", "aspect": "9x16", "platform": ["小红书", "抖音", "B站"],
        "target_duration": 75, "record_mode": "talking", "structure": "痛点 → 方法 → 步骤 → 结论", "opening_pattern": "反常识断言", "packaging_preset": "",
        "style_pack": "handdrawn-notes", "library_used": [],
        "edit_design": {"key_line": "L10", "why": "全片的结论：剪辑从凭感觉变成照契约执行", "arc": "共鸣 → 恍然 → 释然", "plain_lines": ["L9", "L11"]},
        "voice": "default", "facts_checked": "示例稿，没有需要核对的外部事实",
        "title_options": [
            {"text": "剪辑卡住的人，多半是少了这一步", "formula": "指出缺口"},
            {"text": "口播视频怎么从稿子走到成片", "formula": "直说流程"},
            {"text": "先写导演稿，再打开剪辑软件", "formula": "反常识建议"}],
        "cover": {"text": "剪辑卡在哪？", "layout": "大字居中，副标题「先写导演稿，再动手剪」", "image_need": "不需要图片，纯文字封面"},
        "opening": {"text": LINES[0][1], "technique": "第一句直接说出观众最熟的卡点", "visual": "出镜 + 大字「剪辑卡在哪？」"},
        "chapters": CHAPTERS, "lines": lines, "materials_needed": [],
    }


def say_duration(aiff):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(aiff)], capture_output=True, text=True).stdout.strip()
    return float(out)


def make_aroll(dst, lines):
    """逐句合成 → 中间留停顿 → 拼成一条音轨；画面是一张「口播占位」图。"""
    from PIL import Image, ImageDraw, ImageFont
    tmp = dst / "_tts"; tmp.mkdir(exist_ok=True)
    parts, at, spans = [], 0.0, []
    for i, l in enumerate(lines):
        if l["text"] in ("—", "-"): spans.append(None); continue
        aiff, wav = tmp / f"l{i + 1}.aiff", tmp / f"l{i + 1}.wav"
        subprocess.run(["say", "-v", VOICE, *(["-r", RATE] if RATE else []), "-o", str(aiff), l["text"]], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(aiff), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(wav)], check=True)
        d = say_duration(wav); spans.append((round(at, 2), round(at + d, 2))); at += d + GAP; parts.append(wav)
    # concat 列表最后垫一段静音：concat 分离器只认「后面还有一条」的 duration，最后一句后面不垫东西的话，
    # 要么整句再放一遍（以前就是这么写的，示例口播最后一句会重复），要么时长不对；这段静音同时是片尾卡的时间
    sil = tmp / "silence.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{TAIL + 0.6:.2f}", "-c:a", "pcm_s16le", str(sil)], check=True)
    (tmp / "list.txt").write_text("".join(f"file '{p.name}'\nduration {say_duration(p)}\n" for p in parts) + f"file '{sil.name}'\n", encoding="utf-8")
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), "#8FAEC4"); dr = ImageDraw.Draw(im)
    cjk = next(p for p in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc",
                           "/System/Library/Fonts/Supplemental/Arial Unicode.ttf") if pathlib.Path(p).exists())   # 各版本 macOS 自带的中文字体位置不一样
    font = lambda s: ImageFont.truetype(cjk, s)
    for txt, y, s, col in (("示例口播", 170, 84, "#FFFFFF"), ("这里换成你自己录的出镜画面", 290, 40, "#F3F6F8")):
        w = dr.textlength(txt, font=font(s)); dr.text(((W - w) / 2, y), txt, font=font(s), fill=col)
    dr.rounded_rectangle((W / 2 - 190, 520, W / 2 + 190, 1090), 24, fill="#F6DCC6")          # 人形：头
    dr.rounded_rectangle((W / 2 - 380, 1130, W / 2 + 380, 1700), 24, fill="#34495E")          # 人形：肩
    dr.rounded_rectangle((W / 2 - 300, 1760, W / 2 + 300, 1860), 50, fill="#FFFFFF")
    t = "声音是系统语音合成的示例"; w = dr.textlength(t, font=font(38)); dr.text(((W - w) / 2, 1787), t, font=font(38), fill="#34495E")
    png = tmp / "frame.png"; im.save(png)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", str(png), "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                    str(dst / "口播.mp4")], check=True)
    for f in tmp.iterdir(): f.unlink()
    tmp.rmdir()
    return spans


def main():
    dst = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else f"/tmp/demo/projects/{PID}")
    sc = script()
    (dst / "raw").mkdir(parents=True, exist_ok=True); (dst / "work").mkdir(exist_ok=True)
    spans = make_aroll(dst / "raw", sc["lines"])
    (dst / "script.json").write_text(json.dumps(sc, ensure_ascii=False, indent=1), encoding="utf-8")
    (dst / "project.json").write_text(json.dumps({
        "id": PID, "title": "示例 · 口播视频怎么从稿子走到成片", "aspect": "9x16", "style": "handdrawn-notes", "style_custom": False, "mode": "talking",
        "aroll": "口播.mp4", "camera": "", "camera_offset": 0, "screens": {}, "script": "script.json", "script_src": "", "gap_keep": 1.5,
        "bgm": "", "bgm_volume": 0.22, "look": "", "pip_on_broll": True, "created": "2026-12-17 12:00", "demo": True,
        "note": "示例项目：口播是系统语音合成的，画面是占位图。换成你自己的素材就能直接用。"}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("已生成：", dst)
    for l, s in zip(sc["lines"], spans): print(f"  {l['id']} {s}")


if __name__ == "__main__":
    main()
