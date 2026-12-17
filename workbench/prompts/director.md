{{common}}

# 任务：给已经定稿的口播稿配画面，写导演稿 script.json

导演稿是给剪辑工作台的契约：工作台不做判断，照它执行。口播文字已经由作者确认，**每句的 id 和 text 一个字都不能改**，你只加画面和包装字段。

## 已确认的口播稿
{{voice}}

## 这篇的设置
- 画幅 {{aspect}}；平台 {{platform}}；包装套装 {{packaging}}（这套偏好的版式调性见下面的指南）；风格包 {{style_pack}}；录制方式 {{record_mode}}

## 作者指定要用的素材（全部用上，再按它们的气质去挑同风格的补足）
{{picks}}

## 配画面的规矩（版式选用指南）
{{guide}}

## 可用的版式（名字和 data 变量只能从这里取；变量值是 JSON 的直接写 JSON）
{{layouts}}

## 可用的风格包
{{styles}}

## 可用的音效名（sfx 只能用这些）
{{sfx}}

## 剪映里已下载的转场（transition 只能用这些）
{{transitions}}

## 剪映里已下载的人物特效（aroll_fx 只能用这些）
{{fx}}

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
  - layout：{"type":"layout","layout":"版式英文名","data":{按该版式变量填，用作者的真实内容，不留示例文字}}，可选 "style" 单独换这一句的风格。
  - screen：{"type":"screen","need":"录屏 A：要录什么","annotate":"redpen|marker|sticky|tape|badge|scribble|bracket|spotlight"}；同一段录屏连续几句用同一个字母。口播稿里 screen_need 不为空的句子用 screen。
  - broll：工作台会按 query 去 Pexels / Pixabay 搜真实拍摄的空镜视频，铺满画面，口播自动变小窗。写法：{"type":"broll","query":"英文 1–3 个词，写镜头里能拍到的具体东西","alt":["备用英文词","再一个"],"zh":"这句想要的画面（中文一句）"}。
    - 适合：痛点、场景描述、讲概念、情绪、转折的句子（如「收藏了 50 个教程」→ query "bookmarks scrolling phone"）。
    - 不适合：要真实操作的举例 / 演示（用 screen）；有数字、对比、步骤、清单的句子（优先 layout）；钩子第一句和结尾（出镜）。
    - query 写具体画面而不是抽象概念（写 "person typing laptop night"，不写 "productivity"）；不要品牌、名人、具体产品界面。
    - {{broll_rule}}
  - aroll 可以加大字：{"type":"aroll","title":{"text":"≤14 字","preset":"撞色描边"}}。
- 画面要丰富：60–90 秒至少 6 种不同版式；同一版式全片最多 2 次（chapter-bar、brand-outro、叠加类除外），不连用 3 句；纯口播（aroll 无版式无大字）全片不超过 35%，最多连续 2 句；有数字、对比、步骤、清单、原因的句子优先给版式。重点句前后要留素，见上面的剪辑规则。
- **作者划的重点（lines 里的 marks）**：这是作者亲手标的重点词，这句一定要让它出现在屏幕上——出镜句用 title 大字写出它（≤14 字，可以把重点词放进一句短标题里），或者选能放关键词的版式把它放进 data，或者用叠加类关键词版式；字幕也会自动高亮它。marks 不要改字。
- 字要放得下：小格子每格 2–8 字；标题竖版 ≤14 字、横版 ≤18 字。条目多的版式动画长，别配在很短的句子上。
- 钩子第一句、引导关注最好出镜（aroll + title）；最后一句 brand-outro（text 「—」）。
- aroll_fx（人物特效）：按这句的情绪挑，一条视频 2–5 次，同一个最多 2 次，不连用，严肃句和录屏句不用。
- transition（转场）：写在需要转场那一段的第一句（通常是每章第一句），按内容挑：反转用冲击感强的，并列举例用推 / 滑 / 擦除，时间推进用翻页，收尾用叠化 / 模糊；全片 3–6 个，不要全一样。第一句不写。
- sticker（可选）：吐槽、反转、共鸣句特意加一张，名字取指南里的贴纸表；严肃结论句、金句不贴。
- sfx（可选）：只写特别想要的，同时写 sfx_reason；默认不加，相邻两句别都响。

## 只输出一个 JSON 对象（完整的 script.json）
顶层字段：mode、topic、topic_type、aspect、platform、target_duration、record_mode、structure、opening_pattern、packaging_preset、style_pack、library_used、edit_design、voice（写 "default"）、facts_checked、title_options、cover、opening、chapters、lines、materials_needed。
lines 里每句：id、role、text（原样）、chapter（原样）、keywords、emotion、visual，按需加 aroll_fx、transition、sticker、sfx、sfx_reason、index。
