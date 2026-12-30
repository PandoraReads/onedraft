"""Deterministic catalog search for names, scene descriptions and capabilities."""

import re
import unicodedata

MAX_QUERY = 160
CAPABILITIES = frozenset({"reveal", "resume", "overlay", "inset", "hold", "focus", "hide", "recall"})
# These phrases describe a template's actual composition. A match can still require trying the scene.
SCENES = (
    ("双语词组", ("双语", "中英", "中文释义", "遮住中文", "隐藏翻译", "词组对照"), ("phrase-gloss",)),
    ("原句拆块", ("长句", "意群", "原句逐段", "逐段读", "断句"), ("sentence-segments", "phrase-gloss")),
    ("词根词缀", ("词根", "词缀", "拼成生词"), ("word-assembly",)),
    ("引用与出处", ("引文", "出处", "摘录原文", "引用原文"), ("source-extract", "bo-evidence")),
    ("文字修订", ("错句", "逐字修正", "删改", "修订回放"), ("inline-revision",)),
    ("翻牌揭晓", ("卡片翻转", "翻牌", "字符翻面", "flap"), ("split-flap",)),
    ("数字揭晓", ("大数字", "数字揭晓", "关键数字"), ("hero-stat", "split-flap", "dual-stat")),
    ("趋势折线", ("折线", "趋势图", "line chart"), ("data-story",)),
    ("分类柱状图", ("条形图", "柱状图", "bar chart"), ("data-bar",)),
    ("环形进度", ("圆环", "环形进度", "进度环", "donut"), ("effects-donut-progress", "score-gauge")),
    ("流向分布", ("桑基", "sankey", "两列流向"), ("effects-sankey-flow",)),
    ("并行计划", ("甘特", "并行任务", "关键路径", "gantt"), ("critical-path",)),
    (
        "时间顺序",
        ("时间轴", "时间线", "大事记", "chronology"),
        ("timeline", "bo-timeline", "evidence-timeline"),
    ),
    (
        "分屏比较",
        ("左右两个画面", "分屏", "改版前后", "改版之前和之后"),
        ("ab-split", "before-after", "compare-card"),
    ),
    ("天平取舍", ("天平", "权衡", "balance scale"), ("balance-scale",)),
    ("散点关系", ("散点", "相关性", "scatter"), ("scatter-relation",)),
    ("手机通知", ("手机屏幕", "手机通知", "推送通知"), ("bo-phone", "notif-stack")),
    ("命令行演示", ("命令行", "终端打字", "terminal"), ("terminal",)),
    ("聊天气泡", ("聊天气泡", "消息气泡", "对话框逐条", "chat bubbles"), ("chat-thread", "bo-window")),
    (
        "步骤和流程",
        ("流程图", "操作步骤", "workflow"),
        ("workflow-flow", "instruction-manual", "whiteboard-flow"),
    ),
    ("界面切换", ("界面变形", "元素一起变形", "界面之间切换", "ui morph"), ("ui-morph",)),
    ("站点路线", ("地铁线路", "铁路线", "地铁站点"), ("transit-map", "station-path")),
    ("前后景拉焦", ("拉焦", "转移焦点", "前后景", "rack focus"), ("focus-shift",)),
    ("光圈换章", ("相机光圈", "光圈收拢", "iris wipe"), ("iris-mode",)),
    ("色块扫屏", ("色块转场", "色块扫过", "色块推过"), ("color-wipe",)),
    ("翻页换章", ("书签", "书本翻页", "翻页转场"), ("bookmark-turn",)),
    ("胶带标题", ("胶带", "贴出标题", "便签贴上"), ("tape-title", "bo-sticky")),
    ("像素闯关", ("像素小人", "像素闯关", "马赛克像素", "pixel quest"), ("pixel-quest", "pixel-rpg")),
)

MOTIONS = (
    ("hide", "隐藏内容", ("隐藏翻译", "遮住中文", "隐藏中文", "遮掉答案", "隐藏答案")),
    ("reveal", "逐项出现", ("逐项出现", "逐条出现", "逐段出现", "一段段出现", "依次出现", "逐个出现")),
    ("resume", "跨镜头接续", ("跨镜头接续", "接着上一镜头", "原页接着讲")),
    ("overlay", "透明叠加", ("透明叠加", "透明底", "透明背景")),
    ("inset", "画中卡片", ("画中画", "画中卡片")),
)

