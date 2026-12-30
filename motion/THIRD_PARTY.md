# 第三方来源与署名（motion）

本文件记录 OneDraft 的版式来源。其中下列项目只提供了**风格描述**（配色、画面特征、适用场景），我们据此重新实现，没有使用对方的代码或素材。按 MIT 许可要求保留署名。

## 来自 XiaoyeCodes/code-animation-prompts 合集里的 MIT 部分（2026-12-04）

| 来源 | 许可 | 署名 | 我们据此做的 |
|---|---|---|---|
| code-video（X 系列） | MIT | Copyright (c) 2026 Bae-ChangHyun | 版式：终端打字（X14）、组装步骤（X28）、路线图（X16）、小票清单（X15）、翻牌揭晓（X11）、线索板（X22）、任务清单（X24）；风格包：合成波（X12 参考）、像素游戏（X13 参考） |
| Lemo-Opuscar（L 系列） | MIT | Copyright (c) 2026 LemoLab | 版式：拆解图（L14）、多方案对比（L10）、终端打字（L39）、任务清单（L49）；风格包：瑞士排版（L33）、Risograph 印刷（L28）、复古案卷（L29）、红色窗花（L26）、装饰艺术（L35）、水彩（L18） |
| mg-styles-15（V 系列） | MIT | Copyright (c) 2026 Vincentwei1021 | 风格包：贴纸讲解（V7）、包豪斯（V11）、合成波（V12）、赛博界面（V8）、极光（V10） |

第 5 批（同日）：
- code-video（X）：突发新闻（X21）、展品陈列（X20）、下期预告（X30）、天气预报（X25）、比分牌（X27）、漫画分格（X18 / X7）、逻辑推导（X31）；风格包霓虹灯牌（X12）、蜡笔绘本（X23 参考）。
- Lemo-Opuscar（L）：图标卡点（L38）、层级堆叠（L41）、前后对比（L3）、折线趋势（L40）、突发新闻包装（L8）；风格包木刻版画（L30）、旅行海报（L32）、钢笔淡彩（L23）、蜡笔绘本（L17）、50s 卡通（L48）。

MIT 许可全文见原仓库 `skills/code-animation-prompts/assets/library/第三方许可/`。

## 只做内部参考、不进产品的

同一合集里非 MIT 的部分（A–G、M、K、Z、H、R、O 系列）原作者约定「免费使用、禁止包装成收费产品」。这些只用来启发结构和叙事思路，不复制其文字，也不据此做要随 App 销售的模板。

## awesome-opus5-5-videos（第六批，12-04）
- 仓库：https://github.com/yihui-dev/awesome-opus5-5-videos （合集本身 MIT，© 2026 yihui-dev）
- 合集收录的是 X 上各作者公开的提示词和视频链接，提示词版权归各作者。我们**只借鉴题材方向**（做什么），没有复制任何提示词原文或代码。
- 借鉴方向 → 原创实现：
  - 版式：chat-thread 聊天对话、notif-stack 通知轰炸、ui-morph 界面变形、recipe 配方、kinetic-quote 金句搭建、funnel 漏斗筛选、
    browser-demo 浏览器演示、sketch-to-real 草图到成品、xray-reveal 透视揭秘、hero-stat 大数字
  - 风格包：oscilloscope 示波器、keynote 发布会、editorial-serif 文学社论、origami 折纸、collage 拼贴手账、film-noir 黑白胶片、math-lecture 数学讲义、loud-poster 撞色海报
- 商用：因为只取方向、代码全部原创，可用于付费 App；不要把合集里的提示词原文打包进产品。

## 许可复核（12-04 傍晚，直接看了两个原仓库）
- **mg-styles-15**（github.com/Vincentwei1021/mg-styles-15）：代码、提示词、文档、样片全部 MIT（字体、采样等第三方文件各自许可）。可商用，保留署名即可。15 个风格：01 flat-vector、02 line-art、03 isometric、04 3d-render、05 cel-boil、06 collage、07 liquid、08 morph、09 bauhaus、10 synthwave、12 aurora-glass、18 hanazi、19 paperclip、20 pixel、22 hud。
- **Lemo-Opuscar**（github.com/lemomo-ai/lemo-opuscar，2.0.0 起版权归 SecondFirst Pty Ltd / LemoLab）：**许可已分层**——代码（core/、tools/、styleboard/、plugin/、各 demo 的代码）是 MIT；**所有文档（含每个风格的 STYLE.md、DEMO.md）是 CC BY-NC 4.0**，把文档（整份、部分或改写）放进商业产品需要另买商业许可（lemomo.studio@gmail.com）。用它做出来的视频归使用者，可商用。2.0.0 之前发布的版本保留原许可。
  - 我们的风格包 / 版式是自写代码，只参考了风格描述；但打包成付费 App 前，L 系列来源的条目要么取得商业许可，要么换成通用参考重新定义（瑞士排版、Risograph、包豪斯这类本身是公共设计流派）。
