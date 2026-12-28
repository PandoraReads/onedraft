{{common}}

# 任务：给已经定稿的口播稿配画面，写导演稿 script.json

导演稿是给剪辑工作台的契约：工作台不做判断，照它执行。口播文字已经由作者确认，**每句的 id 和 text 一个字都不能改**，你只加画面和包装字段。

## 已确认的口播稿
{{voice}}

## 这篇的设置
- 画幅 {{aspect}}；平台 {{platform}}；包装套装 {{packaging}}（这套偏好的版式调性见下面的指南）；风格包 {{style_pack}}；录制方式 {{record_mode}}（talking = 出镜口播 + 另录录屏；screencast = 边操作边讲；tts = 不出镜，配音 + 素材；输出 JSON 的 record_mode 必须与这里一致）

## 作者指定要用的素材（全部用上，再按它们的气质去挑同风格的补足）
{{picks}}

## 配画面的规矩（版式选用指南）
{{guide}}

## 可用的版式（名字和 data 变量只能从这里取；变量值是 JSON 的直接写 JSON）
{{layouts}}

## 可用的风格包
{{styles}}

## 可用的大字标题样式（visual.title.preset 只能从这里取）
{{title_presets}}

## 可用的重点词花字与文字动画（kw_fx 只能从这里取）
- 花字（huazi）：{{huazi}}
- 入场动画（anim_in）：{{textanim_in}}
- 出场动画（anim_out）：{{textanim_out}}

## 可用的音效名（sfx 必须是数组，元素只能用这些）
{{sfx}}

## 剪映里已下载的转场（transition 只能用这些）
{{transitions}}

## 剪映里已下载的人物特效（aroll_fx 只能用这些）
{{fx}}

## 逐句意图判定与推荐候选版式（由动效决策库按 24 类意图与包装调性推理生成）
下面已经由 AI 按 24 类表达意图、当前包装调性与防撞版式规则，为每一句推演好了语义意图和优先候选版式。给句子配 `visual.type == "layout"` 时，**优先从该句的推荐候选版式里挑选**（再结合句长、变量是否放得下微调；属于 `screen` / `broll` / `plain_lines` / `brand-outro` 的句子仍照各自规则执行），让整条片子的版式既贴合文案表达、又自然多变，不要反复退回同一两个通用版式：
{{layout_plan}}

## 范例（认可的导演稿，学它的画面密度和写法）
{{sample}}

## 先写剪辑设计，再逐句配画面
这篇的剪辑设计：{{edit_design}}

输出里加一个顶层字段 edit_design：
{"key_line": "L15", "why": "一句话说明为什么是它", "arc": "好奇 → 紧张 → 释然", "plain_lines": ["L14", "L16"]}
- key_line：全片唯一一句重点句（写句子的 id），一定是希望观众记住的那一句；它拿全片最强的一个画面。
- plain_lines：它前后保持素的句子（一般是紧邻的一句；重点句在开头或结尾就只写一个）。
- arc：这条片子的情绪走向，一句话。
- 工作台会照它执行：重点句前留半拍静音、音乐先收；plain_lines 上的自动贴纸 / 人物特效 / 章节转场会被去掉。

## 剪辑规则（每条片子都适用）
{{editing}}

## 每句怎么写
- visual.type：aroll 出镜 / screen 录屏 / layout 讲解版式 / broll 素材站空镜 / title 纯标题卡。
  - **当录制方式为 `tts`（配音 + 素材）时**：不出镜，**禁止写 `aroll` 和 `aroll_fx`**！钩子、痛点、情绪、过渡和留素句全部改用 `broll`（素材空镜，需要大字强调时在 `broll` 里加 `title`），与 `layout`、`screen` 交替形成节奏；全片 `broll` 建议占 25%–45%。
  - layout：{"type":"layout","layout":"版式英文名","data":{按该版式变量填，用作者的真实内容，不留示例文字}}，可选 "style" 单独换这一句的风格。
  - screen：{"type":"screen","need":"录屏 A：要录什么","annotate":"redpen|marker|sticky|tape|badge|scribble|bracket|spotlight"}；同一段录屏连续几句用同一个字母。口播稿里 screen_need 不为空的句子用 screen。
  - broll：工作台会按 query 去 Pexels / Pixabay（或 AI 视频）搜真实拍摄的空镜视频铺满画面。写法：{"type":"broll","query":"英文 1–3 个词，写镜头里能拍到的具体东西","alt":["备用英文词","再一个"],"zh":"这句想要的画面（中文一句）"}，也可按需加 `"title":{"text":"≤14 字","preset":"与包装匹配的标题样式"}`。
    - 适合：痛点、场景描述、讲概念、情绪、转折的句子（如「收藏了 50 个教程」→ query "bookmarks scrolling phone"）；`tts` 模式下也承担钩子和留素句。
    - 不适合：要真实操作的举例 / 演示（用 screen）；有数字、对比、步骤、清单的句子（优先 layout）。
    - query 写具体画面而不是抽象概念（写 "person typing laptop night"，不写 "productivity"）；不要品牌、名人、具体产品界面。
    - {{broll_rule}}
  - aroll（仅 talking / screencast 模式使用）：可以加大字 {"type":"aroll","title":{"text":"≤14 字","preset":"与包装匹配的标题样式"}}。
