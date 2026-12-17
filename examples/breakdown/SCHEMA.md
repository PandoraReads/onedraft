# 对标拆解 + 文案：数据格式

流程：对标视频 → `motion/tools/breakdown.py` 出材料包 → Agent 看联系表 + 转写，写 **breakdown.json** → 用户确认入库 → 写新选题时按入库的结构模板写 **script.json** → 录口播（或 TTS）→ 粗剪 → `script.json` 里的画面标注自动变成版式、标题、音效 → timeline.json → 剪映草稿。

原则：**只拆结构、重做画面**。不复用对标视频的画面、文案、水印；拆出来的是「怎么讲、怎么剪」。

## 拆解的三个目的
1. **有效开头三要素，严格记录**：**封面图、标题、开头**。原样记录（封面存原图 / 截图，标题存原文，开头存前 3 / 5 / 8 秒逐字稿 + 开头联系表），再分析为什么有效。
2. **结构**：段落怎么排、节奏多快、每段用什么手法。
3. **动效 / 风格入库**：每个镜头的动效、转场、文字动画、版式风格，拆成自己的 motion 版式 / 风格包 / 动效预设（用 HTML 重做，不截原片）。

材料包（`motion/tools/breakdown.py`）：`meta.json`（标题 / 博主 / 平台 / 链接 / 数据）、`cover.*`（原封面；没给就先取第一帧并标「待补」）、`opening_sheet.png` + `opening.json`（开头）、`sheet_XX.png`（全片镜头联系表）、`clips/shot_XXX.mp4`（每个镜头的小片段，看动效用）、`transcript.json`、`shots.json`、`stats.json`。

## 1. breakdown.json（一条对标视频的拆解）
```json
{
  "source": {"title": "", "creator": "", "platform": "抖音|B站|小红书|视频号|YouTube", "url": "", "aspect": "9x16", "duration": 62.4},
  "topic_type": "清单盘点",
  "title": {"text": "原标题逐字", "formula": "数字 + 结果 + 反差", "hooks": ["数字", "反问", "痛点", "身份", "对比", "悬念"],
            "keywords": [], "length": 18, "why": "为什么有效"},
  "cover": {"file": "cover.jpg", "text": "封面大字逐字", "layout": "人像左 + 大字右 / 纯大字 / 截图 + 圈注", "face": "有 / 无，表情",
            "colors": ["#..."], "font_style": "粗黑描边", "elements": ["箭头", "emoji"], "consistent_with_title": true, "why": ""},
  "opening": {"first_3s": "逐字", "first_8s": "逐字", "frames": "opening_sheet.png",
              "technique": "结果前置 / 反常识 / 提问 / 冲突 / 身份背书 / 福利预告", "visual": "开头画面怎么做（大字、快切、特写…）",
              "retention_device": "留人钩子：看到最后有… / 第 3 个最好用", "why": ""},
  "stats": {"shots": 31, "avg_shot": 2.0, "chars_per_sec": 5.6, "speech_ratio": 0.92},
  "structure": [
    {"role": "hook", "start": 0, "end": 3.2, "summary": "反问 + 结果前置", "technique": "反常识数字", "text_pattern": "你还在用 X？其实 Y 只要 Z 秒"},
    {"role": "pain", "...": "..."},
    {"role": "point", "index": 1, "...": "..."},
    {"role": "cta", "...": "..."}
  ],
  "shots": [
    {"i": 0, "start": 0, "end": 1.4, "type": "aroll|screen|layout|broll|title|meme",
     "motion": {"desc": "卡片从下弹入 + 数字滚动", "transition_in": "快速缩放", "text_anim": "逐字弹出", "clip": "clips/shot_000.mp4"},
     "layout": "numbered-list",
     "packaging": {"title": "花字 / 字幕样式描述", "transition": "", "sfx": "", "zoom": "推近|无"}}
  ],
  "packaging_style": {"caption": "字幕位置 / 字号 / 描边", "colors": ["#..."], "fonts": "", "bgm_mood": "轻快|舒缓|紧张", "sfx_density": "每 10 秒约 N 个"},
  "candidates": {
    "structure_template": {"name": "", "roles": ["hook", "pain", "point×3", "summary", "cta"], "timing": "钩子 ≤3s，每个要点 8–12s"},
    "style_pack": {"name": "", "notes": "配色 / 线条 / 纹理（只描述，不取原图）"},
    "layouts": [{"name": "", "semantic": "compare", "exists": "compare-card", "notes": ""}],
    "motion_effects": [{"name": "数字滚动弹入", "where": "shot 3", "how": "从 0 滚到目标值 + 回弹", "apply_to": "data-bar / 标题", "status": "已有 | 待做"}],
    "title_formula": {"pattern": "{数字}个{对象}，{结果}", "examples": ["原标题"]},
    "cover_template": {"layout": "", "text_rule": "≤8 字，两行", "colors": []},
    "opening_pattern": {"pattern": "先给结果 → 再说为什么", "first_line_template": "这 {N} 个 {X}，让我 {结果}"},
    "packaging_preset": {"name": "", "rules": ["要点标题：黄底花字 + 弹入 + 叮"]}
  },
  "takeaways": ["值得学的 3 点", "不适合自己的地方"]
}
```
`candidates` 是入库候选，**用户确认后**才写进 `breakdown/library/*.json`（标题公式、封面模板、开头模式、结构、包装预设、动效）。