## 风格包批量入库（12-04 晚，84 个）
- **mg-styles-15 剩余 8 个**（MIT）：扁平矢量 flat-vector、单线描 line-art、柔和 3D soft-3d、抖动手绘 cel-boil、液态流体 liquid、形变几何 morph-shapes、综艺花字 hanazi、回形针办公 paperclip。配色取自其样片代码。
- **Lemo-Opuscar 剩余 76 个**：只用了可商用的部分——
  - 配色：从各风格 `demo/` 里的代码（MIT）抽取颜色，再用海报 `poster.jpg`（CC BY 4.0，可商用、需署名）按面积取底色和强调色。
  - 中文名、分类、适用场景：来自 `styles/*/style.json`（MIT 数据）；适用场景是我们自己译成的中文。
  - **没有读取或改写任何 STYLE.md / DEMO.md / 提示词**（CC BY-NC），CSS 全部由 OneDraft 的生成脚本按分类原创实现。
  - 跳过：已有的、已下架的（工程蓝图、红色窗花、拼贴手账）、社区投稿的 memphis-diorama 和 crayon-world、模板 my-style。
- 署名：每个风格包首行注释写明配色来源和作者（LemoLab / Vincentwei1021）。
- 每个风格包都有 `/* 分类：xx */`，工作台和 `motion/catalog/layouts.md` 按分类分组。

## motion-prompt（12-04 晚）
- github.com/showheyohtaki/motion-prompt，MIT（Copyright (c) 2026 Shohei Ohtaki），写明代码、视频、图片都可商用。
- 用了它的动效**叫法和用途**：第十批 6 个图表版式（维恩图、四象限、逻辑树、循环图、鱼骨图、雷达图，`_gen_batch10.py`）和 4 种标题入场动效（遮罩显现、文字乱码、扫光、故障，`templates/_shared/ink.js` 的 `title_fx`）。代码全部是 OneDraft 自写，没有复制它的 Canvas 代码。
- 对照表：`motion/catalog/motion_vocab.md`。

## 动效类风格改做成版式（12-04 晚，38 个）
- Lemo-Opuscar 里 38 个「风格」本质是动效（片头、演示、数据、调查类），已从风格库下架（`motion/styles_retired/动效类_待做成版式/`），改成 Motion 版式（`_gen_batch11–14.py`）。
- 只参考了 style.json（MIT 数据）里的名字和一句话简介；动画是 OneDraft 按动画手法重新写的，没有用它的 STYLE.md / DEMO.md / 提示词，也没有复制样片代码。
- 12-04 晚追加：卡通动画、立体微缩、发光线条、传统工艺、速写板书（除手绘标注）、绘画插画（除水彩）、2.5D 像素这几类风格也下架，改做成版式（`_gen_batch15–18.py`，38 个）。同样只参考名字和一句话简介，代码自写。

## 第 19–20 批版式（2026-12-04）
由已退役的动效类风格改做：像素游戏、仪器实证、印刷版画、平面（尺度漫游/形变几何/剪影律动）、屏幕（赛博界面/1-bit 点阵/办公助手）、胶片（录像带/双重曝光/胶片直刻）。只参考了 Lemo（MIT 代码部分）与 motion-prompt（MIT）里的名称与一句话描述，模板代码全部为 OneDraft 自写；「办公小助手」为原创便利贴角色，不使用任何既有吉祥物形象。

## awesome-ai-motion 案例参考

