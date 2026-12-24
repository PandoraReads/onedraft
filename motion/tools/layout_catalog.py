#!/usr/bin/env python3
"""生成版式 / 风格包 / 音效 / 标题样式目录，给写文案的 Skill 查：motion/catalog/layouts.md + layouts.json。
每个版式列出中文名、变量（id、说明、默认值）和示例数据文件。工作台启动时自动刷新；手改会被覆盖。
运行：python3 motion/tools/layout_catalog.py
"""
import json, re, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
T = ROOT / "motion/templates"
sys.path.insert(0, str(ROOT / "workbench"))


def labels():
    try:
        src = (ROOT / "workbench/server.py").read_text(encoding="utf-8")
        m = re.search(r"SEMANTIC = (\{.*?\})\n", src, re.S)
        d = eval(m.group(1)) if m else {}
        for m2 in re.finditer(r"SEMANTIC\.update\((\{.*?\})\)", src, re.S):
            try: d.update(eval(m2.group(1)))
            except Exception: pass
        return d
    except Exception:
        return {}


def vars_of(d):
    """某个版式目录声明的变量（template.html 里 #root 的 data-composition-variables）。"""
    html = (d / "template.html").read_text(encoding="utf-8")
    m = re.search(r"data-composition-variables='(.*?)'>", html, re.S)
    try:
        return json.loads(m.group(1).replace("&#39;", "'")) if m else []
    except Exception:
        return []


def styles():
    out = []
    for f in sorted((ROOT / "motion/styles").glob("*.css")):
        m = re.search(r"风格包：(.+?)\s*\(([\w-]+)\)。?(.*?)(?:参考|\*/|\n)", f.read_text(encoding="utf-8"))
        c = re.search(r"分类：\s*(\S+?)\s*\*/", f.read_text(encoding="utf-8"))
        out.append({"name": f.stem, "label": m.group(1).strip() if m else f.stem, "desc": (m.group(3).strip() if m else ""), "cat": c.group(1) if c else "其他"})
    return out


USAGE, INAME, INTENTS = {}, {}, []
TONE = {"纸感": "纸感", "科技": "科技", "复古": "复古", "趣味": "趣味", "高级": "高级", "新闻": "新闻", "数据": "数据"}
SLOT = {"open": "开场", "body": "正文", "turn": "转场", "end": "结尾", "over": "叠加"}


def load_usage():
    global USAGE, INAME, INTENTS
    f = ROOT / "motion/catalog/layout_usage.json"
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        USAGE, INTENTS = d.get("layouts", {}), d.get("intents", [])
        INAME = {i["id"]: i["name"] for i in INTENTS}