## 2. 结构模板库（`breakdown/library/structures.json`）
从多条对标里归纳，供写文案时套用：
```json
{"name": "清单盘点·反常识开头", "topic_types": ["清单盘点", "工具介绍"],
 "roles": [
   {"role": "hook", "dur": "2–3s", "how": "结果前置或反常识数字", "visual": "aroll + 大字标题"},
   {"role": "pain", "dur": "3–5s", "how": "说出观众的困扰", "visual": "aroll"},
   {"role": "point", "repeat": "3–5", "dur": "8–12s", "how": "名称 → 一句话价值 → 演示", "visual": "tool-card → screen"},
   {"role": "summary", "dur": "4–6s", "visual": "recap"},
   {"role": "cta", "dur": "2s", "visual": "recap 的引导按钮"}],
 "from": ["对标视频 id 列表"]}
```
内置素材库在 `engine/presets/library/`（随程序走）；你追加的条目在数据目录 `breakdown/library/` 里，优先级更高。

## 3. script.json（导演稿：文案 + 逐句画面标注）
```json
{
  "mode": "rebuild | replicate | derive | retopic | own",
  "ref": "breakdown/<对标 id>/breakdown.json（复刻时必填）",
  "from": "scripts/<草稿 id>/script.json（二创 / 换题时必填）",
  "title_options": [{"text": "", "formula": "", "from": "对标标题公式 / 模板库"}],
  "cover": {"text": "封面大字", "layout": "", "image_need": "需要的人像 / 截图", "from": ""},
  "opening": {"text": "开头逐字（前 3–8 秒）", "technique": "", "mirrors": "复刻时：对应对标开头的哪句"},
  "topic": "5 个让我效率翻倍的 AI 工具", "topic_type": "清单盘点", "aspect": "9x16",
  "structure": "清单盘点·反常识开头", "style_pack": "handdrawn-notes", "target_duration": 60,
  "voice": "default | tts:<音色名>",
  "edit_design": {"key_line": "L15", "why": "", "arc": "好奇 → 紧张 → 释然", "plain_lines": ["L14", "L16"]},
  "lines": [
    {"id": "L1", "role": "hook", "text": "这 5 个工具，帮我每天省下 2 小时。",
     "emotion": "惊喜", "keywords": ["5 个工具", "2 小时"],
     "visual": {"type": "aroll", "title": {"text": "每天省 2 小时", "preset": "撞色描边"}},
     "sfx": ["叮叮"]},
    {"id": "L3", "role": "point", "index": 1, "text": "第一个是 Obsidian……",
     "visual": {"type": "layout", "layout": "tool-card", "data": {"name": "Obsidian", "tagline": "…", "tags": [], "features": []}}},
    {"id": "L4", "role": "point", "text": "打开以后点这里……",
     "visual": {"type": "screen", "need": "录屏：Obsidian 新建笔记", "annotate": "redpen"}}
  ],
  "materials_needed": ["录屏：Obsidian 新建笔记", "截图：…"]
}
```
### 字段规则（以 `motion/tools/check_script.py` 为准）
- `mode`：`rebuild` 重构（选题 → 新稿）/ `replicate` 复刻（对标 → 稿，必填 `ref`）/ `derive` 二创改写（已有稿 → 改版，必填 `from`）/ `retopic` 换题重写（已有稿的结构 → 新选题，必填 `from`）/ `own` 用作者的原稿（逐字保留，只断句配画面）。
- `visual.type`：`aroll` 口播出镜 / `screen` 录屏 / `layout` 讲解版式 / `broll` 素材站空镜 / `title` 纯标题卡。
- `layout`：`visual.layout` 只能填 `motion/catalog/layouts.md` 里的英文名；`visual.data` 的键只能用该版式的变量（含「隐藏开关」，如 `reveal: "skeleton"`）；数组 / 对象直接写 JSON。可选 `visual.style` 单独换这一句的风格包。本片风格是 BotOffice 系列时，没写 `visual.style` 的版式会按章节自动轮换底色；想全片一个颜色，在顶层写 `"style_rotate": false`。
- `screen`：`visual.need` 写「录屏 A：要录什么」，同一字母的几句会合并成一段连续录屏；`visual.annotate` 圈注样式（redpen / marker / sticky / tape / badge / scribble / bracket / spotlight）。
- `aroll` 上可加 `visual.title: {text, preset}` 大字标题，preset 取标题样式库（常用：撞色描边）。
- `sfx`：音效名列表，只能用库里的名字（`motion/catalog/layouts.md` 末尾）；写了就要写 `sfx_reason`。工作台还会按关键词自动配音效，这里只写特别想要的。
- `record_mode`（必写）：`talking` = 口播 + 录屏（分开录，主视频是出镜口播）；`screencast` = 录屏即口播（边操作边讲，主视频是横屏录屏）。工作台新建项目时按它选模式。
- `style_pack`：本片用的风格包名。
- 开场（`role: hook`）至少一句用真实画面（`aroll` / `screen` / `broll`），不要全是动画版式。
- 对比卡 `wrong_right` 的错误示范写完整的错误说法，不要只放一个词，免得像在否定这个词本身。
- `chapter`：章节序号（从 1 开始，对应 `chapters` 列表），只写在每章第一句上。
- `keywords` 驱动字幕重点词高亮；`emotion` 给包装规则用。
- `text` 就是提词稿原句；录完口播后按文字匹配找到每句的时间。品牌片尾这类没有口播的句子 `text` 写「—」。
- `edit_design`（剪辑设计）：全片只选一句重点句（`key_line`），它拿最强的一个画面；`plain_lines`（一般是它前后各一句）保持素：只出镜，至多一句大字。工作台会在重点句前留半拍静音。改了它要从「粗剪」起重跑。
- 检查 + 生成提词稿：`python3 motion/tools/check_script.py scripts/<id>/script.json --prompter`（有错误时不写提词稿）。