来源为 [Awesome AI Motion 画廊索引（8c6f51d）](https://github.com/guanmo-ai/awesome-ai-motion/blob/8c6f51d9a4d3ee7be573cc2bcfc065bdd33ae7df/data/cases.json)。模板和风格 CSS 为 OneDraft 原创，只参考下表的表现手法。第三方视频、音轨、提示词、源码和素材的权利范围见[来源与复用说明](https://github.com/guanmo-ai/awesome-ai-motion/blob/main/THIRD_PARTY.md)。

| 入库素材 | 本地实现参考 | 作者原帖 |
|---|---|---|
| 双语词组对照 `phrase-gloss` | 用高亮强调词组，改成原文与释义一一对应 | [@vinceflibustier](https://x.com/vinceflibustier/status/2103590659852751268) |
| 原句拆块 `sentence-segments` | 把连续文本拆成边界可见、可数的片段 | [@ALSK_ai](https://x.com/ALSK_ai/status/2108026744968298654) |
| 散点关系图 `scatter-relation` | 用散点位置表达两变量关系，允许标记离群点 | [@doodlestein](https://x.com/doodlestein/status/2107806362621149433) |
| 队列缓冲演示 `queue-buffer` | 任务经过提交、等待队列、处理端 | [@FahimFaisaal](https://x.com/FahimFaisaal/status/2109631569182982524) |
| 缓存命中与淘汰 `cache-reuse` | 把重复读取、缓存命中和腾出空间做成连续状态 | [@dstartupkid](https://x.com/dstartupkid/status/2109225733382086866) |
| 双波形叠加 `signal-superposition` | 用共用坐标尺度的三条波形展示叠加和抵消 | [@0x_kaero](https://x.com/0x_kaero/status/2113610053609464279) |
| 钴蓝信息板 `cobalt-panel` | 蓝白图表和大面积页边色 | [@baptistelcx](https://x.com/baptistelcx/status/2103437700783038710) |
| 横线批注纸 `ruled-margin` | 带页边线的横线笔记纸和蓝墨字 | [@youssef_aymanc](https://x.com/youssef_aymanc/status/2107466191178711054) |

### awesome-ai-motion 扩充参考

沿用同一画廊索引。交互案例只保留有明确叙事用途的表现手法，再实现为可逐帧渲染的本地动效。

| 入库素材 | 本地实现参考 | 作者原帖 |
|---|---|---|
| 快捷键操作 `key-chord-demo` | 键帽与操作反馈同屏出现 | [@nikhilbhima](https://x.com/nikhilbhima/status/2109019765134213540) |
| 周计划时间块 `weekly-timeblocks` | 日历格和时段卡片组织一周安排 | [@LexnLin](https://x.com/LexnLin/status/2104148233106723099) |
| 并行任务甘特图 `critical-path` | 按共用工期展示任务并行与关键项 | [@marc_bara](https://x.com/marc_bara/status/2104166304177336520) |
| 剪辑多轨对齐 `editing-tracks` | 共用播放头扫过剪辑轨道 | [@NFT_Chen](https://x.com/NFT_Chen/status/2102681172367323300) |
| 注意力权重矩阵 `attention-grid` | 用受关注的词与权重解释注意力 | [@dotey](https://x.com/dotey/status/2103683057689522564) |
| 按语义重排搜索结果 `semantic-rerank` | 用搜索结果卡片解释词面和语义排位 | [@antonioleivag](https://x.com/antonioleivag/status/2107833536669532671) |
| 加权评分拆解 `weighted-decision` | 分别展示各项权重与相加结果 | [@dotey](https://x.com/dotey/status/2111097422810169575) |
| 递归调用栈 `nested-calls` | 逐层进入嵌套，在停止条件处返回 | [@emollick](https://x.com/emollick/status/2103688362960019567) |
| 前中后景拉焦 `focus-shift` | 以清晰度变化说明焦点移动 | [@RyanSael](https://x.com/RyanSael/status/2102591147927654847) |
| 预算分配罐 `budget-jars` | 用计量容器展示预算的分配量与余额 | [@Issayaui](https://x.com/Issayaui/status/2107499606494126235) |
| 知识关联图 `knowledge-links` | 用点线图表示可交叉的概念关联 | [@momoflilbit](https://x.com/momoflilbit/status/2105276821214532096) |
| 朱红数据板 `red-metrics` | 朱红主视觉配数据面板 | [@Gregoirechp](https://x.com/Gregoirechp/status/2103977724796649763) |
| 黑白大版 `mono-editorial` | 黑白高对比面积与字体层级 | [@Gdgtify](https://x.com/Gdgtify/status/2109859673742659812) |
| 棱彩边框 `prism-trim` | 在深色面板上用双色边线组织信息 | [@basit_designs](https://x.com/basit_designs/status/2117933307585499192) |

### awesome-ai-motion 第三批参考

沿用上方记录的画廊索引。以下条目按案例简介中的表现手法重新设计，使用本地模板、示例文案和 CSS。

| 入库素材 | 参考方向 | 作者原帖 |
|---|---|---|
| 句内修订回放 `inline-revision` | 在原句里划掉一个词组，再把修订嵌回原处 | [@galangaulia_](https://x.com/galangaulia_/status/2106223957506658698) |
| 原文摘引与出处 `source-extract` | 从一段原文抽出连续引文并保留出处 | [@X7mdNet](https://x.com/X7mdNet/status/2105177788043157811) |
| 书签翻页转章 `bookmark-turn` | 读书或教程跨章时翻走上一页，让书签落在新章 | [@BuildFastWithAI](https://x.com/BuildFastWithAI/status/2108055549200003356) |
| 圆点接力转场 `dot-bridge` | 用一个圆点扩散成点阵，再收进下一段标题 | [@uxmiles](https://x.com/uxmiles/status/2104618175803609305) |
| 文件传输进度 `transfer-stream` | 单个文件从来源传到目标，粒子流和进度同步推进 | [@manuelogomigo](https://x.com/manuelogomigo/status/2103614667038052364) |
| 上下文容量与超限 `context-meter` | 逐个加入文档并标出超过容量的部分 | [@mablesjoseph](https://x.com/mablesjoseph/status/2105472483054735781) |
| 名次交叉图 `rank-ribbons` | 把两期榜单按名次连线，展示谁上升、谁被反超 | [@kapishagarwal_](https://x.com/kapishagarwal_/status/2110370341050523999) |
| 词根词缀合成 `word-assembly` | 把词根和词缀从分散的释义卡合入完整单词 | [@Peache0e](https://x.com/Peache0e/status/2109077256643477816) |
| 开关与即时效果 `setting-effect` | 拨动一项设置，同时展示受它影响的具体内容 | [@kevin_t_ngo](https://x.com/kevin_t_ngo/status/2111974919353544757) |
| 重复尝试概率 `trial-chance` | 单次概率固定、各次独立时，演示尝试多次至少成功一次的概率 | [@Lattice_Node](https://x.com/Lattice_Node/status/2106313749846249487) |
| 棱镜分色 `prism-fan` | 让一束光折射成多束带标签的光线 | [@_goaltracker_](https://x.com/_goaltracker_/status/2109201684622913822) |
| 双城时差换算 `zone-pair` | 把同一时刻换算到另一城市并显示是否跨日 | [@LiveTranscriber](https://x.com/LiveTranscriber/status/2106659260683948113) |
| 卡片归档入夹 `file-gather` | 将几张分散的卡片收纳进同一文件夹 | [@wozu_co](https://x.com/wozu_co/status/2105662660779893062) |
| 专注时段种植园 `focus-garden` | 每完成一段专注时间长出一株苗，空盆保留未完成的时段 | [@ayhankorkmaz_](https://x.com/ayhankorkmaz_/status/2106684612822896770) |
| 中转行程票 `flight-ticket` | 用登机牌串起出发地、可选中转地和目的地 | [@priyansh0327](https://x.com/priyansh0327/status/2102472633057206409) |
| 书脊衬线 `book-leaf` | 衬线字与下划线 | [@lochan_twt](https://x.com/lochan_twt/status/2107796331561730439) |
| 粉黄网印 `ink-pop` | 黑白粉黄对比与网点 | [@aichrislee](https://x.com/aichrislee/status/2103878567540961335) |
| 橙黑裁切版 `citrus-register` | 橙黄排版与裁切线 | [@karanb192](https://x.com/karanb192/status/2103690266633032177) |

## MotionGit 模板合集

参考 [MotionGit 目录](https://motiontemplates.github.io/all/) 的公开简介，按 OneDraft 的文稿意图拆成独立镜头与配色。以下为本地重新实现的 HTML、动画和 CSS，未引入原工程、配音、音乐、素材或服务。编号采用目录中的 repositoryId。

| 本地条目 | 用途 | 参考条目 |
|---|---|---|
| 可可奶油线稿 `cream-etch` | 可可底手写知识笔记 | [124205 暖棕奶油线稿知识讲解](https://motiongit.com/@skgaga/warm-cream-line-knowledge) |
| 黏土实验台 `soft-clay` | 立体压边和柔和色块 | [517652 黏土实验台 · 知识讲解模板](https://motiongit.com/@adunext/knowledge-explainer-clay) |
| 靛蓝黄铜 `indigo-brass` | 靛蓝底与黄铜色双栏线 | [119278 同一张报纸 · 深靛黄铜知识讲解动画](https://motiongit.com/@qhx-hx/same-newspaper) |
| 墨绿粉笔 `chalk-green` | 粉笔板书与擦拭纹理 | [173723 粉笔黑板 · 知识讲解模板](https://motiongit.com/@adunext/knowledge-explainer-chalkboard) |
| 青柠演播室 `lime-studio` | 青柠色与深绿演播背景 | [776256 青柠口播版 46场景动效模板](https://motiongit.com/@erictan88315/green-ecosystem-presenter) |
| 读者来信开场 `reader-mail` | 信封展开，抽出署名和一个具体问题 | [483591 一封读者来信](https://motiongit.com/@reedphase-5e9a42/douyin-talk-02-letter) |
| 洗牌发章节 `deal-agenda` | 把要讲的议题从一副牌中依次发出，再突出当前一张 | [912092 牌桌洗牌](https://motiongit.com/@adunext/card-table-shuffle) |
| 书脊上架选读 `spine-shelf` | 一本本竖排书脊落在书架上，抽出其中一本并说明选读理由 | [992 ONE FLOOR · 一层（图书馆轴测）](https://motiongit.com/@nxxxxxx/one-floor-axonometric) |
| 相机光圈换章 `iris-mode` | 快门叶片闭合再打开，把上一节切换成下一节 | [172909 相机模式](https://motiongit.com/@adunext/camera-mode) |
| 竖排名签落印 `name-plaque` | 在人物侧边竖排写入姓名、身份并落下方印 | [395313 竖排姓名身份卡](https://motiongit.com/@fangcs/name-plaque-card) |
| 活动票根撕取 `ticket-invite` | 票根沿虚线撕开，将活动场次和参与方式分开呈现 | [416365 周末演出入场券](https://motiongit.com/@reedphase-5e9a42/dy-weekend-ticket) |
| 权衡天平 `balance-scale` | 两端先平衡再向更重要的一侧倾斜 | [1317 失衡天平 · 情绪独白口播](https://motiongit.com/@73345/emotion-balance-monologue) |
| 双轨延迟校准 `delay-caliper` | 两条毫秒刻度上的脉冲先错开再对齐，标出偏移方向和补偿量 | [560835 左右不在一个钟上 · 纸白时基](https://motiongit.com/@nxxxxxx/two-clocks) |
| 球面航程估算 `globe-route` | 在经纬球上连接两组坐标，估算两地大圆距离 | [286972 经纬路线简报](https://motiongit.com/@route-studio-56a39b/route-world-brief) |
| 固定增量与比例增长 `growth-race` | 同一起点每轮加固定值或按固定比例增长，两行同步推进并给出末轮值 | [808349 双色孔版 · 知识讲解模板](https://motiongit.com/@adunext/knowledge-explainer-riso) |
| 长期使用成本对算 `cost-lifetime` | 并排拆出一次投入、持续月费和期末回收，算出同一时长下两种方案的净成本 | [479134 汽车 · 四笔账](https://motiongit.com/@adunext/industry-cars-ownership-costs) |
| 区间巡检仪表 `band-gauges` | 逐项核对测量值有没有落在各自的目标区间，指针停在实测位置并给出偏高或偏低标记 | [502405 设备巡检读数台](https://motiongit.com/@workshop-studio-25158b/workshop-gauge-log) |
| 量价双层图 `candle-volume` | 用开高低收四个值画每期蜡烛线，下层成交量逐期同步出现 | [287792 量价图表：K线突破与分时动画](https://motiongit.com/@oubaba95128/volume-price-kline-charts) |

## 上游动效移植

- [Effects 数据版式](third-party/effects/README.md) 和 [Viz Gallery 图解](third-party/viz-gallery/README.md) 基于 MIT 许可的 Remotion Effects Library。许可全文随源码和应用包分发。
- [原生 Effects 组件](third-party/effects-native/README.md) 与 [原生 Remocn 组件](third-party/remocn-native/README.md) 使用 Preact 和 OneDraft 时间线，原始代码与许可证随附。


## jxd-vibemotion-library 后续迁移

[Remocn 原生版式](third-party/remocn-native/)包含逐词字幕、动效图标和按帧驱动的场景。Remocn、Preact 和 Feather 使用 MIT 许可，Lucide 使用 ISC 许可。对应许可随源码分发。

[图表、讲解镜头和程序化背景](third-party/ported-scenes/README.md)记录了 Effects、Motion Explainer、Shotcraft 和 Remocn 的固定源码版本。图表使用 D3，程序化背景使用 Paper Shaders。许可证及 Apache NOTICE 随源码分发。
