#!/usr/bin/env python3
"""给每个对标拆解档案生成 README.md，再生成总目录 breakdown/README.md。

用法：python3 motion/tools/breakdown_readme.py        （全部重新生成）
      python3 motion/tools/breakdown_readme.py dbs1   （只生成一条 + 总目录）

数据来源：breakdown/<编号>/breakdown.json、meta.json、opening.json，以及 breakdown/library/*.json 里 from=<编号> 的条目。
README 是自动生成的，手改会被覆盖；要改内容请改 breakdown.json。
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "workbench"))   # 目录解析都在 workbench/od_paths.py
import od_paths as OP
ROOT = OP.DATA_ROOT
BD = OP.BREAKDOWN
LIB_NAMES = {  # 文件名 → (中文名, 每条的显示字段)
    "title_formulas": ("标题公式", "pattern"),
    "cover_templates": ("封面模板", "name"),
    "opening_patterns": ("开头模式", "pattern"),
    "structures": ("结构模板", "name"),
    "packaging_presets": ("包装预设", "name"),
    "motion_effects": ("动效", "name"),
}
ROLE = {"series_open": "系列开场", "recap": "回顾", "hook": "钩子", "pain": "痛点", "point": "要点", "bonus": "加餐",
        "summary": "总结", "cta": "引导", "outro": "片尾", "intro": "开场", "case": "案例", "proof": "证据"}


def load(p, default=None):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return default


def mmss(s):
    s = float(s or 0); return f"{int(s // 60)}:{int(s % 60):02d}"


def lines(x):
    if not x: return ""
    if isinstance(x, list): return "\n".join(f"- {i}" for i in x)
    return str(x)


def library_entries(bid):
    out = {}
    for f, (cn, key) in LIB_NAMES.items():
        items = [e for e in (load(OP.library_path(f), []) or []) if bid in (e.get("from") if isinstance(e.get("from"), list) else [e.get("from")])]
        if items: out[cn] = [(e.get("id", ""), e.get(key) or e.get("name") or e.get("pattern") or "") for e in items]
    return out


def one(bid):
    d = BD / bid
    b = load(d / "breakdown.json")
    if not b: return None
    m = load(d / "meta.json", {}) or {}
    op_raw = load(d / "opening.json", {}) or {}
    src = b.get("source", {})
    t, c, o = b.get("title", {}), b.get("cover", {}), b.get("opening", {})
    title = t.get("text") or src.get("title") or m.get("title", "")
    creator = src.get("creator") or m.get("creator", "")
    platform = src.get("platform") or m.get("platform", "")
    dur = src.get("duration") or m.get("duration")
    md = [f"# {bid} · {creator} ·《{title}》", "",
          "> 自动生成，请勿手改（改 `breakdown.json` 后重新生成）。", "",
          "| 项目 | 内容 |", "|---|---|",
          f"| 博主 | {creator} |", f"| 平台 | {platform} |",
          f"| 数据 | {src.get('likes') or m.get('likes', '')} |",
          f"| 时长 | {mmss(dur)} |", f"| 画幅 | {src.get('aspect') or m.get('aspect', '')} |",
          f"| 题材 | {b.get('topic_type', '')} |"]
    if src.get("url") or m.get("url"): md.append(f"| 链接 | {src.get('url') or m.get('url')} |")
    st = b.get("stats", {})
    if st: md.append(f"| 节奏 | 语速 {st.get('chars_per_sec', '')} 字/秒 · 说话占比 {st.get('speech_ratio', '')} · 检测到 {st.get('shots_detected', st.get('shots', ''))} 个镜头 |")

    md += ["", "## 爆款三要素", "", "### 封面"]
    cf = m.get("cover") if m.get("cover_original") else (c.get("file") or m.get("cover"))   # 工作台里换过封面就用新的
    if cf and (d / cf).exists(): md += ["", f"![封面]({cf})"]
    if c.get("text"): md += ["", "**封面文字**", "", lines(c["text"])]
    if c.get("layout"): md += ["", f"**排版**：{c['layout']}"]
    if c.get("font_style"): md += ["", f"**字体**：{c['font_style']}"]
    if c.get("colors"): md += ["", f"**配色**：{' / '.join(c['colors'])}"]
    if c.get("why"): md += ["", f"**为什么有效**：{c['why']}"]

    md += ["", "### 标题", "", f"**原标题**：{title}"]
    if t.get("formula"): md += ["", f"**公式**：`{t['formula']}`"]
    if t.get("hooks"): md += ["", f"**钩子**：{'、'.join(t['hooks'])}"]
    if t.get("why"): md += ["", f"**为什么有效**：{t['why']}"]

    md += ["", "### 开头"]
    if (d / "opening_sheet.png").exists(): md += ["", "![开头逐帧](opening_sheet.png)"]
    if o.get("first_3s"): md += ["", f"**前 3 秒**：{o['first_3s']}"]
    if o.get("first_8s"): md += ["", f"**前 8 秒**：{o['first_8s']}"]
    if op_raw.get("first_sentence_punct"): md += ["", f"**语音识别原文**（未校对）：{op_raw['first_sentence_punct']}"]
    for k, cn in [("visual", "画面"), ("technique", "手法"), ("retention_device", "留人钩子"), ("why", "为什么有效")]:
        if o.get(k): md += ["", f"**{cn}**：{o[k]}"]
    if o.get("timeline"):
        md += ["", "| 时间 | 内容 |", "|---|---|"] + [f"| {mmss(x['start'])}–{mmss(x['end'])} | {x['what']} |" for x in o["timeline"]]

    if b.get("structure"):
        md += ["", "## 结构", "", "| 时间 | 段落 | 内容 |", "|---|---|---|"]
        for s in b["structure"]:
            r = ROLE.get(s.get("role"), s.get("role", "")) + (f" {s['index']}" if s.get("index") else "")
            md.append(f"| {mmss(s.get('start'))}–{mmss(s.get('end'))} | {r} | {s.get('summary', '')}{('（' + s['technique'] + '）') if s.get('technique') else ''} |")
    if b.get("shot_types"):
        md += ["", "**画面构成**", ""] + [f"- {k}：{v}" for k, v in b["shot_types"].items()]
    sheets = sorted(p.name for p in d.glob("sheet_*.png"))
    if sheets: md += ["", "**全片镜头墙**", ""] + [f"![{s}]({s})" for s in sheets]

    ps = b.get("packaging_style", {})
    if ps:
        cn = {"caption": "字幕", "chapter_bar": "章节条", "pip": "人像小窗", "watermark": "水印", "guide_card": "导流卡",
              "panel_style": "讲解板风格", "bgm_mood": "背景音乐", "sfx_density": "音效", "colors": "配色", "fonts": "字体"}
        md += ["", "## 包装", ""] + [f"- **{cn.get(k, k)}**：{v if not isinstance(v, list) else ' / '.join(v)}" for k, v in ps.items()]

    if b.get("motion"):
        md += ["", "## 动效", "", "| 名称 | 位置 | 怎么动 | 可用于 |", "|---|---|---|---|"]
        md += [f"| {x.get('name', '')} | {x.get('where', '')} | {x.get('how', '')} | {x.get('apply_to', '')} |" for x in b["motion"]]
    mp = sorted(p.name for p in d.glob("motion_*.png"))
    if mp: md += [""] + [f"![{p}]({p})" for p in mp]

    lib = library_entries(bid)
    md += ["", "## 已入库"]
    if lib:
        for cn, items in lib.items():
            md += ["", f"**{cn}**", ""] + [f"- `{i}` {v}" for i, v in items]
    else:
        md += ["", "还没有入库的条目。"]
    if b.get("takeaways"): md += ["", "## 结论", "", lines(b["takeaways"])]
    fit = json.loads((d / "fit.json").read_text(encoding="utf-8")) if (d / "fit.json").exists() else None
    if fit:
        md += ["", "## 对标检测", "", f"**{fit.get('verdict', '')}**" + (f" · 最适合 {fit['best']}" if fit.get("best") else "")]
        au = fit.get("audience") or {}
        md += ["", f"- 想吸引：{au.get('targeted', '—')}", f"- 实际来了：{au.get('actual', '—')}"]
        for p in fit.get("products", []):
            md += [f"- {p.get('product')}：人群 {p.get('people_fit')}/5 · 需求激发 {p.get('need_trigger')}/5 · {p.get('verdict', '')}。{p.get('why', '')}"]
    else:
        md += ["", "## 对标检测", "", "还没做。"]
    md += ["", "## 档案文件", "", "`breakdown.json`（拆解结论）· `meta.json`（来源）· `transcript.json`（全文转写）· "
           "`opening.json`（开头逐字）· `shots.json` / `stats.json`（分镜与节奏）· 图片（封面、开头逐帧、镜头墙、动效截图）", ""]
    (d / "README.md").write_text("\n".join(md), encoding="utf-8")
    n_lib = sum(len(v) for v in lib.values())
    return {"id": bid, "title": title, "creator": creator, "platform": platform, "topic": b.get("topic_type", ""),
            "dur": mmss(dur), "likes": src.get("likes") or m.get("likes", ""), "lib": n_lib,
            "cover": f"{bid}/{cf}" if cf and (d / cf).exists() else ""}


def index(rows):
    md = ["# 对标拆解目录", "", "> 自动生成，请勿手改。点编号打开每条的拆解。", "",
          f"共 {len(rows)} 条。", "",
          "| 编号 | 封面 | 标题 | 博主 | 平台 | 题材 | 时长 | 数据 | 入库条目 |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        cov = f"![封面\\|120]({r['cover']})" if r["cover"] else ""
        md.append(f"| [{r['id']}]({r['id']}/README.md) | {cov} | {r['title']} | {r['creator']} | {r['platform']} | {r['topic']} | {r['dur']} | {r['likes']} | {r['lib']} |")
    md += ["", "## 素材库", "", "从拆解里沉淀下来、写文案时直接套用的模板（`library/`）：", ""]
    for f, (cn, key) in LIB_NAMES.items():
        items = load(OP.library_path(f), []) or []
        md.append(f"- **{cn}**（{len(items)} 条）：" + "；".join(f"`{e.get('id', '')}` {e.get(key) or e.get('name', '')}" for e in items))
    (BD / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def build_all(only=None):
    rows = []
    for d in sorted(p for p in BD.iterdir() if p.is_dir() and (p / "breakdown.json").exists()):
        if only and d.name != only:
            r = one(d.name)  # 目录需要全部条目的信息；单条模式也重跑（很快）
        else:
            r = one(d.name)
        if r: rows.append(r)
    index(rows)
    try:   # 12-09：顺带生成每条的完整拆解报告 report.html
        import breakdown_report; breakdown_report.build_all(only)
    except Exception as e:
        print('报告生成失败：', e)
    return rows


if __name__ == "__main__":
    rows = build_all(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"已生成 {len(rows)} 份拆解 README + breakdown/README.md")