def write_guide(lays):
    lab = {l["name"]: l["label"] for l in lays}
    G = ["# 版式选用指南（自动生成，勿手改；数据在 `motion/catalog/layout_usage.json`）", "",
         "写导演稿配画面时用：**先判断这句话在干什么（意图），再从该意图的候选里挑**。版式变量看 `layouts.md`。", "",
         "## 配画面的规矩", "",
         "1. 每句先定意图（下表左列），再挑版式；同一意图在片中第二次出现时，换一个候选，别重复上一次的。",
         "2. 同一个版式全片最多用 2 次（`chapter-bar`、`brand-outro`、叠加类除外）。",
         "3. 60–90 秒的片子至少用 6 种不同版式；3 分钟以上至少 10 种。",
         "4. 没有录屏的句子，纯口播（aroll 无版式）最多连续 2 句；全片纯口播句不超过 35%。",
         "5. 一句里有**数字、对比、步骤、清单、原因**的，优先给版式，不要只上字幕。",
         "6. 调性搭配：同一片以 1–2 种调性为主（比如纸感 + 数据），趣味 / 复古类当点缀，每片 1–3 次，放在情绪起伏处。",
         "7. 候选按推荐顺序排，前几个最稳；后面的更有记忆点，适合想让画面更丰富时用。",
         "8. 图标 / 玻璃块 / 站点这类小格子里的字要短（2–6 字），解释放到口播里，别塞进格子。",
         "9. 有真实画面（录屏、出镜）的句子优先保留真实画面；钩子第一句、引导关注最好是出镜。", "",
         "## 意图 → 候选版式", "", "| 意图 | 怎么认出这句话 | 候选版式（推荐顺序） |", "|---|---|---|"]
    for it in INTENTS:
        G.append(f"| {it['name']} | {it['signal']} | {'、'.join(f'`{n}` {lab.get(n, n)}' for n in it['picks'])} |")
    SC = json.loads((ROOT / "motion/catalog/layout_usage.json").read_text(encoding="utf-8")).get("scenarios", [])
    if SC:
        G += ["", f"## 按题材找：{len(SC)} 个常见场景 → 版式", "", "先找题材，再找最像的场景；候选按推荐顺序，同一片里尽量别重复用。", ""]
        for tp in dict.fromkeys(x["topic"] for x in SC):
            G += [f"### {tp}", "", "| 场景 | 口播样例 | 候选版式 |", "|---|---|---|"]
            for x in SC:
                if x["topic"] == tp:
                    G.append(f"| {x['scene']} | {x['eg']} | {'、'.join(f'`{n}` {lab.get(n, n)}' for n in x['picks'])} |")
            G.append("")
    PKD = ROOT / "engine/presets/packaging"
    pk = []
    for f in sorted(PKD.glob("*.json")):
        try: pk.append(json.loads(f.read_text(encoding="utf-8")))
        except Exception: pass
    pk.sort(key=lambda x: x.get("order", 99))
    if pk:
        G += ["## 包装套装 → 版式调性", "", "导演稿写了 `packaging_preset` 时，版式优先挑该套装偏好的调性（下表），其他调性当点缀。", "",
              "| 包装（id） | 风格 | 偏好调性 | 贴纸 | 适合 |", "|---|---|---|---|---|"]
        for x in pk:
            st = x.get("stickers") or {}
            G.append(f"| {x.get('name')}（`{x.get('id')}`） | `{x.get('style_pack', '')}` | {'、'.join(x.get('layout_tones') or []) or '不限'} | "
                     f"{(st.get('flavor', '') + ' · ' + st.get('density', 'off')) if st else '不贴'} | {x.get('desc', '')} |")
        G.append("")
    try:
        SR = json.loads((ROOT / "engine/presets/sticker_rules.json").read_text(encoding="utf-8"))
        G += ["## 剪映贴纸（加趣味）", "",
              "工作台会按包装的贴纸密度，在口播说到下面这些词时自动贴一张（版式全屏时不贴）；引导关注句、第一句避坑句也会自动贴。",
              "想在某句**指定**贴纸，在这句写 `\"sticker\": \"贴纸名\"`，或 `{\"name\": \"贴纸名\", \"pos\": \"tr|tl|mr|ml|br|bl|c\", \"dur\": 1.6, \"at\": 0.3}`（at = 这句开始后几秒）。",
              "原则：一句最多一张；贴纸放在情绪点 / 提醒点 / 操作点，不要每句都贴；严肃的结论句、金句不贴。", "",
              "| 时机 | 口播关键词 | 手绘 | 综艺 | 简洁 | 可爱 | 温柔 |", "|---|---|---|---|---|---|---|"]
        for c in SR["categories"]:
            pc = c["pick"]; f = lambda k: pc.get(k) or pc["手绘"]
            G.append(f"| {c['id']} | {'、'.join(c['kw'])} | {f('手绘')} | {f('综艺')} | {f('简洁')} | {f('可爱')} | {f('温柔')} |")
        for k, r in SR["roles"].items():
            pc = r["pick"]; f = lambda k: pc.get(k) or pc["手绘"]
            G.append(f"| 角色 {k} | （按句子角色） | {f('手绘')} | {f('综艺')} | {f('简洁')} | {f('可爱')} | {f('温柔')} |")
        G.append("")
    except Exception:
        pass
    AF = json.loads((ROOT / "motion/catalog/layout_usage.json").read_text(encoding="utf-8")).get("aroll_fx", [])
    if AF:
        G += ["## 人物特效（出镜句加剪映人物特效）", "",
              "出镜（aroll）的句子可以写 `\"aroll_fx\": \"特效名\"`（或 `{\"name\": \"…\", \"dur\": 秒}`），工作台在这句的时间段加剪映人物特效。一条片子 2–4 次就够，别每句都加。", "",
              "| 特效 | 什么时候用 | 备注 |", "|---|---|---|"] + [f"| {x['name']} | {x['when']} | {x.get('note', '')} |" for x in AF] + [""]
    G += ["", "## 每个版式什么时候用", "", "格式：`英文名` 中文名 · 调性 · 位置 — 什么时候用。例句。", ""]
    for l in lays:
        u = USAGE.get(l["name"])
        if not u:
            continue
        G.append(f"- `{l['name']}` {l['label']} · {u.get('t', '')} · {SLOT.get(u.get('s', 'body'), '')} — {u['w']}。例：「{u['x']}」")
    (ROOT / "motion/catalog/layout_guide.md").write_text("\n".join(G) + "\n", encoding="utf-8")
    miss = [l["name"] for l in lays if l["name"] not in USAGE]
    if miss:
        print("△ 这些版式还没写用途（layout_usage.json）：", "、".join(miss))


