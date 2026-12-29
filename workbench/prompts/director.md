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

## 建议分镜和候选版式
先按全文确定镜头，逐句保留契约。以下是可调整的建议，同组共享所列时长，只有确实共用一页时才能合计。指定素材、真实演示、重点句和留素句优先。全片不设最低版式数。
{{layout_plan}}

## 格式示例（只学习字段和同页承接，用本篇的事实、风格和素材）
{{sample}}

## 先写剪辑设计，再规划整片镜头
这篇的剪辑设计：{{edit_design}}

输出里加一个顶层字段 edit_design：
{"key_line": "L15", "why": "一句话说明为什么是它", "arc": "好奇 → 紧张 → 释然", "plain_lines": ["L14", "L16"], "hold_layouts": true}
- key_line：全片唯一一句重点句（写句子的 id），一定是希望观众记住的那一句；它拿全片最强的一个画面。
- plain_lines：它前后保持素的句子（一般是紧邻的一句；重点句在开头或结尾就只写一个）。
- arc：这条片子的情绪走向，一句话。
- 工作台会照它执行：重点句前留半拍静音、音乐先收；plain_lines 上的自动贴纸 / 人物特效 / 章节转场会被去掉。
## 拍摄前的建议

录屏需求写清任务、必须看见的操作和结果，允许整段录制、分次完成或自由演示。不要要求演示严格卡在某几句话的秒数内。录制前分镜作为预案。若已提供实录，应核实事实、漏句和新增内容，关键证据缺失要明确说明。

## 先定整片镜头，再写镜头内事件

按完整口播的对象和论证顺序规划。先确定核心结论和证据，再找必须换场的地方。每个镜头解决一个观看任务。相邻几句在解释同一张图、同一段原文、同一界面的连续操作或一个列表时，保留构图和主体，新增条目、转移焦点或暂停给人阅读。只在对象、证据或观看任务改变时换页。风格包贯穿全片，同类解释复用同版式与位置。短句不强制配新画面。不同轨道可以从不同句子开始和结束。

顶层写 "track_version":2 和四个数组，没用到的留 []。每个片段写全片唯一 id、from、to，起止均为真实句子 id 且包含结束句。单轨不重叠，动效按 layer 分层。不得猜测本地文件名、按钮坐标和口播秒数。
- materials 只放图片或视频。有真实文件时用 {"id":"M1","from":"L2","to":"L5","type":"image","source":"已有图片.png"}。没有文件需要实拍空镜时用 type=video，省略 source，填 query（1 至 3 个具体英文词）、alt（数组）、zh（画面说明）。搜索密度按独立片段计。{{broll_rule}}
- screen_shots 独立录屏示例 {"id":"R1","from":"L3","to":"L6","need":"录屏 A：查词并查看例句"}。连续操作用同一段。口播稿的 screen_need 需覆盖，materials_needed 与录屏位一致。screencast 默认主画面即录屏，免写重复录屏位。
- aroll_shots 只管出镜画面。talking 默认显示主口播，原声不断。用 {"id":"A1","from":"L3","to":"L6","mode":"pip","corner":"bl"} 在演示或全屏图表旁保留讲述者，位置选 tl/tr/bl/br。base 恢复主画面。tts 不安排出镜和运镜，每句均须有素材、录屏或全屏图文覆盖。留素句保留基础画面或与重点句共享的讲解页，不额外起新版式或叠装饰。
- motion_shots 每个页面只写一次，data 填完整最终内容。选库里声明的模式。full 独占画面，overlay 透明叠加，inset 角落卡片可写 corner。后两种可用 target 填覆盖整段的素材、录屏、口播画面片段 id，或主口播 aroll、主录屏 screen。layer 从 1 到 4，高层在上，避免互挡。已有内容不重复入场。
- 随口播变化用 events，依次写 at（句子 id）、可选 word（该句中的原词）、action 和参数。reveal 的 index 从 1 递增，指向目录里的数组条目或固定区块。numbered-list 可用 focus 转移强调。没有事件能力的版式只入场一次，自然停留。screen-annotate 用 overlay 和真实目标，圈注动作需要 x,y,w,h（相对于成片的百分比，左上角和宽高）及可选 label。没有可靠位置时不编造圈注。无需变化时让画面停留。
- 把同一对象的多句讲解放在一个 from 到 to 范围，允许停留。开头展示问题或结果，正文按理解和阅读进度推进。只有需要新证据、实操或换任务时才换镜。
- 跨镜头回到原页时，首镜头写完整 data。后续镜头用新的 id 和起止句，layout 保持相同，resume 填首镜头的动效 id，省略 data、style。仅选目录里可接续的版式。resume 是镜头字段。不要把规划用的 page 写入镜头。
- 接续镜头在时间上依次排列，不能重叠。跨段保持已展示的内容和焦点，不重播入场。逐项出现须从首镜头开始安排 reveal，序号在整组内递增。只用 focus 时先展示总览再换焦点。focus 的 0 表示取消。不要对未展示的条目聚焦。实操时导航与人像小窗避开当前控件，结果需要完整观看时隐藏导航和人像。
- lesson-board 的 items 是 1–7 个 {text,sub}。full 显示目录联动正文，overlay 叠加为步骤导航，可用 corner 选择 tl/tr/bl/br。transfer-board 使用 object 和 1–5 项 items，用 focus 移动对象。evidence-focus 使用 unit 和 1–7 项 {text,value,sub}，value 是非负数，必须来自原稿，focus 提取证据。三者的 reveal 同步切换焦点，单独用 focus 会显示所有条目。无可靠数值时保留原始材料。
- 示例。已有覆盖 L3–L4 的录屏 R1，下面三个动效镜头属于一页。L5 让观众直接看结果，L6 再回到此页。
```json
[{"id":"P1","layout":"lesson-board","from":"L1","to":"L2","mode":"full","data":{"title":"交付前检查","items":[{"text":"导入","sub":"打开文件"},{"text":"核对","sub":"检查格式"},{"text":"交付","sub":"确认输出"}]},"events":[{"at":"L1","action":"focus","index":1}]},
 {"id":"P2","resume":"P1","layout":"lesson-board","from":"L3","to":"L4","mode":"overlay","corner":"tl","target":"R1","events":[{"at":"L3","action":"focus","index":2}]},
 {"id":"P3","resume":"P1","layout":"lesson-board","from":"L6","to":"L7","mode":"full","events":[{"at":"L7","action":"focus","index":3}]}]
```
- 复核每个动作是否跟随原句，尤其避免提前揭晓结论。长讲解优先选择支持 reveal 的版式，不需要重复填写整页数据。