NOISE = (
    "一个",
    "然后",
    "最后",
    "显示",
    "展示",
    "画面",
    "动效",
    "想要",
    "帮我",
    "一些",
    "开始",
    "让观众",
    "一张",
    "用来",
)


def _norm(value):
    return " ".join(
        re.findall(
            r"[a-z0-9]+|[\u3400-\u9fff]+", unicodedata.normalize("NFKC", str(value or "")).casefold()
        )
    )


def supports(row, capability):
    if not capability:
        return True
    flags = row.get("capabilities") or {}
    return (
        bool(flags.get("resume"))
        if capability == "resume"
        else capability in flags.get("events", ())
        or capability in flags.get("modes", ())
        or capability == flags.get("continuity")
    )


def _candidate(row, query, phrases, motions, intents):
    name, label = _norm(row["name"]), _norm(row["label"])
    use = _norm(row.get("when"))
    example = _norm(row.get("example"))
    tone = _norm(row.get("tone"))
    score = 0
    reasons = []
    if query in (name, label):
        score += 190
        reasons.append("名称或版式 ID")
    elif any(word and len(word) >= 2 and word in query for word in (name, label)):
        score += 75
        reasons.append("描述中包含版式名")
    elif len(query) >= 2 and any(query in field for field in (name, label)):
        score += 55
        reasons.append("名称包含搜索词")

    for reason, matches, names in phrases:
        if row["name"] in names:
            score += 55 - 8 * names.index(row["name"]) + min(12, sum(map(len, matches)))
            reasons.append(reason)

    # Descriptions are useful for long-tail custom templates. Short fragments carry little weight.
    candidates = " ".join((label, use, example, tone))
    fragments = sorted(set(re.findall(r"[a-z0-9]{3,}|[\u3400-\u9fff]{2,}", query)), key=len, reverse=True)
    fragments = [word for word in fragments if word not in NOISE]
    hits = [word for word in fragments if word in candidates]
    if hits:
        score += sum(min(22, 3 * len(word)) for word in hits[:4])
        reasons.append("用途或示例包含「" + "、".join(hits[:2]) + "」")
    if len(query) >= 2 and query in use:
        score += 20

    intent_hits = [label for iid, label in intents if iid in row.get("intents", ())]
    if intent_hits:
        score += min(26, 12 * len(intent_hits))
        reasons.append("适用意图「" + intent_hits[0] + "」")

    # A named scene needs some subject evidence. Shared actions alone would
    # recommend a timeline for a request about hiding a word's translation.
    if phrases and not reasons:
        return None
    capabilities = [label for code, label in motions if supports(row, code)]
    unmet = [label for code, label in motions if not supports(row, code)]
    if capabilities:
        score += (8 if reasons else 12) * len(capabilities)
        reasons.append("能力已登记「" + "、".join(capabilities) + "」")
    if unmet:
        score -= 6 * len(unmet)

    if score < 12 or not reasons:
        return None
    return score, {"name": row["name"], "reasons": reasons[:4], "unverified": unmet}


def search(catalog, words, *, intent="", capability=""):
    if not isinstance(words, str) or not 0 < len(words.strip()) <= MAX_QUERY:
        raise ValueError(f"请输入 1–{MAX_QUERY} 个字符")
    intents = {item["id"]: item["name"] for item in catalog["intents"]}
    if intent and intent not in intents:
        raise ValueError("未知动效意图")
    if capability and capability not in CAPABILITIES:
        raise ValueError("未知动效能力")

    query = _norm(words)
    if not query:
        return {"items": []}
    phrases = [
        (label, matches, names)
        for label, aliases, names in SCENES
        if (matches := [term for term in aliases if term in query])
    ]
    motions = [(code, label) for code, label, aliases in MOTIONS if any(term in query for term in aliases)]
    intent_matches = [
        (iid, label)
        for iid, label in intents.items()
        if any(len(word) >= 2 and word in query for word in re.split(r"[ /（）]+", label))
    ]
    scores = []
    explicit = any(query == _norm(row["name"]) for row in catalog["layouts"])
    for row in catalog["layouts"]:
        if not row["previewable"] or (explicit and _norm(row["name"]) != query):
            continue
        if (intent and intent not in row.get("intents", ())) or not supports(row, capability):
            continue
        result = _candidate(row, query, phrases, motions, intent_matches)
        if result:
            scores.append(result)

    ordered = [row for _, row in sorted(scores, key=lambda pair: (-pair[0], pair[1]["name"]))]
    return {"items": ordered}