def entry(d, lab=None, u=None):
    """一个版式目录在 layouts.json 里的条目。lab：内置版式的中文名表（先它，其次 meta.json 的 label；用户上传的版式不传）。
    u：layout_usage.json 里这个版式的用途；没传就读目录里 meta.json 的（用户上传的版式把用途写在 meta.json 里）。"""
    ex = sorted(str(p.relative_to(ROOT)) if ROOT in p.parents else str(p) for p in (d / "examples").glob("*.json")) if (d / "examples").exists() else []
    vs = vars_of(d); declared = {v["id"] for v in vs}
    html = (d / "template.html").read_text(encoding="utf-8")
    hidden = sorted({m for m in re.findall(r"\bV\.(\w+)", html) if m not in declared and m not in ("lines",)} - {"bg"})
    meta = {}
    if (d / "meta.json").exists():
        try:
            meta = json.loads((d / "meta.json").read_text(encoding="utf-8")) or {}
        except Exception:
            meta = {}
    if u is None:
        u = {"i": meta.get("intents") or [], "t": meta.get("tone", ""), "s": meta.get("slot", ""), "w": meta.get("when", ""), "x": meta.get("example", "")}
    its = list(u.get("i") or meta.get("intents") or [])
    return {"name": d.name, "label": (lab.get(d.name) if lab else None) or meta.get("label") or d.name,
            "vars": [{"id": v["id"], "label": v.get("label", ""), "default": v.get("default")} for v in vs],
            "hidden_vars": hidden, "examples": ex,
            "intents": its, "intent_names": [INAME.get(i, i) for i in its],
            "tone": u.get("t", ""), "slot": u.get("s", ""), "when": u.get("w", ""), "example": u.get("x", "")}


def custom_entries():
    """用户上传的自定义版式（配置目录里，见 workbench/od_paths.py 的 template_dirs）在版式目录里的条目：用途读各自的 meta.json。
    工作台读版式目录时把这里的条目接在程序里的 layouts.json 后面（od_paths.layout_catalog），那份文件本身不改写。"""
    import od_paths as OP
    if not INAME: load_usage()
    return [dict(entry(d), custom=True) for d, cus in OP.template_dirs() if cus]