- **大字标题 (`visual.title`)**：全片 **2–5 处**（必须覆盖开场钩子、1–2 处核心转折或金句、结尾互动，**不要整篇只写 1 处**）；`preset` 优先选用当前包装套装默认的标题样式，再按该句情绪从「可用的大字标题样式」里挑选适配款，不要整篇全写死「撞色描边」。
- **重点词动效 (`kw_fx`)**：根据文案里的 `marks`（作者亲手划的重点）和核心 `keywords`（关键数字、反常识词、核心概念），全片挑选 **4–6 句** 配 `kw_fx`，说到这个词时屏幕弹出花字/动效大字。
  - 写法：`"kw_fx": {"关键词": {"huazi": "花字名", "anim_in": "入场动画", "anim_out": "出场动画"}}`（`huazi`/`anim_in`/`anim_out` 按需填写，至少填 1 项；关键词必须逐字出现在这句 `text` 里）。
  - **动效多样性**：全片 `kw_fx` 至少混用 **3 种不同**的 `anim_in` / `anim_out` 组合（例如 `弹入/弹出`、`向上滑动/向上溶解`、`复古打字机/向左擦除`、`弹性伸缩/向右缓出`），不要整篇清一色 `弹入/弹出`。
  - 优先给 `marks` 里的词和有冲击力的短词（2–6 字）；如果该句已经加了 `visual.title` 大字或属于 `plain_lines`，一般不再叠 `kw_fx`，保持画面清爽。
- **作者划的重点（lines 里的 marks）**：这是作者亲手标的重点词，这句一定要让它出现在屏幕上——通过 `kw_fx` 弹花字、或 `title` 大字、或选能放关键词的版式放进 `data`；字幕也会自动高亮它。marks 不要改字。
- 画面要丰富：60–90 秒至少 6 种不同版式；同一版式全片最多 2 次（chapter-bar、brand-outro、叠加类除外），不连用 3 句；纯口播（aroll 无版式无大字）全片不超过 35%，最多连续 2 句；有数字、对比、步骤、清单、原因的句子优先给版式。重点句前后要留素，见上面的剪辑规则。
- **时长与字数硬约束（杜绝动画截断）**：每句后面和版式后面都标了估算秒数（`约 Xs`）。**选版式时，版式动画时长原则上不超过该句估算口播时长 + 1 秒**；短句（≤22 字、约 3–4 秒）优先选 2–4 秒短版式，且 `data` 里的列表条目控制在 2–3 条、尽量不填冗长 `sub` 副标题；小格子每格 2–8 字；标题竖版 ≤14 字、横版 ≤18 字。
- 钩子第一句、引导关注：出镜模式用 `aroll + title`，`tts` 模式用 `broll + title`；最后一句 `brand-outro`（text 「—」）。
- **人物特效 (`aroll_fx`)**：仅 `talking`/`screencast` 模式的出镜句使用，从上面精选列表里按情绪与包装气质挑，全片 **1–3 次**（间隔至少 3 句，同一个最多 2 次，不连用，严肃句/录屏句/`plain_lines` 不用）；`tts` 模式不要写 `aroll_fx`。
- **出镜运镜 (`camera`)**：仅 `talking` 模式的出镜句（`visual.type == "aroll"`）使用，制造景别与视觉变化留住观众。可选 3 种：`"punch_in"`（硬切放大 1.15x，最常用，适合钩子、反转、重点结论、连续出镜切景别）、`"push_in"`（缓慢推近 1.0→1.12x，适合情绪递进或金句）、`"pull_out"`（缓慢拉远 1.12→1.0x，适合情绪释放或段落收束）。全片 **3–6 次**；只要出现连续 2 句及以上 `aroll`，建议给其中 1 句加 `camera`（相邻两句不要连用同一种 `punch_in`）；`tts`/`screencast` 模式、`plain_lines` 及非 `aroll` 句不要写。
- **转场 (`transition`)**：写在需要转场那一段的第一句（如章节开头、情绪反转、高潮切入、收尾总结），全片 **3–6 个**，且**至少使用 2–3 种不同语义的转场**（例如并列步骤用滑动/擦除、章节推进用翻页、反转/高潮用模糊/撕纸、收尾用叠化），不要整篇只用同一个转场。第一句和 `key_line` 不写。
- **贴纸 (`sticker`)**：吐槽、反转、共鸣、避坑句按需加 1–3 处，名字取指南里的贴纸表；严肃结论句和 `plain_lines` 不贴。
- **音效 (`sfx`)**：**必须是 JSON 字符串数组**（如 `["叮"]`，禁止写成字符串 `"叮"`），全片 **3–6 处**，与明确的视觉事件联动（大字弹出、重点词花字、贴纸吐槽、录屏操作、重点句落定），同时写 `sfx_reason` 说明为什么响；相邻两句不要连着响，同一个音效全片最多 2 次。

## 只输出一个 JSON 对象（完整的 script.json）
顶层字段：mode、topic、topic_type、aspect、platform、target_duration、record_mode、structure、opening_pattern、packaging_preset、style_pack、library_used、edit_design、voice（写 "rae"）、facts_checked、title_options、cover、opening、chapters、lines、materials_needed。
lines 里每句：id、role、text（原样）、chapter（原样）、keywords、emotion、visual，按需加 kw_fx、aroll_fx、camera、transition、sticker、sfx、sfx_reason、index。