## 1b. 深度拆解字段（可选）
写进 breakdown.json 顶层；`motion/tools/breakdown_report.py` 会把它们排成一页完整报告 `report.html`（工作台对标库卡片上的「完整报告」）。没写的部分报告会退回老字段。
文字里可以用 `**加粗**` 和 `==高亮==` 标重点。数字类（时长、画幅、硬切时间点、口播字数、字 / 分钟、字幕段数、互动比）由脚本从 meta / stats / shots / transcript 自动算，不用手写。

```json
{
  "verdict": {"headline": "一句话结论：它赢在哪（带具体数字）", "nature": "定性：这是一条 X 视频，不是 Y 视频（观众看完得到什么）"},
  "metrics_notes": {"aspect": "画幅的解读", "cuts": "剪辑节奏的解读", "speech": "语速的解读", "captions": "字幕样式", "interaction": "互动数据说明", "interaction_read": "互动结构说明了什么（藏赞比 / 评论率）"},
  "visual_title": "一套「XX」系统",
  "visual_system": [{"name": "全程复用的视觉元素", "desc": "怎么做 + 为什么好用"}],
  "visual_notes": [{"title": "值得单独说的一点（如横屏 / 不用录屏）", "text": "…"}],
  "opening": {"lines": [{"t": "00:00", "text": "原话", "does": "这句在干什么"}], "formula": "钩子公式：A → B → C", "notes": ["和别的钩子比，这个靠的是什么"]},
  "structure": [{"label": "段落短名", "deliverable": "这段给观众的可数交付物（5 个设置 / 1 张表）", "...": "原有字段"}],
  "structure_title": "一条「XX 体」视频", "structure_notes": ["结构判断"],
  "copy": {"title": "文案特点概括", "patterns": [{"name": "句式", "examples": ["原文例子"], "effect": "作用"}], "notes": [{"title": "口语分寸 / 主动说缺点 / 场景选择", "text": "…"}]},
  "conversion": {"items": [{"item": "封面 / 标题 / 正文 / 前置CTA / 结尾CTA / 标签", "how": "这条怎么做的", "eval": "评价"}], "gap": "唯一缺的转化点"},
  "weaknesses": {"title": "短板：一句话", "lead": "", "points": ["具体问题"], "note": "对自己意味着什么（差异化空位）"},
  "compare": {"title": "对照：…", "head": ["", "这条", "另一条"], "rows": [["维度", "…", "…"]], "conclusions": ["可以直接用的结论"]},
  "replicable": [{"action": "动作", "verdict": "强烈推荐 / 直接抄 / 看情况 / 谨慎", "needs": "需要什么条件（版式名）", "pitfall": "坑"}],
  "script_template_title": "XX 体", "script_template": "同款脚本模板（分时段，带「← 作用」注释）",
  "variant_idea": {"title": "差异化版本", "lead": "", "steps": ["…"]}
}
```
写法要点：结论先行、每个判断带证据（时间点 / 原话 / 数字）；区分观察到的和推断的（推断写「（推断）」）；短板和可复刻清单要落到「自己怎么做」。样例：`breakdown/demo-first-video/breakdown.json`。