def main():
    load_usage()
    lab = labels()
    lays = []
    for d in sorted(T.iterdir()):
        if d.name.startswith("_") or not (d / "template.html").exists():
            continue
        lays.append(entry(d, lab, USAGE.get(d.name) or {}))
    sts = sorted(styles(), key=lambda s: s["name"])
    sfx = [a["name"] for a in json.load(open(ROOT / "motion/catalog/jianying_audio_used.json", encoding="utf-8")) if a.get("sub") == "sound_effect"]
    try:
        sys.path.insert(0, str(ROOT / "engine")); import titles
        tps = list(titles.PRESETS.keys()); fav = list(getattr(titles, "FAVORITE_TITLES", []))
    except Exception:
        tps, fav = ["撞色描边"], ["撞色描边"]
    cat = {"layouts": lays, "intents": INTENTS, "styles": sts, "sfx": sfx, "title_presets": tps, "title_favorites": fav,
           "annotate_presets": ["redpen", "marker", "sticky", "tape", "badge", "scribble", "bracket", "spotlight"]}
    (ROOT / "motion/catalog").mkdir(parents=True, exist_ok=True)
    (ROOT / "motion/catalog/layouts.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")

    L = ["# 版式目录（自动生成，勿手改）", "",
         "**配画面先看 `layout_guide.md`（按句子意图挑版式）**，这里查变量。写导演稿时 `visual.layout` 只能填下面的英文名；`visual.data` 的键只能用该版式列出的变量 id。",
         "值是数组 / 对象的变量，直接写 JSON（不要写成字符串）。`bg` 一般不填（工作台自己定）。", ""]
    L += [f"共 {len(lays)} 个版式、{len(sts)} 个风格包。", "", "## 版式", ""]
    for l in lays:
        L.append(f"### {l['name']}（{l['label']}）")
        for v in l["vars"]:
            if v["id"] == "bg":
                continue
            dv = v["default"] if isinstance(v["default"], str) else json.dumps(v["default"], ensure_ascii=False)
            dv = dv if len(dv) <= 160 else dv[:157] + "…"
            L.append(f"- `{v['id']}`：{v['label']}　默认：`{dv}`")
        if l["hidden_vars"]:
            L.append(f"- 隐藏开关：{', '.join('`' + h + '`' for h in l['hidden_vars'])}（模板里支持但没列说明，比如 `reveal: \"skeleton\"` = 先占位再填）")
        u = USAGE.get(l["name"])
        if u:
            L.append(f"- 用途：{u['w']}　例句：「{u['x']}」（意图：{'、'.join(INAME.get(i, i) for i in u['i'])}）")
        if l["examples"]:
            L.append(f"- 示例：{', '.join('`' + e + '`' for e in l['examples'])}")
        L.append("")
    fav = (json.loads((ROOT / "motion/styles/favorites.json").read_text(encoding="utf-8")) if (ROOT / "motion/styles/favorites.json").exists() else {}).get("常用", [])
    L += ["## 标题入场动效（任意版式的 `data.title_fx`，可空）", "",
          "- 空：上浮淡入（默认）", "- `mask` 遮罩显现：从下往上揭开", "- `scramble` 乱码解码：先乱码再逐字变成正字，适合科技 / 揭秘",
          "- `shine` 扫光：出现后一道亮光扫过字面", "- `glitch` 故障抖动：红蓝错位抖几下，适合暗色科技风",
          "- 包装预设可以统一指定（`layouts.title_fx`），版式自己写了就以版式为准。动效叫法对照见 `motion/catalog/motion_vocab.md`。", ""]
    L += ["## 风格包（`style_pack` / `visual.style`）", "", f"**常用（优先选，第一个是默认）**：{'、'.join('`' + n + '`' for n in fav)}", ""] + [f"- `{s['name']}` {s['label']}{'（常用）' if s['name'] in fav else ''}：{s['desc']}" for s in sts] + [""]
    L += ["## 音效（`sfx` 只能填这些名字）", "", "、".join(sfx), ""]
    L += ["## 标题样式（`visual.title.preset`）", "", f"常用：{'、'.join(fav)}", "", f"全部：{'、'.join(tps)}", ""]
    L += ["## 录屏圈注（`visual.annotate`）", "", "redpen 红笔、marker 荧光笔、sticky 便利贴、tape 和纸胶带、badge 序号徽章、scribble 涂鸦、bracket 括号、spotlight 聚光灯", ""]
    (ROOT / "motion/catalog/layouts.md").write_text("\n".join(L), encoding="utf-8")
    write_guide(lays)
    print(f"目录已生成：{len(lays)} 个版式、{len(sts)} 个风格包、{len(sfx)} 个音效")


if __name__ == "__main__":
    main()