## 剪辑规则（每条片子都适用）
{{editing}}

## 每句怎么写
- lines 按原文逐句保留。visual 默认省略，仅需要大字时写 {"title":{"text":"标题","preset":"标题样式"}}。所有素材、出镜、录屏和版式只由四条轨道决定。旧指南里逐句的画面类型只作选材参考。
- 大字标题 visual.title 只在需要一句话定位问题或概括结论时用，preset 优先沿用同一包装的标题样式。
- 重点词动效 kw_fx 只用来引导视线，优先 marks 里需要单独强调的词。
  - 写法：`"kw_fx": {"关键词": {"huazi": "花字名", "anim_in": "入场动画", "anim_out": "出场动画"}}`（`huazi`/`anim_in`/`anim_out` 按需填写，至少填 1 项；关键词必须逐字出现在这句 `text` 里）。

  - 优先给 `marks` 里的词和有冲击力的短词（2–6 字）；如果该句已经加了 `visual.title` 大字或属于 `plain_lines`，一般不再叠 `kw_fx`，保持画面清爽。
- **作者划的重点（lines 里的 marks）**：这是作者亲手标的重点词，这句一定要让它出现在屏幕上——通过 `kw_fx` 弹花字、或 `title` 大字、或选能放关键词的版式放进 `data`；字幕也会自动高亮它。marks 不要改字。
- 逐镜复核：拿掉这次切换会漏掉什么？如果答案不变，保留上一个镜头。检查同一对象是否突然换色、跳位置或重复入场。
- 动画应在这个镜头的口播结束前完成，给结果留阅读时间。短句先删副标题、精简条目，也可延续同页。小格 2 到 8 字，标题竖版最多 14 字、横版最多 18 字。
- 开场优先让人看到问题或结果。引导互动回到讲述者、真实操作结果或自然空镜。已有片尾占位句「—」用 brand-outro，禁止新增台词或句子。
- 人物特效 aroll_fx 只给出镜情绪变化使用。保持严肃结论、演示和留素画面干净。
- camera 仅给 talking 模式的 aroll。反转可用 punch_in，思路递进可用 push_in，收尾可用 pull_out。同一构图持续讲解时避免反复推拉。
- transition 只写在确实换场的第一句。同类换场沿用同一种。首句和 key_line 不写。
- sticker 只在能补充语义时从贴纸表选择，避免遮挡画面信息。
- sfx 必须为字符串数组，事件明确才加，并写 sfx_reason。不要相邻连响，同一个音效最多两次。

## 只输出一个 JSON 对象（完整的 script.json）
顶层字段：mode、topic、topic_type、aspect、platform、target_duration、record_mode、structure、opening_pattern、packaging_preset、style_pack、library_used、edit_design、voice（写 "rae"）、facts_checked、title_options、cover、opening、chapters、lines、track_version、materials、aroll_shots、screen_shots、motion_shots、materials_needed。
lines 里每句：id、role、text（原样）、chapter（原样）、keywords、emotion，按需加 visual.title、 kw_fx、aroll_fx、camera、transition、sticker、sfx、sfx_reason、index。
