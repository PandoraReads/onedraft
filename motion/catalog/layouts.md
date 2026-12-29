# 版式目录（自动生成，勿手改）

**配画面先看 `layout_guide.md`（按句子意图挑版式）**，这里查变量。写导演稿时 `visual.layout` 只能填下面的英文名；`visual.data` 的键只能用该版式列出的变量 id。
值是数组 / 对象的变量，直接写 JSON（不要写成字符串）。`bg` 一般不填（工作台自己定）。

共 228 个版式、33 个风格包。

## 版式

### ab-split（双屏对比）
- `title`：标题（可空）　默认：`同一句话，用 / 不用 Skill`
- `prompt`：顶部提示词条（可空）　默认：`做一段 30 秒的动画：为什么我们会拖延`
- `left`：左屏 JSON：{label, tone: good|bad, caption?, src?（图片绝对路径；不填=绿幕，剪映里抠绿后垫视频）}　默认：`{"label": "✓ 用了新 Skill", "tone": "good", "caption": "有故事、有转场、字不挤"}`
- `right`：右屏 JSON：{label, tone: good|bad, caption?, src?}　默认：`{"label": "✗ 没用 Skill", "tone": "bad", "caption": "字堆满屏，画面不动"}`
- `hold`：两屏同时播放几秒　默认：`6`
- `winner`：最后标出赢家：left / right / 空　默认：`left`
- 用途：同一件事用 / 不用两段效果并排对比，左右两段视频（或截图）同时播放　例句：「同一句话，左边是没用 Skill 写的，右边是用了的，你自己看。」（意图：二选一对比 / 前后变化、叠在录屏 / 实拍上）
- 示例：`motion/templates/ab-split/examples/skill-vs.json`

### agenda-flash（目录快闪）
- `items`：环节 JSON：["环节 1", "环节 2", …]（建议 2–4 个，每个 ≤8 字）　默认：`["剪辑插件安装", "导演 SKILL", "复用 SKILL"]`
- `per`：每个环节停几秒　默认：`1.2`
- 用途：开头 5 秒用超大字砸出本期 2–4 个环节　例句：「这期就三件事：装插件、写导演 Skill、让它复用。」（意图：预告本期内容）
- 示例：`motion/templates/agenda-flash/examples/overlay.json`, `motion/templates/agenda-flash/examples/workbuddy.json`

### agent-sim（小人模拟）
- `title`：标题（可空）　默认：`坚持日更的人，一年后还剩多少`
- `a`：A 组 JSON：{name, start: 0–1}（开始时占比）　默认：`{"name": "还在更", "start": 0.9}`
- `b`：B 组名字　默认：`停更了`
- `end`：结束时 A 组占比（0–1）　默认：`0.15`
- `steps`：几代 / 几个阶段（3–12）　默认：`12`
- `unit`：代的单位　默认：`个月`
- 用途：讲一群人随时间的此消彼长（留存、淘汰、传播）　例句：「100 个说要日更的人，一年后还在更的，只剩 15 个。」（意图：数据趋势 / 占比 / 排名 / 规模、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/agent-sim/examples/daily.json`

### anime-dash（速度线冲刺）
- `kicker`：左上小字（可空）　默认：`EPISODE 03`
- `lines`：冲进来的句子 JSON：["…"] 1–3 句　默认：`["赶在发布前", "把视频剪完！"]`
- `sub`：最后一句小字（可空）　默认：`—— 工作台，出发`
- 用途：热血、赶 deadline、冲刺感的一句话　例句：「离发布只剩一小时，我要把这条视频剪完！」（意图：开场钩子 / 片名、节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/anime-dash/examples/rush.json`

### archive-lighttable（放大镜核对）
- `title`：标题（可空）　默认：`网上都说，其实原文是`
- `docs`：资料 JSON：[{label, text}] 2–4 份　默认：`[{"label": "转载文章", "text": "Claude 一次能读 10 本书"}, {"label": "二手笔记", "text": "上下文无限长"}, {"label": "官方文档", "text": "上下文约 100 万 tokens"}]`
- `target`：放大镜最后停在第几份（从 1 数）　默认：`3`
- `claim`：被纠正的说法　默认：`无限长`
- `truth`：原件上的说法　默认：`100 万 tokens`
- 用途：核对原文 / 原始资料，发现流传的说法不对　例句：「网上都说这句话是乔布斯说的，我翻了原始采访，根本不是。」（意图：证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/archive-lighttable/examples/ctx.json`

### assembly-line（流水线加工）
- `title`：标题（可空）　默认：`一段口播是怎么变成视频的`
- `input`：最开始的东西　默认：`🎙 一段口播`
- `stations`：工位 JSON：[{name, output}] 2–5 站　默认：`[{"name": "转写", "output": "📝 逐字稿"}, {"name": "粗剪", "output": "✂️ 去掉口误"}, {"name": "加版式", "output": "🎞 有画面"}, {"name": "推到剪映", "output": "✅ 草稿"}]`
- 用途：一个东西经过几道工序被加工成成品（原稿→成片）　例句：「一段口播进去，切口误、配字幕、加画面，出来就是成片。」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/assembly-line/examples/video.json`

### assembly-steps（组装步骤）
- `title`：标题　默认：`3 步装好 Obsidian 插件`
- `steps`：步骤 JSON：[{text, sub?, icon?}]，2–6 步；icon 是一个符号或 emoji　默认：`[{"text": "打开设置", "sub": "左下角齿轮", "icon": "⚙"}, {"text": "关掉安全模式", "sub": "第三方插件", "icon": "🔓"}, {"text": "搜索并安装", "sub": "输入插件名", "icon": "🔍"}, {"text": "启用…`
- 用途：像组装说明书一样分步骤，适合搭建类教程　例句：「搭这套系统只要四步，跟着装就行。」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/assembly-steps/examples/obsidian-plugin.json`

### attention-grid（注意力权重矩阵）
- `title`：短标题　默认：`「它」更关注哪个词`
- `rows`：行标签，最多 5 项　默认：`["小猫", "睡着了", "它"]`
- `cols`：列标签，最多 5 项　默认：`["小猫", "睡着了", "它", "安静"]`
- `weights`：行列二维数组，填 0–1　默认：`[[0.7, 0.15, 0.1, 0.05], [0.3, 0.5, 0.15, 0.05], [0.65, 0.1, 0.15, 0.1]]`
- `focusRow`：高亮行，序号从 1 起，0 表示无　默认：`3`
- `note`：可选图注　默认：`示意权重，不是模型实测值。`
- 用途：用二维矩阵同时呈现多个输入的关联权重，颜色深浅对应数值。适合注意力、特征图和相关性；制作示意图时明确标注　例句：「模型读到「它」时，对「小猫」的关注更高。」（意图：框架 / 层级 / 组成 / 原理、定义 / 讲一个概念）
- 示例：`motion/templates/attention-grid/examples/demo.json`

### aurora-quote（极光金句）
- `quote`：金句　默认：`工具会过时，判断力不会`
- `author`：署名（可空）　默认：`—— 作者`
- 用途：抒情、温柔的金句，适合段落收尾或片尾前　例句：「慢一点没关系，方向对就行。」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/aurora-quote/examples/judge.json`

### balance-scale（权衡天平）
- `title`：取舍问题　默认：`数量和理解，怎么选？`
- `left`：左侧，6 字内　默认：`多刷几篇`
- `right`：右侧，6 字内　默认：`真正读懂`
- `priority`：倾向 left、right 或 equal　默认：`right`
- 用途：两端先平衡再向更重要的一侧倾斜。用于价值取舍和主观权衡，不用倾斜角度表示精确数值　例句：「我愿意少刷几篇文章，把更多时间留给真正读懂。」（意图：二选一对比 / 前后变化、金句 / 观点 / 结论）
- 示例：`motion/templates/balance-scale/examples/demo.json`

### band-gauges（区间巡检仪表）
- `title`：标题　默认：`三项录音自检 · 示例`
- `readings`：2–3 项，label、value、unit、min、max，min 和 max 是目标区间两端　默认：`[{"label": "延迟", "value": 96, "unit": "ms", "min": 20, "max": 80}, {"label": "底噪", "value": -58, "unit": "dB", "min": -70, "max": -50}, {"label": "语速", "valu…`
- 用途：逐项核对测量值有没有落在各自的目标区间，指针停在实测位置并给出偏高或偏低标记。适合产品实测与参数验收　例句：「这一轮录音检查，延迟偏高，另外两项都在目标范围里。」（意图：证据 / 辟谣 / 核对 / 揭秘、一个关键数字）
- 示例：`motion/templates/band-gauges/examples/demo.json`

### before-after（前后对比）
- `title`：标题　默认：`用 AI 之后，周报时间`
- `left`：之前 JSON：{label, value, unit, sub?}　默认：`{"label": "之前", "value": 180, "unit": "分钟", "sub": "翻聊天记录、凑字数"}`
- `right`：之后 JSON：{label, value, unit, sub?}　默认：`{"label": "之后", "value": 15, "unit": "分钟", "sub": "一句话交给 Claude"}`
- 用途：同一件事改之前 / 改之后，强调变化　例句：「以前剪一条要 3 小时，现在 20 分钟。」（意图：二选一对比 / 前后变化）
- 示例：`motion/templates/before-after/examples/weekly-report.json`

### bo-badge（BO·员工工牌）
- `title`：左侧标题（可用 \n 换行）　默认：`新同事\n报到`
- `desc`：左侧说明（可空）　默认：`每个 Bot 一张工牌：部门、职责、工时，一眼看清`
- `dept`：部门代号（2 字母）　默认：`CR`
- `name`：员工名　默认：`选题编辑`
- `duty`：一句话职责　默认：`每天早上交 3 个选题`
- `id`：工号　默认：`CR-07`
- `hours`：工时　默认：`9:00–18:00`
- `level`：等级　默认：`Lv.3`
- `avatar`：头像里的字（1–2 个）　默认：`>_`
- `button`：底部按钮（可空）　默认：`招聘 · 1 金币`
- `hold`：停几秒　默认：`1.5`
- 用途：介绍一个 Bot / 员工 / 角色：BotOffice 工牌落下来（部门、职责、工号、工时、等级）　例句：「这位是我的选题编辑，每天早上交 3 个选题。」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/bo-badge/examples/default.json`

### bo-branch（BO·分支图）
- `title`：标题　默认：`一个仓库，两个工作区`
- `root`：根卡 JSON：{title, desc, color?}　默认：`{"title": "main", "desc": "同一个仓库", "color": "yellow"}`
- `branches`：分支 JSON：[{title, desc, color?}]（2–3 个）　默认：`[{"title": "notes-ui", "desc": "界面任务 · 独立目录", "color": "mint"}, {"title": "notes-docs", "desc": "文档任务 · 独立目录", "color": "pink"}]`
- `hold`：停几秒　默认：`1.5`
- 用途：一个东西分出几条（仓库 → 工作区、需求 → 分工）：根卡 + 黑线 + 分支卡　例句：「同一个仓库，开两个工作区，互不打架。」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/bo-branch/examples/default.json`, `motion/templates/bo-branch/examples/three.json`

### bo-chapter（BO·章节页）
- `tag`：章节标签　默认：`CHAPTER 01`
- `title`：大标题（可用 \n 换行）　默认：`一个群，\n三家 Agent`
- `desc`：说明一行（可空）　默认：`方案、写码、复查，交给同一个群接力完成`
- `hat`：机器人帽子颜色　默认：`yellow`
- `hold`：停几秒　默认：`1.5`
- 用途：进入新章节：整屏章节色 + CHAPTER 标签 + 大标题；配合风格包按章节换底色　例句：「第一部分，一个群里怎么让三家 Agent 接力。」（意图：转场 / 章节切换）
- 示例：`motion/templates/bo-chapter/examples/default.json`, `motion/templates/bo-chapter/examples/single.json`

### bo-checklist（BO·清单打勾）
- `title`：标题　默认：`上线前 5 件事`
- `items`：清单 JSON：字符串数组（3–6 条）　默认：`["封面大字不超过 12 个", "开头 3 秒说结果", "字幕全部校对", "置顶评论写好", "发布时间定在晚 8 点"]`
- `stamp`：最后的圆章（可空，可用 \n 换行）　默认：`全部\n搞定`
- `hold`：停几秒　默认：`1.5`
- 用途：清单 / 检查项逐条打勾，最后盖一个「全部搞定」圆章（3–6 条）　例句：「上线前检查这 5 件事。」（意图：列清单 / 盘点几个、流程 / 步骤 / 工作流）
- 示例：`motion/templates/bo-checklist/examples/default.json`

### bo-compare（BO·前后对比）
- `title`：标题　默认：`用之前 vs 用之后`
- `left`：左卡标签　默认：`之前`
- `right`：右卡标签　默认：`之后`
- `rows`：对比行 JSON：[{label, a, b, pa, pb}]，a/b 显示的值，pa/pb 条长 0–100（2–4 行）　默认：`[{"label": "写一条文案", "a": "6h", "b": "1h", "pa": 75, "pb": 12}, {"label": "剪一条视频", "a": "8h", "b": "2h", "pa": 100, "pb": 25}, {"label": "每周更新", "a": "1 条", "…`
- `hold`：停几秒　默认：`1.5`
- 用途：用之前 / 用之后、旧方法 / 新方法的数字对比：两张卡 + VS + 进度条　例句：「以前写一条文案要 6 小时，现在 1 小时。」（意图：二选一对比 / 前后变化、一个关键数字）
- 示例：`motion/templates/bo-compare/examples/default.json`

### bo-cycle（BO·循环图）
- `title`：标题　默认：`越用越顺手`
- `desc`：说明（可空，可用 \n 换行）　默认：`每次复盘都写进它的记忆，\n下次少说一遍`
- `center`：圆心文字（≤3 字）　默认：`记忆`
- `items`：环上节点：字符串数组（3–4 个，按顺时针）　默认：`["做", "复盘", "写进记忆", "下次更快"]`
- `hold`：停几秒　默认：`1.5`
- 用途：一个会循环 / 越转越好的过程：虚线环转动 + 圆心 + 3–4 个节点　例句：「做完复盘，写进记忆，下次就更快。」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/bo-cycle/examples/default.json`

### bo-evidence（BO·证据墙）
- `title`：标题　默认：`大家怎么用`
- `cards`：卡片 JSON：[{name, handle?, quote, tag, color?}]（2–3 张）　默认：`[{"name": "示例用户 A", "handle": "@sample_1", "quote": "“排队的任务回家前就跑完了。”", "tag": "出门后用手机看进度", "color": "pink"}, {"name": "示例用户 B", "handle": "@sample_2", "quote…`
- `hold`：停几秒　默认：`1.5`
- 用途：摆证据：几条用户反馈 / 推文 / 评论截图斜贴在墙上，胶带 + 一句结论标签（名字用真实来源或标明示例）　例句：「看看大家都怎么用它。」（意图：证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/bo-evidence/examples/default.json`

### bo-fan（BO·工具卡扇形）
- `title`：标题　默认：`我常用的 4 个工具`
- `tools`：工具 JSON：[{name, desc, letter?, color?}]（3–5 个；最后一个会跳出来）　默认：`[{"name": "Claude", "desc": "写稿 · 拆解", "color": "pink"}, {"name": "剪映", "desc": "剪辑 · 字幕", "color": "yellow"}, {"name": "Obsidian", "desc": "笔记 · 素材", "color…`
- `hold`：停几秒　默认：`1.5`
- 用途：盘点几个工具 / 产品：卡片叠成一摞再扇形展开，最后一张（主推的）跳出来　例句：「我每天用的就这 4 个工具。」（意图：列清单 / 盘点几个）
- 示例：`motion/templates/bo-fan/examples/default.json`

### bo-flow（BO·流水线）
- `title`：标题　默认：`一条视频的流水线`
- `steps`：步骤 JSON：[{title, desc?, color?}]（3–5 步）　默认：`[{"title": "选题", "desc": "对标库挑一条"}, {"title": "文案", "desc": "导演稿 + 口播"}, {"title": "剪辑", "desc": "自动出剪映草稿"}, {"title": "发布", "desc": "标题 / 封面 / 话题"}]`
- `summary`：底部总结（可空）　默认：`选题 → 文案 → 剪辑 → 发布，一个群接力`
- `hold`：停几秒　默认：`1.5`
- 用途：一条流程 / 流水线的几步：步骤卡 + 虚线 + 小球跑过每一步（3–5 步）　例句：「从选题到发布，一共四步。」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/bo-flow/examples/default.json`

### bo-outro（BO·片尾）
- `line`：标语前半句　默认：`人下班了，`
- `line2`：标语后半句（换色，可空）　默认：`办公室还亮着`
- `sub`：胶囊（可空）　默认：`下期见 · 你的账号名`
- `hold`：停几秒　默认：`1.5`
- 用途：收尾 / 下期见：方块机器人 + 一句标语 + 账号胶囊；配 botoffice-night 是夜景版　例句：「人下班了，办公室还亮着，我们下期见。」（意图：引导关注 / 导流 / 下期）
- 示例：`motion/templates/bo-outro/examples/default.json`, `motion/templates/bo-outro/examples/paper.json`

### bo-phone（BO·手机通知）
- `title`：标题　默认：`你不在的时候`
- `desc`：说明（可空，可用 \n 换行）　默认：`同事们一直在干活，\n回来看一眼就知道进度`
- `items`：通知 JSON：[{name, text, time?, color?}]（2–5 条）　默认：`[{"name": "Codex", "text": "接口跑通，等你看一眼", "time": "02:14", "color": "mint"}, {"name": "Claude", "text": "选题写好 3 个", "time": "07:30", "color": "pink"}, {"name"…`
- `hold`：停几秒　默认：`1.5`
- 用途：人不在时后台进度 / 手机上收到通知：手机升起，通知一条条落下　例句：「早上醒来，手机上已经是同事们的进度。」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/bo-phone/examples/default.json`

### bo-quote（BO·金句卡）
- `quote`：金句（≤16 字）　默认：`你不是一个人在创业`
- `mark`：要划荧光笔的词（必须是金句里的一段）　默认：`创业`
- `by`：署名 / 补一句（可空）　默认：`—— 有一盏灯，一直为你亮着`
- `tag`：角落标签（可空）　默认：`今日金句`
- `hold`：停几秒　默认：`2.0`
- 用途：金句 / 观点收束：白色引语卡落下，关键词划荧光笔；配 纸色底　例句：「说到底，你不是一个人在创业。」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/bo-quote/examples/default.json`

### bo-sticky（BO·便签批注）
- `title`：标题　默认：`把意见写在代码旁边`
- `window`：窗口标题　默认：`diff · style.css`
- `code`：代码行 JSON：字符串数组；以 - 开头标红、+ 开头标绿　默认：`[".toolbar {", "  display: flex;", "  gap: 4px;", "  padding: 8px 12px;", "}", "- .btn { margin: 0 2px; }", "+ .btn { margin: 0 12px; }"]`
- `note`：便签大字（≤6 字）　默认：`按钮太挤`
- `note_sub`：便签小字（可空）　默认：`第 12 行，间距改 12px`
- `hold`：停几秒　默认：`1.5`
- 用途：代码 / 文档上的一处重点：窗口里放代码（-/+ 标红绿），黄便签拍上去写意见　例句：「我直接在这一行写意见，它就改。」（意图：演示操作（没有录屏时）、金句 / 观点 / 结论）
- 示例：`motion/templates/bo-sticky/examples/default.json`

### bo-timeline（BO·时间线）
- `title`：标题　默认：`跟着老板过一天`
- `events`：节点 JSON：[{time, text, color?}]（3–5 个）　默认：`[{"time": "09:00", "text": "大家坐好了", "color": "white"}, {"time": "11:00", "text": "招一位新同事", "color": "pink"}, {"time": "14:00", "text": "群里接力干活", "color": "sk…`
- `hold`：停几秒　默认：`1.5`
- 用途：一天 / 一段时间里的几个节点：时间轴画出来，卡片上下交错（3–5 个）　例句：「跟着我过一天：早上九点，大家已经坐好了。」（意图：时间线 / 历程）
- 示例：`motion/templates/bo-timeline/examples/default.json`

### bo-title（BO·片头）
- `title`：标题（≤10 字）　默认：`我的 AI 同事们`
- `sub`：副标题胶囊（可空）　默认：`一人公司 · 第 12 期`
- `hat`：机器人帽子颜色：red / yellow / pink / mint / sky / lilac　默认：`red`
- `hold`：停几秒　默认：`1.5`
- 用途：片头亮片名：方块头机器人掉下来 + 樱桃红标题块；BotOffice 风格片的默认片头　例句：「这期聊聊我的 AI 同事们。」（意图：开场钩子 / 片名）
- 示例：`motion/templates/bo-title/examples/default.json`, `motion/templates/bo-title/examples/launch.json`

### bo-window（BO·窗口卡群聊）
- `tag`：左上章节标签（可空）　默认：`设置 → 群聊`
- `window`：窗口标题　默认：`BotOffice · 群聊`
- `members`：成员 JSON：[{name, role, color?}]（2–5 个）　默认：`[{"name": "Claude", "role": "策划", "color": "pink"}, {"name": "Codex", "role": "写码", "color": "mint"}, {"name": "Grok", "role": "复查", "color": "sky"}, {"name"…`
- `messages`：消息 JSON：[{name, text, color?}]（1–4 条）　默认：`[{"name": "Claude", "text": "先拆成三步：界面、接口、测试。", "color": "pink"}, {"name": "Codex", "text": "界面写好了，接口跑通。", "color": "mint"}, {"name": "Grok", "text": "复查：第 12…`
- `button`：右下角按钮（可空）　默认：`发给群 →`
- `hold`：停几秒　默认：`1.5`
- 用途：讲多个 Agent / 同事在一个群里接力：窗口卡里左边成员、右边消息逐条出现，最后按下发送　例句：「我把需求丢进群里，三家 Agent 自己分工。」（意图：演示操作（没有录屏时）、定义 / 讲一个概念）
- 示例：`motion/templates/bo-window/examples/default.json`

### boil-list（抖动手绘清单）
- `title`：标题　默认：`做视频最耗时间的 4 件事`
- `items`：条目 JSON：["…"] 2–6 条　默认：`["想选题", "改文案", "找素材", "对字幕"]`
- `hl`：要圈出来的条目（从 1 数，可空）　默认：`4`
- 用途：轻松口吻的清单，线条一直轻轻抖，像手绘动画　例句：「我每天必开的三个工具：Obsidian、剪映、Claude。」（意图：列清单 / 盘点几个）
- 示例：`motion/templates/boil-list/examples/time.json`

### bookmark-turn（书签翻页转章）
- `previous`：上一章，10 字内　默认：`读懂原文`
- `next`：下一章，10 字内　默认：`回到语境复习`
- `bookmark`：书签文字，5 字内　默认：`第二章`
- 用途：读书或教程跨章时翻走上一页，让书签落在新章。填写相邻两章的短标题　例句：「读完这一章，接下来我们看看怎么复习。」（意图：转场 / 章节切换、时间线 / 历程）
- 示例：`motion/templates/bookmark-turn/examples/demo.json`

### brand-outro（品牌片尾）
- `brand`：品牌名　默认：`你的账号名`
- `tag`：黄色胶囊副标题　默认：`AI 工作流 · 第二大脑`
- `slogan`：一句话　默认：`带你把 AI 用进每天的工作和学习`
- 用途：片尾最后一句（固定用）　例句：「—」（意图：引导关注 / 导流 / 下期）
- 示例：`motion/templates/brand-outro/examples/brand.json`

### breaking-news（突发新闻）
- `label`：角标　默认：`突发`
- `headline`：标题　默认：`Claude 发布新模型，编程能力再创新高`
- `points`：滚动条要点 JSON：[..]　默认：`["长任务可连续工作数小时", "价格不变", "今天起全量开放"]`
- `source`：来源　默认：`官方博客`
- `time`：时间　默认：`12月4日 10:00`
- 用途：爆炸性消息开场，红色突发条　例句：「刚刚，OpenAI 又发了一个新模型。」（意图：新闻 / 资讯 / 发布、开场钩子 / 片名）
- 示例：`motion/templates/breaking-news/examples/model-release.json`

### brick-stack（积木搭起来）
- `title`：标题（可空）　默认：`一个账号是怎么搭起来的`
- `blocks`：积木 JSON：从下往上 ["…"] 2–7 块　默认：`["选定赛道", "固定栏目", "稳定更新", "沉淀模板", "做成产品"]`
- `top`：塔顶小旗（可空）　默认：`🚩 起号成功`
- 用途：一点点积累、搭起来的过程（习惯、系统、作品集）　例句：「每天一块小积木，30 天后就是一座塔。」（意图：列清单 / 盘点几个、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/brick-stack/examples/account.json`

### briefing-board（方案逐项过检）
- `title`：标题（可空）　默认：`三种剪辑方案，哪个能落地`
- `options`：方案 JSON：["…"] 2–4 个　默认：`["全手动", "外包", "工作台"]`
- `criteria`：检查项 JSON：[{name, results: [true/false…]}]，results 和方案一一对应　默认：`[{"name": "一天能出几条", "results": [false, true, true]}, {"name": "成本可控", "results": [true, false, true]}, {"name": "风格统一", "results": [false, false, true]}]`
- `winner`：胜出的方案（从 1 数）　默认：`3`
- `stamp`：印章字　默认：`就它了`
- 用途：几个方案逐项打勾打叉，最后拍板选一个　例句：「三个剪辑方案我逐项比了一遍，最后选了剪映草稿。」（意图：多方案比较 / 选型 / 优先级）
- 示例：`motion/templates/briefing-board/examples/edit.json`

### browser-demo（浏览器演示）
- `title`：标题（可空）　默认：`不用翻教程，搜这一句就够`
- `url`：地址栏　默认：`x.com/search`
- `query`：搜索框里打的字　默认：`Grok Bot 自动化`
- `results`：结果 JSON：[{title, desc}]，2–4 条　默认：`[{"title": "用 Grok Bot 搭群聊助手", "desc": "3 步接入，自动整理群消息"}, {"title": "定时任务模板合集", "desc": "日报 · 周报 · 资讯摘要"}, {"title": "常见报错怎么解决", "desc": "权限、频率限制、超时"}]`
- `pick`：最后点第几条（从 1 开始）　默认：`1`
- 用途：没录屏时模拟浏览器里搜索、点击、出结果　例句：「打开网页，搜「OneDraft」，第一条就是。」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/browser-demo/examples/search.json`

### budget-jars（预算分配罐）
- `title`：短标题　默认：`每周五小时怎么分`
- `budget`：总量　默认：`5`
- `unit`：统一单位　默认：`小时`
- `allocations`：2–4 个用途，每项 label、amount　默认：`[{"label": "精读", "amount": 3}, {"label": "听力", "amount": 1}, {"label": "复盘", "amount": 0.5}]`
- 用途：将同一个预算拆给 2–4 个用途，用罐内填充、量值与剩余共同说明分配。适合预算、时间和资源配置；各项使用同一单位　例句：「这周总共能腾出五小时，阅读三小时，听力一小时，还留半小时机动。」（意图：数据趋势 / 占比 / 排名 / 规模、一个关键数字）
- 示例：`motion/templates/budget-jars/examples/demo.json`

### cache-reuse（缓存命中与淘汰）
- `title`：短标题，建议 14 字以内　默认：`缓存满了，谁腾位置？`
- `capacity`：缓存容量，2–4 格　默认：`3`
- `initial`：初始内容，从最近使用到最久未用　默认：`["A", "B", "C"]`
- `requests`：1–3 次读取请求，按发生顺序填写　默认：`["B", "D"]`
- 用途：讲容量有限、重复读取命中，以及最近最少使用（LRU）的替换规则。给出初始缓存和 1–3 次请求，缓存内容按从最近到最久排列　例句：「B 刚用过所以留下，D 进来的时候，最久没被用过的 C 就腾出位置。」（意图：框架 / 层级 / 组成 / 原理、原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/cache-reuse/examples/demo.json`

### camera-journey（一镜到底）
- `scenes`：画面 JSON：[{kind: title|text|wave|steps|cards, text, sub?, items?}]　默认：`[{"kind": "title", "text": "AI 剪辑"}, {"kind": "wave", "text": "这段需要动效"}, {"kind": "cards", "text": "可以怎么动？", "items": ["文字弹入", "镜头推近", "图形生长"]}, {"kind": "st…`
- `hold`：每个画面停几秒　默认：`1.8`
- `thread`：红线串联：on / off　默认：`on`
- 用途：几张画面卡摆在大画布上，镜头沿红线一路推过去，一镜到底串起一整段　例句：「从选题、写稿、录制到剪辑，这一路我都交给了 AI。」（意图：转场 / 章节切换、流程 / 步骤 / 工作流）
- 示例：`motion/templates/camera-journey/examples/ai-edit.json`

### candle-volume（量价双层图）
- `title`：数据来源或示例标识　默认：`六期量价变化 · 示例`
- `bars`：2–10 期，label、open、high、low、close、volume，按时间顺序　默认：`[{"label": "T1", "open": 10, "high": 13, "low": 9, "close": 12, "volume": 30}, {"label": "T2", "open": 12, "high": 13, "low": 9, "close": 10, "volume": 24}, …`
- 用途：用开高低收四个值画每期蜡烛线，下层成交量逐期同步出现。仅用于明确提供完整数据的复盘，红涨绿跌　例句：「这组示例里，最后一期收盘价上升，成交量也超过了前五期。」（意图：数据趋势 / 占比 / 排名 / 规模、新闻 / 资讯 / 发布）
- 示例：`motion/templates/candle-volume/examples/demo.json`

### caption-news（字幕新闻）
- `kicker`：左上角标签　默认：`一分钟新闻`
- `lines`：大字句子 JSON：["…"] 2–5 句，数字会自动高亮　默认：`["美国一年死掉 130 万箱蜜蜂", "蜂箱总数却涨了 6%", "因为养蜂人每年都在补"]`
- `source`：来源（可空）　默认：`来源：美国农业部`
- 用途：静音也能看懂的大字新闻，适合信息密集的资讯句　例句：「Claude 新版本：长文更稳，价格不变。」（意图：新闻 / 资讯 / 发布）
- 示例：`motion/templates/caption-news/examples/bees.json`

### case-file（复古案卷）
- `subject`：档案对象　默认：`拖延症`
- `photo`：照片位置放的 emoji / 字　默认：`🛋`
- `fields`：字段 JSON：[{k, v}] 2–5 条　默认：`[{"k": "作案时间", "v": "每天晚上 9 点后"}, {"k": "作案手法", "v": "「先刷一会儿手机」"}, {"k": "受害者", "v": "三个没剪完的视频"}]`
- `verdict`：结案章　默认：`已结案`
- 用途：把一个人 / 工具 / 案例当成案卷建档，最后盖章定性　例句：「这个爆款我拆了一遍：标题、开头、结构，全在这儿。」（意图：证据 / 辟谣 / 核对 / 揭秘、回顾总结）
- 示例：`motion/templates/case-file/examples/procras.json`

### chalk-board（粉笔板书）
- `title`：板书标题　默认：`提示词三要素`
- `lines`：板书内容 JSON：["…"] 2–5 行　默认：`["① 你是谁（角色）", "② 要做什么（任务）", "③ 做成什么样（格式）"]`
- `circle`：要圈出来的那一行（从 1 数，可空）　默认：`3`
- `note`：右下角小字（可空）　默认：`考试要考 ✓`
- 用途：像老师上课在黑板上写要点、圈重点　例句：「记住一个公式：好选题 = 具体的人 + 具体的痛。」（意图：定义 / 讲一个概念、回顾总结）
- 示例：`motion/templates/chalk-board/examples/prompt.json`

### chapter-bar（章节条）
- `chapters`：章节 JSON　默认：`["开场 · 3 个问题", "剪藏插件", "Anywhere", "推荐 Bot", "记忆管家", "收尾"]`
- `current`：当前章节（从 1 开始）　默认：`2`
- 隐藏开关：`durations`, `mode`（模板里支持但没列说明，比如 `reveal: "skeleton"` = 先占位再填）
- 用途：章节切换条（工作台按 chapter 自动加，一般不用手写）　例句：「第二部分：怎么写导演稿。」（意图：转场 / 章节切换）
- 示例：`motion/templates/chapter-bar/examples/chapters-paper.json`, `motion/templates/chapter-bar/examples/progress-short.json`, `motion/templates/chapter-bar/examples/progress.json`

### chat-thread（聊天对话）
- `title`：标题（可空）　默认：`在群里 @ 一下，Bot 就开工`
- `app`：聊天窗口名　默认：`AI 工作群（3）`
- `messages`：消息 JSON：[{from: me|other|bot, name?, text}]　默认：`[{"from": "other", "name": "小王", "text": "周报谁来写？😭"}, {"from": "me", "text": "@Grok Bot 把本周会议记录整理成周报"}, {"from": "bot", "name": "Grok Bot", "text": "收到！读取 12 …`
- 用途：群聊 / 私聊 / 和 AI 对话的过程，一条条气泡出现　例句：「我在群里 @ 了一下 Bot，它两秒就回了。」（意图：演示操作（没有录屏时）、讲故事 / 场景 / 人物）
- 示例：`motion/templates/chat-thread/examples/bot-group.json`

### city-symphony（节拍网格）
- `title`：标题（可空）　默认：`一个博主的一天`
- `cells`：格子里的词 JSON：["…"] 6–16 个　默认：`["选题", "查资料", "写稿", "改稿", "录口播", "补录", "剪辑", "字幕", "封面", "标题", "发布", "回评论"]`
- `beat`：每格间隔秒数　默认：`0.25`
- `then`：左边（以前）JSON：{label, value}　默认：`{"label": "以前", "value": "6 小时"}`
- `now`：右边（现在）JSON：{label, value}　默认：`{"label": "用了 Bot", "value": "40 分钟"}`
- 用途：很多小事踩着节拍堆起来（一天的节奏、一年的打卡）　例句：「365 天，每一格都是一条视频。」（意图：时间线 / 历程、节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/city-symphony/examples/day.json`

### collage-card（拼贴字幕卡）
- `kicker`：左上小标签（英文 / 编号，可空）　默认：`AI · EDITORIAL CUT`
- `headline`：大字（用【】把重点词标红）　默认：`全由【AI】完成`
- `sub`：下面一行小字（可空）　默认：``
- `sticker`：角上的贴纸 emoji（可空）　默认：`✨`
- `pos`：位置：top（上方）/ mid（中间）/ low（下方）　默认：`top`
- 用途：叠在口播 / 录屏上的米白纸片字幕卡（bg 用 green）：钩子、关键结论、本段要点，重点词用【】标红　例句：「现在看到的口播和动效包装，全部都是 AI 做的。」（意图：叠在录屏 / 实拍上、开场钩子 / 片名、金句 / 观点 / 结论）
- 示例：`motion/templates/collage-card/examples/ai.json`, `motion/templates/collage-card/examples/two.json`

### collage-title（剪报字母）
- `text`：主标题（字母或汉字，建议 2–8 个）　默认：`STYLE`
- `sub`：副标题（贴在胶带纸条上，可空）　默认：`OOTD`
- `notes`：手写圈注 JSON：["…"]（可空，最多 2 个）　默认：`["定格动效"]`
- 用途：每个字一块不同颜色、不同字体的剪报纸片，歪着贴上（纯大字版；要圈注和便签用 ransom-title）　例句：「STYLE。」（意图：开场钩子 / 片名、金句 / 观点 / 结论）
- 示例：`motion/templates/collage-title/examples/chinese.json`, `motion/templates/collage-title/examples/style.json`

### color-wipe（色块转场）
- `text`：大字　默认：`Codex + Remotion`
- `sub`：下方小字（可空）　默认：``
- `color`：色块颜色（可空，默认风格包强调色）　默认：``
- `hold`：停留秒数　默认：`1.0`
- 用途：整屏色块扫过 + 一句大字，强转场或强调　例句：「但是，问题来了。」（意图：转场 / 章节切换、叠在录屏 / 实拍上）
- 示例：`motion/templates/color-wipe/examples/codex-remotion.json`, `motion/templates/color-wipe/examples/new-section.json`

### comic-panels（漫画分格）
- `panels`：分格 JSON：[{icon, text, caption?}]，2–4 格；text 是对白　默认：`[{"icon": "😩", "text": "又要写周报了……", "caption": "周五下午 5 点"}, {"icon": "🤖", "text": "交给我，30 秒。"}, {"icon": "😎", "text": "这就下班！", "caption": "5 点 01 分"}]`
- `boom`：最后一格的拟声字（可空）　默认：`搞定!`
- 用途：一个小场景拆成几格漫画讲　例句：「老板说要做视频，我打开剪映，然后盯着屏幕发呆了一小时。」（意图：讲故事 / 场景 / 人物、痛点 / 焦虑场景）
- 示例：`motion/templates/comic-panels/examples/weekly-report.json`

### compare-card（对比）
- `title`：标题　默认：`Claude vs ChatGPT：写长文选谁？`
- `mode`：vs 两方对比 / wrong_right 错误 vs 正确　默认：`vs`
- `left`：左边（竖版为上方）JSON：{name, points[]}　默认：`{"name":"Claude","points":["长文逻辑更稳","文风自然","上下文更长"]}`
- `right`：右边（竖版为下方）JSON：{name, points[]}　默认：`{"name":"ChatGPT","points":["联网搜索方便","插件生态多","出图一体"]}`
- `winner`：红笔圈出胜者：left / right / 空　默认：`left`
- `verdict`：结论（可空）　默认：`写长文：Claude 胜`
- 隐藏开关：`reveal`（模板里支持但没列说明，比如 `reveal: "skeleton"` = 先占位再填）
- 用途：两个东西左右各列几条优缺点　例句：「写长文选 Claude 还是 ChatGPT？我各列三条。」（意图：二选一对比 / 前后变化）
- 示例：`motion/templates/compare-card/examples/claude-vs-gpt.json`, `motion/templates/compare-card/examples/prompt-wrong-right.json`

### context-meter（上下文容量与超限）
- `title`：短标题　默认：`哪份文件挤满了上下文？`
- `capacity`：可用上限，正数　默认：`8000`
- `unit`：单位　默认：`tokens`
- `parts`：2–4 项，每项 label 和 size　默认：`[{"label": "原文", "size": 4000}, {"label": "批注", "size": 2000}, {"label": "历史对话", "size": 3000}]`
- 用途：逐个加入文档并标出超过容量的部分。使用同一单位的实际数值，适合解释上下文限制、磁盘或配额不足　例句：「前两份材料已经占了六千，第三份加进去就超出一千。」（意图：痛点 / 焦虑场景、一个关键数字）
- 示例：`motion/templates/context-meter/examples/demo.json`

### cost-lifetime（长期使用成本对算）
- `title`：标题　默认：`月付和买断，怎么算？`
- `months`：月数，1–120　默认：`18`
- `unit`：金额单位　默认：`元`
- `plans`：两项，name 名称、initial 一次投入、monthly 月费、resale 回收额，均非负　默认：`[{"name": "按月订阅", "initial": 0, "monthly": 20, "resale": 0}, {"name": "一次买断", "initial": 240, "monthly": 0, "resale": 0}]`
- 用途：并排拆出一次投入、持续月费和期末回收，算出同一时长下两种方案的净成本。适合订阅与买断比较，统一金额单位　例句：「月付二十和买断两百四，算到第十八个月，两者差了一百二十。」（意图：多方案比较 / 选型 / 优先级、二选一对比 / 前后变化）
- 示例：`motion/templates/cost-lifetime/examples/demo.json`

### countdown（倒计时分屏）
- `title`：标题（可空）　默认：`发布前最后 9 秒`
- `panels`：每秒打开的一格 JSON：["…"] 3–9 个　默认：`["文案写好", "口播录完", "版式渲染", "字幕校对", "封面做好", "标题定稿", "音乐对齐", "导出草稿", "检查一遍"]`
- `final`：归零时的大字　默认：`发布！`
- 用途：时间紧迫、倒计时、限时　例句：「你只有 3 秒抓住观众。」（意图：痛点 / 焦虑场景、开场钩子 / 片名）
- 示例：`motion/templates/countdown/examples/launch.json`

### crayon-page（蜡笔绘本页）
- `lines`：故事 JSON：["…"] 1–3 行　默认：`["小花每天都想做一条视频，", "可是每次都剪到半夜。", "有一天，她找到了一个好帮手。"]`
- 用途：温暖的小故事、童年回忆、简单的愿景　例句：「我想要的生活很简单：一间小房子，每天写点东西。」（意图：讲故事 / 场景 / 人物）
- 示例：`motion/templates/crayon-page/examples/helper.json`

### critical-path（并行任务甘特图）
- `title`：短标题　默认：`哪一步决定交付时间`
- `tasks`：每项 label、start、end、critical（关键任务填 true），同一时间单位　默认：`[{"label": "写稿", "start": 0, "end": 1, "critical": true}, {"label": "字幕校对", "start": 1, "end": 4, "critical": true}, {"label": "封面出稿", "start": 1, "end": 3},…`
- `unit`：工期单位　默认：`天`
- 用途：在共同工期轴上排列 2–5 个任务，标出并行、重叠和已经确认的关键任务。适合安排交付与解释延期原因　例句：「字幕校对和封面出稿可以并行，最终交付要等字幕校对完成。」（意图：流程 / 步骤 / 工作流、时间线 / 历程）
- 示例：`motion/templates/critical-path/examples/demo.json`

### cutaway（剖开看内部）
- `title`：标题（可空）　默认：`一个好提示词，里面是什么`
- `object`：外壳上的名字　默认：`一条提示词`
- `parts`：里面的零件 JSON：[{label, desc?}] 2–6 个　默认：`[{"label": "角色", "desc": "你是谁"}, {"label": "目标", "desc": "要做成什么"}, {"label": "素材", "desc": "给它什么"}, {"label": "约束", "desc": "不能怎样"}, {"label": "格式", "desc": …`
- `hl`：要强调的零件（填 label，可空）　默认：`素材`
- 用途：把一个东西剖开，看里面有哪些零件　例句：「一条好视频剖开来看，其实就四个零件。」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/cutaway/examples/prompt.json`

### cycle（循环图）
- `title`：标题　默认：`我的内容飞轮`
- `steps`：环节 JSON：["…"] 3–6 个，顺时针　默认：`["选题", "写稿", "录制", "剪辑发布", "看数据复盘"]`
- `center`：中间的字（可空）　默认：`每周转一圈`
- `loops`：高亮转几圈（1–2）　默认：`1`
- `note`：底部一句（可空）　默认：``
- 隐藏开关：`mode`（模板里支持但没列说明，比如 `reveal: "skeleton"` = 先占位再填）
- 用途：闭环 / 飞轮 / 循环往复的几个环节　例句：「写、发、看数据、改，这个循环转起来就停不下来。」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/cycle/examples/flywheel.json`, `motion/templates/cycle/examples/orbit-paper.json`, `motion/templates/cycle/examples/orbit.json`

### data-bar（数据）
- `title`：标题　默认：`Apex Dashboard 下载量`
- `mode`：bars 条形图 / big 关键数字　默认：`bars`
- `bars`：条形 JSON：[{label, value}]，2–6 条　默认：`[{"label": "3 月", "value": 8}, {"label": "6 月", "value": 21}, {"label": "9 月", "value": 45}, {"label": "11 月", "value": 68}]`
- `unit`：单位　默认：`K`
- `highlight`：高亮第几条（0 = 最大值）　默认：`0`
- `big`：关键数字（big 模式）　默认：`68K+`
- `caption`：数字下的说明（big 模式）　默认：`累计下载，仍在增长`
- 用途：几项数据横向比大小　例句：「三个平台的完播率：小红书 42%，抖音 31%，B 站 58%。」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/data-bar/examples/apex-big.json`, `motion/templates/data-bar/examples/apex-downloads.json`

### data-blocks（方块堆数据）
- `title`：标题　默认：`两种做法，谁先赢`
- `labels`：横轴 JSON：["…"] 3–8 个　默认：`["1月", "2月", "3月", "4月", "5月", "6月"]`
- `a`：第一组 JSON：{name, values: [...]}　默认：`{"name": "手动剪", "values": [4, 4, 5, 5, 5, 6]}`
- `b`：第二组 JSON：{name, values: [...]}　默认：`{"name": "用工作台", "values": [1, 2, 4, 6, 9, 12]}`
- `cross`：反超那一格的标注（可空）　默认：`4 月反超`
- 用途：两组数据一年年堆高，看谁反超　例句：「第三年，视频收入第一次超过了图文。」（意图：数据趋势 / 占比 / 排名 / 规模、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/data-blocks/examples/vs.json`

### data-story（折线趋势）
- `title`：标题　默认：`Apex Dashboard 下载量`
- `points`：数据 JSON：[{x, y}]，4–12 个　默认：`[{"x": "1月", "y": 3}, {"x": "3月", "y": 8}, {"x": "5月", "y": 15}, {"x": "7月", "y": 26}, {"x": "9月", "y": 41}, {"x": "11月", "y": 68}]`
- `unit`：单位（显示在最后一个点）　默认：`K`
- `notes`：标注 JSON：[{at: 第几个点(从1数), text}]　默认：`[{"at": 3, "text": "上了插件市场首页"}, {"at": 6, "text": "出了视频教程"}]`
- 用途：一条折线讲涨跌，标出拐点　例句：「粉丝在第三个月突然涨起来，就是因为这条视频。」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/data-story/examples/apex-growth.json`

### data-stripes（色条数据）
- `title`：标题　默认：`我这一年每周的发布数`
- `values`：数据 JSON：[数字…] 8–60 个　默认：`[1, 0, 2, 1, 1, 2, 3, 2, 1, 3, 4, 3, 2, 4, 5, 4, 3, 5, 6, 5, 7, 6, 5, 8, 7, 9, 8, 10, 9, 12]`
- `labels`：两端标签 JSON：[左, 右]（可空）　默认：`["1 月", "12 月"]`
- `notes`：标注 JSON：[{at: 第几根（从 0 开始）, text}] 0–3 条　默认：`[{"at": 13, "text": "开始用 Bot"}, {"at": 29, "text": "一周 12 条"}]`
- 用途：一长串数据（每天 / 每月）用色条深浅讲故事　例句：「这是我一整年的更新记录，颜色越深更得越多。」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/data-stripes/examples/weekly.json`

### deal-agenda（洗牌发章节）
- `title`：短标题　默认：`听力卡在哪一步？`
- `topics`：2–4 个短词，每个最多 5 字　默认：`["词汇", "连读", "语速"]`
- `focus`：重点是第几张，从 1 数起　默认：`2`
- 用途：把要讲的议题从一副牌中依次发出，再突出当前一张。适合预告多个问题或抽题讲解　例句：「三个常见的听力难点，今天先抽出第二个，连读。」（意图：预告本期内容、列清单 / 盘点几个）
- 示例：`motion/templates/deal-agenda/examples/demo.json`

### definition-card（定义）
- `term`：术语　默认：`Agent`
- `alias`：英文 / 别名（可空）　默认：`智能体`
- `definition`：一句话定义　默认：`能自己拆解任务、调用工具、一步步把事做完的 AI`
- `marks`：重点词　默认：`["拆解任务", "调用工具"]`
- `example`：举个例子（可空）　默认：`你说「订明天去上海的票」，它会自己查车次、比价、下单`
- `label`：小标签　默认：`概念`
- 用途：给一个词下定义，最标准的概念卡　例句：「Agent，说白了就是能自己动手干活的 AI。」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/definition-card/examples/agent.json`

### delay-caliper（双轨延迟校准）
- `title`：标题　默认：`字幕慢了多少？`
- `reference`：基准轨　默认：`声音`
- `target`：待校准轨　默认：`字幕`
- `delay`：有符号毫秒，正数表示晚，范围 ±5000　默认：`200`
- 用途：两条毫秒刻度上的脉冲先错开再对齐，标出偏移方向和补偿量。适合解释字幕提前、声音滞后或设备反馈延迟　例句：「字幕比声音晚了两百毫秒，整轨向前移两百毫秒就对齐了。」（意图：时间线 / 历程、原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/delay-caliper/examples/demo.json`

### desktop-flythrough（应用间穿梭）
- `title`：标题（可空）　默认：`一条笔记，自己走完全程`
- `apps`：应用卡片 JSON：[{name, icon, note?}] 3–6 个，按经过顺序　默认：`[{"name": "微信", "icon": "💬", "note": "收到一段话"}, {"name": "Obsidian", "icon": "📝", "note": "存成笔记"}, {"name": "Claude", "icon": "✳️", "note": "改写成文案"}, {"name":…`
- `item`：被传来传去的东西　默认：`📄 灵感`
- 用途：一份东西在几个 App 之间流转（Obsidian→剪映→发布）　例句：「笔记写完，自动进剪映，剪好直接发出去。」（意图：演示操作（没有录屏时）、流程 / 步骤 / 工作流）
- 示例：`motion/templates/desktop-flythrough/examples/note.json`

### detective-board（线索板）
- `title`：标题　默认：`为什么你的 Bot 总跑偏？`
- `center`：中心结论　默认：`顺序错了`
- `clues`：线索 JSON：[{text}]，3–6 条　默认：`[{"text": "一上来就设定时任务"}, {"text": "没先跑通一次"}, {"text": "技能没教会"}, {"text": "记忆没打开"}]`
- 用途：几条线索用红线连起来，推出一个结论　例句：「播放量低、完播率低、点赞也低，线索都指向一个地方：开头。」（意图：原因分析 / 推导 / 拆问题、证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/detective-board/examples/bot-off-track.json`

### dither-print（点阵逐行打印）
- `text`：月球图下方印的一行字（可空，短）　默认：`LUNA 9 · 月面`
- `caption`：下面一句（可空）　默认：`1966 年，第一张月面近照就是这么传回来的`
- `header`：顶部纸条字（可空）　默认：`FAX · 收到 1 页`
- 用途：讲历史、老照片、第一次传回来的画面　例句：「1966 年，第一张月球近照就是这样一行行传回地球的。」（意图：讲故事 / 场景 / 人物）
- 示例：`motion/templates/dither-print/examples/moon.json`

### dot-bridge（圆点接力转场）
- `previous`：上段关键词，8 字内　默认：`怎么选书`
- `next`：下段关键词，8 字内　默认：`怎么读完`
- 用途：用一个圆点扩散成点阵，再收进下一段标题。适合两个短概念之间的节奏切换　例句：「说完怎么选书，再说怎么读。」（意图：转场 / 章节切换、节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/dot-bridge/examples/demo.json`

### double-exposure（双重曝光）
- `words`：剪影里依次浮现的词 JSON：["…"] 2–4 个　默认：`["山", "海", "城市", "下一个作品"]`
- `caption`：最后一句（可空）　默认：`你看过的，都会变成你做的`
- 用途：讲人和经历、灵感来源，偏抒情　例句：「你看过的每一部作品，最后都会变成你做出来的样子。」（意图：金句 / 观点 / 结论、讲故事 / 场景 / 人物）
- 示例：`motion/templates/double-exposure/examples/seen.json`

### dual-stat（双数字）
- `items`：数字 JSON：[{icon, value, suffix?, label}]（1–3 个；icon 写 1–2 个字或 emoji）　默认：`[{"icon": "✳", "value": "2400", "suffix": "次", "label": "工具调用"}, {"icon": "▶", "value": "500", "suffix": "+次", "label": "脚本运行"}]`
- `side`：位置：right / center / left　默认：`right`
- `hold`：全部出完后停几秒　默认：`2.5`
- 用途：两三个图标 + 大数字滚动 + 黄色标签，并排讲几个关键数字（可 bg green 叠在口播上）　例句：「以前自己剪要 10 小时，现在 3 小时，额外花费 0 元。」（意图：一个关键数字、二选一对比 / 前后变化）
- 示例：`motion/templates/dual-stat/examples/claude-calls.json`, `motion/templates/dual-stat/examples/paper3.json`

### editing-tracks（剪辑多轨对齐）
- `title`：短标题　默认：`同一个入点，三条轨道`
- `seconds`：可见区间总秒数　默认：`10`
- `tracks`：每轨 label 和 clips 数组。clips 中填 label、start、end（秒）　默认：`[{"label": "口播", "clips": [{"label": "问题", "start": 0, "end": 3.8}, {"label": "解释", "start": 3.8, "end": 10}]}, {"label": "字幕", "clips": [{"label": "关键词", "s…`
- `note`：可选说明　默认：`示意：播放头扫过后，画面从出镜切到录屏。`
- 用途：用示意时间轴讲口播、字幕和画面片段的入点。播放头沿统一时间尺扫过 2–4 条轨；适合复盘剪辑决策　例句：「这一刻先落字幕，再从下一拍切到录屏。」（意图：演示操作（没有录屏时）、叠在录屏 / 实拍上）
- 示例：`motion/templates/editing-tracks/examples/demo.json`

### evidence-focus（数据提取卡）
- `title`：标题　默认：`三轮练习，各用了多久`
- `unit`：单位　默认：`分钟`
- `items`：条目 JSON，[{text, value 数值, sub?}]，1–7 条　默认：`[{"text": "第一次", "value": 18, "sub": "先通读，再逐个查词。"}, {"text": "第二次", "value": 12, "sub": "只查影响理解的词。"}, {"text": "第三次", "value": 10, "sub": "复读时先回忆语境。"}]`
- 用途：先展示可核实的数据，再提取一行给出判断。　例句：「对照三次练习，第二次改进最明显。」（意图：证据 / 辟谣 / 核对 / 揭秘、数据趋势 / 占比 / 排名 / 规模、多方案比较 / 选型 / 优先级、二选一对比 / 前后变化）
- 示例：`motion/templates/evidence-focus/examples/demo.json`

### evidence-timeline（多源证据）
- `title`：标题（可空）　默认：`这条爆款，到底是怎么火的`
- `events`：证据 JSON：[{time, source, text}] 3–6 条，source 写来源类型　默认：`[{"time": "周一 20:00", "source": "截图", "text": "发布，播放 300"}, {"time": "周二 09:00", "source": "后台数据", "text": "完播率 62%"}, {"time": "周二 12:00", "source": "评论", "…`
- `focus`：所有证据指向的那一条（从 1 数）　默认：`3`
- `conclusion`：结论　默认：`转折点：评论区有人要模板`
- 用途：多个来源按时间排开，指向同一个结论　例句：「官方公告、用户截图、媒体报道，时间线全对上了。」（意图：证据 / 辟谣 / 核对 / 揭秘、时间线 / 历程）
- 示例：`motion/templates/evidence-timeline/examples/viral.json`

### exploded（拆解图）
- `title`：标题　默认：`一个 AI Agent 由什么组成`
- `center`：中心 JSON：{name, sub?}　默认：`{"name": "Agent", "sub": "智能体"}`
- `parts`：部件 JSON：[{name, sub?}]，3–6 个　默认：`[{"name": "大模型", "sub": "大脑"}, {"name": "工具", "sub": "手脚"}, {"name": "记忆", "sub": "笔记本"}, {"name": "规划", "sub": "待办清单"}]`
- 用途：把一个整体炸开成几块，标出每块名字　例句：「一个好提示词拆开是五块：角色、任务、背景、格式、例子。」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/exploded/examples/agent-parts.json`

### file-gather（卡片归档入夹）
- `title`：短标题　默认：`把这次精读收好`
- `items`：2–4 张卡，每项 6 字内　默认：`["原文", "批注", "录音"]`
- `folder`：目标文件夹　默认：`本周精读`
- 用途：将几张分散的卡片收纳进同一文件夹。适合讲收藏归类、资料沉淀或完成整理的动作　例句：「把例句、批注和录音放在同一个文件夹里，下次直接从原文回看。」（意图：回顾总结、演示操作（没有录屏时））
- 示例：`motion/templates/file-gather/examples/demo.json`

### firefly-text（萤火聚字）
- `text`：聚成的字（短，1–6 个字）　默认：`10 万+`
- `caption`：下面一句（可空）　默认：`一个个小动作，聚成一次爆发`
- 用途：光点聚成一个词或数字，适合安静的强调　例句：「最后留下来的，只有两个字：坚持。」（意图：金句 / 观点 / 结论、一个关键数字）
- 示例：`motion/templates/firefly-text/examples/burst.json`

### fishbone（鱼骨图）
- `title`：标题（可空）　默认：`AI 写的稿子为什么不像人话`
- `problem`：鱼头：问题　默认：`不像人话`
- `causes`：鱼刺 JSON：[{label, items?: ["…"]}]，2–6 根　默认：`[{"label": "提示词", "items": ["没给例子"]}, {"label": "素材", "items": ["只给了主题"]}, {"label": "语气", "items": ["没说给谁看"]}, {"label": "流程", "items": ["一次生成不改"]}]`
- `note`：底部一句（可空）　默认：``
- 用途：一个问题有好几类原因　例句：「视频没流量，原因无非这四类。」（意图：原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/fishbone/examples/ai-tone.json`

### flight-ticket（中转行程票）
- `title`：短标题　默认：`第一次一个人转机`
- `stops`：2–3 站，每项 city、code 和 time（当地时间）　默认：`[{"city": "上海", "code": "PVG", "time": "09:10"}, {"city": "新加坡", "code": "SIN", "time": "14:50"}, {"city": "悉尼", "code": "SYD", "time": "次日 06:20"}]`
- `note`：行程说明　默认：`示例行程 · 各站均为当地时间`
- 用途：用登机牌串起出发地、可选中转地和目的地。适合讲一次出行的时间、路线或中途停留　例句：「那次我从上海出发，先到新加坡，中转后再去悉尼。」（意图：讲故事 / 场景 / 人物、时间线 / 历程）
- 示例：`motion/templates/flight-ticket/examples/demo.json`

### flow-field（流线汇聚）
- `title`：标题（可空）　默认：`流量都流去哪了`
- `from`：起点说明　默认：`所有刷到的人`
- `to`：终点说明　默认：`你的主页`
- `caption`：收成一条之后的一句（可空）　默认：`只有顺着这条路，才会留下`
- 用途：很多分散的东西最后汇成一股（注意力、流量、资金）　例句：「所有的流量，最后都流向了同一个地方。」（意图：原因分析 / 推导 / 拆问题、数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/flow-field/examples/traffic.json`

### focus-garden（专注时段种植园）
- `title`：短标题　默认：`今天认真读了多久？`
- `goal`：计划轮数，1–6　默认：`4`
- `done`：完成轮数，不超过计划　默认：`3`
- `minutes`：每轮分钟数，1–180　默认：`25`
- 用途：每完成一段专注时间长出一株苗，空盆保留未完成的时段。适合展示当日进度和已投入的分钟数　例句：「今天计划读四轮，完成三轮，已经专注了七十五分钟。」（意图：成长 / 升级 / 进度 / 坚持、回顾总结）
- 示例：`motion/templates/focus-garden/examples/demo.json`

### focus-shift（前中后景拉焦）
- `title`：短标题　默认：`把焦点从前景拉到后景`
- `planes`：三个景深层，由近到远　默认：`["书页", "台灯", "窗边的人"]`
- `fromPlane`：起始对焦层，1–3　默认：`1`
- `toPlane`：目标对焦层，1–3　默认：`3`
- `note`：可选图注　默认：`固定构图，只改变焦点。`
- 用途：保持镜头构图，用清晰度与大小区分前、中、后景，再把清晰区域移到目标景深层。适合拍摄教学和分镜说明　例句：「先看手里的书，再把焦点拉到后景的人。」（意图：定义 / 讲一个概念、演示操作（没有录屏时））
- 示例：`motion/templates/focus-shift/examples/demo.json`

### frame-break（冲出画框）
- `kicker`：小字（可空）　默认：`第 3 期`
- `title`：海报标题　默认：`别再手动整理了`
- `hero`：冲出来的东西（emoji 或 1–3 个字）　默认：`🤖`
- `sub`：冲出后的一句（可空）　默认：`让 Bot 替你干`
- 用途：海报里的东西冲出画框，强钩子开场　例句：「这个工具，真的不讲武德。」（意图：开场钩子 / 片名）
- 示例：`motion/templates/frame-break/examples/bot.json`

### frame-question（取景框问题）
- `lines`：铺垫行 JSON：["第一行", "第二行"]（可空）　默认：`["Claude：门槛最高", "风险也最高"]`
- `question`：问题（强调色）　默认：`为什么学长还要用它？`
- `side`：位置：right / center / left　默认：`right`
- `hold`：全部出完后停几秒　默认：`2.5`
- 用途：四角括号框住两行铺垫 + 一行黄色问题，抛问题式开场　例句：「你有没有想过，剪一条视频到底要多久？」（意图：开场钩子 / 片名、痛点 / 焦虑场景）
- 示例：`motion/templates/frame-question/examples/paper.json`, `motion/templates/frame-question/examples/why-claude.json`

### framework（框架图）
- `title`：标题　默认：`PARA：四个文件夹管好所有笔记`
- `mode`：pyramid 金字塔 / quadrant 四象限 / cycle 循环　默认：`quadrant`
- `items`：条目 JSON：[{text, sub?}]；金字塔从上到下 3–5 层；四象限按 右上、左上、左下、右下；循环 3–6 个　默认：`[{"text": "Projects", "sub": "有截止日期的项目"}, {"text": "Areas", "sub": "长期负责的领域"}, {"text": "Resources", "sub": "感兴趣的资料"}, {"text": "Archives", "sub": "已完成 / 不再活…`
- `axes`：四象限坐标轴 JSON：{x:[左,右], y:[下,上]}（可空）　默认：`{}`
- `highlight`：红笔圈出第几个（0 = 不圈）　默认：`1`
- 用途：讲一个方法论框架的几个部分（PARA、5W1H）　例句：「PARA 就四个格子：项目、领域、资源、归档。」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/framework/examples/content-cycle.json`, `motion/templates/framework/examples/learning-pyramid.json`, `motion/templates/framework/examples/para-quadrant.json`

### funnel（漏斗筛选）
- `title`：标题　默认：`Bot 一晚上帮你筛了多少人`
- `stages`：层 JSON：[{label, value}]，从上到下，2–5 层　默认：`[{"label": "找到线索", "value": "2000"}, {"label": "发出邮件", "value": "200"}, {"label": "收到回复", "value": "36"}, {"label": "约到通话", "value": "10"}]`
- `note`：底部一句（可空）　默认：`你睡觉的时候，它在干活`
- 用途：层层筛选、转化率　例句：「1000 个人看到，100 个点进来，最后 3 个下单。」（意图：数据趋势 / 占比 / 排名 / 规模、流程 / 步骤 / 工作流）
- 示例：`motion/templates/funnel/examples/leads.json`

### game-show（节奏综艺）
- `title`：标题（可空）　默认：`AI 这三年，踩着拍子来`
- `items`：依次登场 JSON：[{label, tag?}] 3–8 个　默认：`[{"label": "ChatGPT", "tag": "2022"}, {"label": "Claude", "tag": "2023"}, {"label": "Sora", "tag": "2024"}, {"label": "Agent", "tag": "2025"}, {"label": "你的 …`
- `grade`：成绩单大字　默认：`S`
- `result`：成绩单一句　默认：`全连击：你一个都没错过`
- `beat`：每拍秒数　默认：`0.6`
- 用途：综艺感的出场 + 成绩单，适合盘点比赛结果　例句：「五个 AI 同台比剪辑，成绩出来了。」（意图：节奏点 / 调侃 / 情绪起伏、预告本期内容）
- 示例：`motion/templates/game-show/examples/ai.json`

### gilded-initial（金箔首字）
- `title`：标题（可空）　默认：`关于专注`
- `letter`：大首字（一个字）　默认：`专`
- `text`：正文（会自动换行）　默认：`注不是不分心，而是分心之后，还能一次次回来。工具越多，越要守住这一件事。`
- 用途：很正式、有仪式感的一段话或原则　例句：「我给自己定的第一条原则：只写自己真用过的。」（意图：定义 / 讲一个概念、金句 / 观点 / 结论）
- 示例：`motion/templates/gilded-initial/examples/focus.json`

### glass-hero（玻璃产品展示）
- `name`：产品名　默认：`OneDraft`
- `tagline`：一句话（可空）　默认：`一句话，出一条剪映草稿`
- `features`：卖点 JSON：["…"] 2–6 个　默认：`["自动粗剪", "101 个版式", "一键包装", "推到剪映"]`
- 用途：隆重介绍一个产品 / 功能和它的几个卖点　例句：「OneDraft 1.0：一键成片、横竖都能出、草稿能改。」（意图：定义 / 讲一个概念、列清单 / 盘点几个）
- 示例：`motion/templates/glass-hero/examples/od.json`

### globe-route（球面航程估算）
- `title`：短标题　默认：`从北京到伦敦有多远？`
- `origin`：出发地，name、lat 纬度、lon 经度　默认：`{"name": "北京", "lat": 39.9, "lon": 116.4}`
- `destination`：目的地，name、lat 纬度、lon 经度　默认：`{"name": "伦敦", "lat": 51.51, "lon": -0.13}`
- 用途：在经纬球上连接两组坐标，估算两地大圆距离。适合旅行开场和地理科普，使用已知经纬度，不代表实际航路　例句：「从北京到伦敦，沿地球表面的最短距离大约有八千一百公里。」（意图：讲故事 / 场景 / 人物、一个关键数字）
- 示例：`motion/templates/globe-route/examples/demo.json`

### growth-race（固定增量与比例增长）
- `title`：短标题　默认：`每轮加 10，还是加 10%？`
- `start`：初始值，0–100000　默认：`100`
- `increment`：每轮固定增加，0–10000　默认：`10`
- `rate`：每轮增幅百分数，0–100　默认：`10`
- `rounds`：轮次 1–10　默认：`6`
- 用途：同一起点每轮加固定值或按固定比例增长，两行同步推进并给出末轮值。适合比较两种增长机制的累计差异　例句：「从一百开始，每轮多十个和每轮多百分之十，六轮以后差多少？」（意图：成长 / 升级 / 进度 / 坚持、数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/growth-race/examples/demo.json`

### guide-card（导流小卡）
- `label`：小标签　默认：`往期 · 第 3 期`
- `title`：标题　默认：`100 个 Bot 小镇`
- `corner`：位置：tl / tr / bl / br　默认：`tl`
- `hold`：停留秒数　默认：`3`
- 用途：引导关注、评论、领取资料的小卡　例句：「模板我放在评论区了，自己去领。」（意图：引导关注 / 导流 / 下期）
- 示例：`motion/templates/guide-card/examples/bot-town.json`

### hero-stat（大数字）
- `pre`：数字上面一行　默认：`用了一个月，我省下了`
- `number`：数字（只写数字）　默认：`1280`
- `unit`：单位　默认：`分钟`
- `sub`：下面一句（可空）　默认：`≈ 21 个小时，差不多三个工作日`
- `chip`：角标（可空）　默认：`↑ 每周 5 小时`
- 用途：一个大数字翻滚计数 + 单位 + 换算　例句：「用了一个月，我省下了 1280 分钟。」（意图：一个关键数字）
- 示例：`motion/templates/hero-stat/examples/saved.json`

### hud-lock（界面锁定扫描）
- `target`：锁定的目标　默认：`爆款标题`
- `readouts`：读数 JSON：[{k, v}] 2–5 条　默认：`[{"k": "字数", "v": "14 字"}, {"k": "数字", "v": "有 ✓"}, {"k": "反差", "v": "强"}, {"k": "预测点击率", "v": "8.7%"}]`
- 用途：锁定一个目标做分析，读数一条条打出来　例句：「我把这个爆款标题放进去分析了一下。」（意图：证据 / 辟谣 / 核对 / 揭秘、一个关键数字）
- 示例：`motion/templates/hud-lock/examples/title.json`

### impasto-strokes（厚涂笔触）
- `title`：标题　默认：`慢一点，做深一点`
- `sub`：副标题（可空）　默认：`2026 的内容计划`
- 用途：大气的标题、有分量的一句话　例句：「做内容，就是一场长跑。」（意图：开场钩子 / 片名、金句 / 观点 / 结论）
- 示例：`motion/templates/impasto-strokes/examples/plan.json`

### ink-bloom（水墨晕开）
- `text`：竖排的字（一句，8–16 字最佳）　默认：`慢慢来，比较快`
- `sub`：落款小字（可空）　默认：`作者 · 冬`
- `seal`：印章字（1–2 字）　默认：`随笔`
- 用途：中式、古意、哲理感的一句话　例句：「慢慢来，比较快。」（意图：金句 / 观点 / 结论、定义 / 讲一个概念）
- 示例：`motion/templates/ink-bloom/examples/slow.json`

### inline-revision（句内修订回放）
- `title`：短标题　默认：`这个搭配怎么改？`
- `prefix`：保留的句首，含空格　默认：`We need to `
- `old`：原词组，12 字内　默认：`make a`
- `replacement`：新词组，12 字内　默认：`do`
- `suffix`：保留的句尾，含空格　默认：` research.`
- `reason`：修改理由，30 字内　默认：`这里的 research 作不可数名词，用 do research。`
- 用途：在原句里划掉一个词组，再把修订嵌回原处。适合纠错、语气调整和文案精修，前后文照原句保留空格　例句：「把 make a research 中的 make a 换成 do，就有了 do research。」（意图：二选一对比 / 前后变化、演示操作（没有录屏时））
- 示例：`motion/templates/inline-revision/examples/demo.json`

### instruction-manual（说明书步骤）
- `title`：标题（可空）　默认：`装好你的第一个 Bot`
- `steps`：步骤 JSON：[{text, icon?}] 3–9 步　默认：`[{"text": "注册账号", "icon": "👤"}, {"text": "新建 Bot", "icon": "➕"}, {"text": "写一句话的任务", "icon": "✏️"}, {"text": "接上 Skill", "icon": "🧩"}, {"text": "设定时间", "icon…`
- `last`：最后一格（说明书里没有的那步，可空）　默认：`去睡觉`
- 用途：像说明书一样的编号步骤，最后一步说明书里没有（反转）　例句：「按教程一步步做都没问题，最后一步，教程里没写。」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/instruction-manual/examples/bot.json`

### iris-mode（相机光圈换章）
- `before`：前一章，10 字内　默认：`阅读全流程`
- `after`：下一章，10 字内　默认：`精读一句话`
- `mode`：取景模式，8 字内　默认：`特写`
- 用途：快门叶片闭合再打开，把上一节切换成下一节。适合从全景概述切入细节，只切换两段标题　例句：「刚才是全局流程，接下来放大看一句话。」（意图：转场 / 章节切换）
- 示例：`motion/templates/iris-mode/examples/demo.json`

### iso-crowd（等距小人场景）
- `title`：标题（可空）　默认：`一个人的公司，其实有 5 个岗位`
- `people`：小人 JSON：[{label, color?}] 2–8 个　默认：`[{"label": "选题"}, {"label": "编剧"}, {"label": "剪辑"}, {"label": "运营"}, {"label": "客服"}]`
- `center`：地板中间的字（可空）　默认：`全是你`
- 用途：讲一群人、一个团队、不同角色站位　例句：「一个人的公司，其实有五个 AI 同事。」（意图：讲故事 / 场景 / 人物、数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/iso-crowd/examples/opc.json`

### iso-journey（等距旅程）
- `title`：标题（可空）　默认：`一个选题的旅程`
- `steps`：站点 JSON：[{icon, label}] 3–7 站　默认：`[{"icon": "💡", "label": "冒出想法"}, {"icon": "🔍", "label": "找对标"}, {"icon": "✍️", "label": "写稿"}, {"icon": "🎙", "label": "录口播"}, {"icon": "🎬", "label": "剪辑"}, {…`
- `token`：走在路上的东西（emoji）　默认：`📦`
- 用途：一段旅程的几站，小东西一路走过去　例句：「一个选题从想法到发布，要经过这五站。」（意图：流程 / 步骤 / 工作流、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/iso-journey/examples/topic.json`

### isometric-stack（层级堆叠）
- `title`：标题　默认：`AI 应用的 4 层结构`
- `layers`：层 JSON：[{name, sub?}]，从下往上，3–5 层　默认：`[{"name": "算力", "sub": "GPU / 云"}, {"name": "大模型", "sub": "Claude、GPT"}, {"name": "工具与记忆", "sub": "MCP、知识库"}, {"name": "你的工作流", "sub": "Agent 帮你干活"}]`
- `highlight`：高亮哪一层（从下往上数，0 = 不高亮）　默认：`4`
- 用途：从底层到上层一层层叠起来　例句：「最底层是笔记，中间是 Skill，最上面才是成片。」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/isometric-stack/examples/ai-stack.json`

### key-chord-demo（快捷键操作）
- `title`：短标题　默认：`在编辑器打开命令菜单`
- `keys`：1–4 个同时按下的键名　默认：`["Cmd", "Shift", "K"]`
- `action`：按键后的结果　默认：`打开命令菜单`
- `hint`：可选的平台或上下文　默认：`示意快捷键 · macOS`
- 用途：用 1–4 枚键帽表示需要同时按下的组合键；按下后给出动作反馈。适合剪辑和写作软件快捷键说明　例句：「按住 Command 和 Shift，再按 K，就能打开快捷命令。」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/key-chord-demo/examples/demo.json`

### kinetic-quote（金句搭建）
- `lines`：垫底的句子 JSON：[..]，从下往上搭，2–5 句　默认：`["每天花 10 分钟", "把重复的事写成提示词", "再把提示词交给定时任务"]`
- `final`：最后站在上面的一句　默认：`你就有了一个不下班的同事`
- `keywords`：重点词 JSON：[..]（可空）　默认：`["定时任务", "不下班"]`
- 用途：一句话像砖块一样砌起来，适合有力量的观点　例句：「工具会过时，但搭系统的能力不会。」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/kinetic-quote/examples/coworker.json`

### kino-montage（构成主义蒙太奇）
- `lines`：斜条里的短句 JSON：["…"] 1–3 句　默认：`["帝国大厦", "是谁盖的？"]`
- `number`：砸下来的大数字　默认：`2,500`
- `unit`：数字单位 / 说明　默认：`人 / 每天`
- 用途：斜切色块 + 大数字砸下，宣言式开场　例句：「一年，365 条，一条没断。」（意图：开场钩子 / 片名、一个关键数字）
- 示例：`motion/templates/kino-montage/examples/empire.json`

### knowledge-links（知识关联图）
- `title`：短标题　默认：`把词组和场景连起来`
- `nodes`：3–5 个节点短名　默认：`["上文", "目标搭配", "例句", "发音", "使用场景"]`
- `links`：每项 [起点,终点]，节点序号从 1 开始　默认：`[[1, 2], [2, 3], [2, 4], [2, 5], [3, 5]]`
- `note`：可选图注　默认：`从不同入口都能找回这个搭配。`
- 用途：将 3–5 个概念画成多向关系网，可连回起点或跨节点连边。适合复盘知识关联和记忆结构；按实际关系连边　例句：「记例句能帮我们理解搭配，搭配又能和发音、语境一起记。」（意图：回顾总结、框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/knowledge-links/examples/demo.json`

### lesson-board（联动讲解页）
- `title`：标题　默认：`同一段采访，听三遍`
- `items`：条目 JSON，[{text, sub?}]，1–7 条　默认：`[{"text": "先盲听", "sub": "第一遍不看文字，听出谁在说话。"}, {"text": "对照原文", "sub": "标出没有听清的词，找一找连读的位置。"}, {"text": "独立复述", "sub": "合上原文，用自己的话讲一遍。"}]`
- 用途：目录移焦带动正文变化。叠加在录屏上时自动缩成步骤导航。　例句：「先看原文，再听一遍，最后自己复述。」（意图：流程 / 步骤 / 工作流、预告本期内容、列清单 / 盘点几个、演示操作（没有录屏时）、叠在录屏 / 实拍上）
- 示例：`motion/templates/lesson-board/examples/demo.json`

### lidar-survey（点云扫描）
- `title`：标题（可空）　默认：`一堆杂乱的笔记里，藏着什么`
- `layers`：被扫出来的结构 JSON：["…"] 2–5 层，从上到下　默认：`["灵感", "选题", "文案", "视频"]`
- `measure`：最后量出来的数字（可空）　默认：`4 层工作流`
- 用途：从一堆杂乱信息里扫出隐藏的结构　例句：「看似杂乱的 100 条爆款，扫一遍就看出规律了。」（意图：证据 / 辟谣 / 核对 / 揭秘、框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/lidar-survey/examples/notes.json`

### liquid-morph（液态变形）
- `words`：依次出现的词 JSON：["…"] 2–5 个　默认：`["想法", "文案", "画面", "作品"]`
- `hold`：每个词停几秒　默认：`1.0`
- 用途：几个关键词之间流动变形，讲「从 A 变成 B」　例句：「想法变成文字，文字变成视频。」（意图：转场 / 章节切换、定义 / 讲一个概念）
- 示例：`motion/templates/liquid-morph/examples/flow.json`

### living-screencast（小人演示操作）
- `window`：窗口标题　默认：`Claude`
- `steps`：操作 JSON：[{button, result}] 2–5 步，小人依次去点　默认：`[{"button": "打开 Plan 模式", "result": "先列计划，不急着动手"}, {"button": "确认计划", "result": "按步骤执行"}, {"button": "让它自检", "result": "发现一处 bug 并修好"}]`
- 用途：小人在界面里走来走去点按钮，代替枯燥录屏　例句：「你只要点这里，再点这里，就好了。」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/living-screencast/examples/plan.json`

### logic-tree（逻辑树）
- `title`：标题（可空）　默认：`视频没流量，问题出在哪`
- `root`：根节点　默认：`没流量`
- `branches`：分支 JSON：[{label, children?: ["…"]}]，2–4 个　默认：`[{"label": "没人点", "children": ["封面不抓人", "标题太平"]}, {"label": "点了就走", "children": ["开头没钩子", "节奏太慢"]}, {"label": "看完不转", "children": ["没有价值点"]}]`
- `hl`：要强调的叶子（可空，填文字）　默认：`开头没钩子`
- `note`：底部一句（可空）　默认：``
- 用途：一个问题往下拆成几个分支　例句：「涨粉慢，可以拆成三个问题来看。」（意图：原因分析 / 推导 / 拆问题、框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/logic-tree/examples/traffic.json`

### long-pan（长镜头横移）
- `title`：标题（可空）　默认：`从 0 到 1 万粉，一路上`
- `marks`：沿途的路标 JSON：["…"] 3–6 个　默认：`["第一条视频", "第一个爆款", "开始用工作台", "日更", "1 万粉"]`
- `from`：起始数字　默认：`0`
- `to`：最终数字　默认：`10,000`
- `unit`：单位　默认：`粉丝`
- 用途：一个长画卷横移过去，数字从少到多　例句：「从第一个用户到第一万个，走了两年。」（意图：时间线 / 历程、数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/long-pan/examples/fans.json`

### manga-moment（漫画分镜）
- `panels`：分格 JSON：[{text, sfx?}] 3–6 格，按顺序　默认：`[{"text": "凌晨两点，还在剪视频", "sfx": "哈——"}, {"text": "突然想起：工作台！", "sfx": "叮！"}, {"text": "拖进去，点一下", "sfx": "咔"}, {"text": "草稿已生成", "sfx": "嗖——"}]`
- `final`：最后一格大字（可空）　默认：`睡觉！`
- 用途：戏剧性的瞬间，拆成几格黑白漫画　例句：「那一刻我才发现：文件根本没保存。」（意图：讲故事 / 场景 / 人物、痛点 / 焦虑场景）
- 示例：`motion/templates/manga-moment/examples/night.json`

### map-explainer（层层放大）
- `levels`：层级 JSON：从大到小 ["…"] 2–5 层　默认：`["整个互联网", "短视频平台", "知识类博主", "AI 赛道", "你"]`
- `callout`：最后的关键数字 JSON：{label, value}　默认：`{"label": "每天新增的 AI 视频", "value": "3 万条"}`
- 用途：从全局一层层放大到一个点，最后给数字　例句：「全国 1000 万博主，知识区 50 万，做 AI 的只有 2 万。」（意图：一个关键数字、框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/map-explainer/examples/zoom.json`

### marker-words（马克笔大字）
- `words`：大词 JSON：["…"] 2–4 个，按顺序用箭头连　默认：`["输入", "思考", "输出"]`
- `hl`：要划荧光的词（从 1 数，可空）　默认：`2`
- `note`：底下一句（可空）　默认：`中间那步，才是你的价值`
- 用途：几个关键词用马克笔写在白纸上，箭头串起来　例句：「选题、结构、钩子，三个词记住就够了。」（意图：定义 / 讲一个概念、金句 / 观点 / 结论）
- 示例：`motion/templates/marker-words/examples/value.json`

### math-derive（公式推导）
- `title`：标题（可空）　默认：`为什么日更也没涨粉`
- `steps`：推导 JSON：[[左边, 右边], …] 2–5 行，左边可空　默认：`[["涨粉", "曝光 × 转化"], ["", "（发得多）×（没人想关注）"], ["", "很多 × 接近 0"], ["", "几乎为 0"]]`
- `hl`：要高亮的那一行（从 1 数，可空）　默认：`2`
- `result`：结论框（可空）　默认：`先解决「为什么关注你」`
- 用途：像推公式一样算一笔账　例句：「一条视频省 2 小时，一个月 30 条，就是 60 小时。」（意图：原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/math-derive/examples/fans.json`

### microgame（闯关快闪）
- `levels`：关卡指令 JSON：["…"] 3–6 关　默认：`["找到选题！", "写出钩子！", "剪掉废话！", "配上字幕！"]`
- `boss`：Boss 关　默认：`按时发布！`
- `win`：通关字　默认：`CLEAR!`
- 用途：一关一个指令、越来越快，适合快节奏连续小任务　例句：「选题、写稿、录音、剪辑、发布，五关一口气通关。」（意图：节奏点 / 调侃 / 情绪起伏、列清单 / 盘点几个）
- 示例：`motion/templates/microgame/examples/video.json`

### microscope-zoom（显微镜下）
- `levels`：放大的层级 JSON：[{label, mag}] 2–4 级　默认：`[{"label": "一条视频", "mag": "×1"}, {"label": "前 3 秒", "mag": "×10"}, {"label": "第一句话", "mag": "×100"}]`
- `finding`：最后的发现　默认：`决定 70% 的人走不走`
- 用途：放大看细节，一级级放大找到关键　例句：「放大到每一帧看，问题出在第三秒。」（意图：一个关键数字、证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/microscope-zoom/examples/hook.json`

### mood-forecast（天气预报）
- `title`：标题　默认：`学 AI 的心情天气预报`
- `days`：JSON：[{label, icon, temp, note?}]，3–5 天　默认：`[{"label": "第 1 周", "icon": "☀️", "temp": "28°", "note": "什么都新鲜"}, {"label": "第 2 周", "icon": "⛅", "temp": "21°", "note": "提示词不灵"}, {"label": "第 3 周", "icon"…`
- 用途：用天气预报讲一周的状态 / 心情变化　例句：「周一阴，周三有暴雨，周五终于放晴。」（意图：痛点 / 焦虑场景、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/mood-forecast/examples/learning-mood.json`

### multi-cursor（多光标协作）
- `lines`：句子 JSON：["…"]（逐句打出，画面上最多留 3 句）　默认：`["所以我做了一个", "音效 skill。", "你肯定猜到", "这个视频的音效", "就是 AI 配的"]`
- `marks`：要选中高亮的词 JSON：["…"]（可空）　默认：`["音效 skill", "AI 配的"]`
- `cursors`：光标 JSON：[{name, color?}]（1–5 个；第一个负责打字）　默认：`[{"name": "Claude"}, {"name": "Codex"}, {"name": "Grok"}]`
- `status`：主光标的状态词 JSON，按句轮流　默认：`["准备中", "打字中", "思考中", "划重点", "输出中"]`
- `hold`：全部出完后停几秒　默认：`1.5`
- 用途：几个带名字和状态的彩色光标，主光标逐句打字、旧句变灰上推、关键词选中高亮；讲多个 Agent 协作 / AI 正在写，也可当无口播片头　例句：「需求只说一次，Claude 写代码、Codex 跑测试。」（意图：流程 / 步骤 / 工作流、开场钩子 / 片名）
- 示例：`motion/templates/multi-cursor/examples/botoffice.json`, `motion/templates/multi-cursor/examples/green.json`, `motion/templates/multi-cursor/examples/sfx-skill.json`

### museum-exhibit（展品陈列）
- `title`：标题　默认：`我用过的 3 代笔记工具`
- `items`：展品 JSON：[{icon, name, year?, note?}]，2–4 件　默认：`[{"icon": "📓", "name": "纸质笔记本", "year": "2015", "note": "写完就找不到"}, {"icon": "🟩", "name": "Evernote", "year": "2018", "note": "越用越乱"}, {"icon": "💎", "name": "…`
- 用途：把几个作品 / 工具当展品陈列，有收藏感　例句：「这三个工具，是我用了三年留下来的镇馆之宝。」（意图：列清单 / 盘点几个）
- 示例：`motion/templates/museum-exhibit/examples/note-tools.json`

### name-plaque（竖排名签落印）
- `person`：中文姓名，2–5 字　默认：`林知夏`
- `role`：身份，8 字内　默认：`双语阅读编辑`
- `stamp`：印文，1–2 字　默认：`访谈`
- `side`：left 或 right　默认：`left`
- 用途：在人物侧边竖排写入姓名、身份并落下方印。适合中文讲者出场，叠人物时选择透明背景，按站位选左右　例句：「今天请来一位做双语阅读的编辑，聊聊她怎么选文章。」（意图：叠在录屏 / 实拍上、讲故事 / 场景 / 人物）
- 示例：`motion/templates/name-plaque/examples/demo.json`

### nested-calls（递归调用栈）
- `title`：短标题　默认：`递归怎么一层层返回`
- `frames`：从外到内 2–5 个调用名　默认：`["sum(3)", "sum(2)", "sum(1)", "sum(0)"]`
- `base`：停止条件或最内层结果　默认：`到达停止条件，返回 0`
- 用途：把 2–5 层调用放进同心的嵌套窗口，先向内进入，再从停止条件逐层返回。适合解释递归、任务嵌套或文件目录遍历　例句：「遇到停止条件后，答案从最里面一层层交回去。」（意图：框架 / 层级 / 组成 / 原理、流程 / 步骤 / 工作流）
- 示例：`motion/templates/nested-calls/examples/demo.json`

### news-headline（新闻标题）
- `source`：栏目 / 来源标签　默认：`AI 快讯`
- `date`：日期　默认：`2026.12.03`
- `headline`：新闻标题　默认：`Anthropic 发布新模型，编程能力再创新高`
- `marks`：重点词　默认：`["编程能力"]`
- `points`：要点 JSON，0–3 条　默认：`["长任务可连续工作数小时", "价格不变", "今天起全量开放"]`
- `credit`：信息来源（可空）　默认：`来源：官方博客`
- 用途：一条新闻标题卡　例句：「昨天，剪映上线了 AI 自动剪辑。」（意图：新闻 / 资讯 / 发布）
- 示例：`motion/templates/news-headline/examples/model-release.json`

### news-package（电视新闻包装）
- `show`：节目名（台标）　默认：`AI 早报`
- `date`：日期 / 期号（可空）　默认：`12 月 4 日`
- `items`：串联单 JSON：["…"] 3–6 条　默认：`["Claude 新模型发布", "剪映上线 AI 字幕", "Grok Bot 能定时了", "本周工具推荐"]`
- `current`：现在讲第几条（从 1 开始）　默认：`3`
- `headline`：标题条大字（空则用当前条）　默认：``
- `sub`：标题条小字（可空）　默认：`只要一句话，Bot 每天早上 8 点自己干活`
- 用途：电视新闻开场：串联单 + 标题条，适合资讯合集开头　例句：「本周 AI 圈三件大事。」（意图：新闻 / 资讯 / 发布、预告本期内容）
- 示例：`motion/templates/news-package/examples/daily.json`

### newsreel（老电影字幕卡）
- `cards`：字幕卡 JSON：["…"] 1–4 张，一张一句　默认：`["1926 年，报纸说：", "跳查尔斯顿舞会跳坏膝盖。", "孩子们照跳不误。"]`
- `hold`：每张停几秒　默认：`1.8`
- 用途：老电影字幕卡，讲过去的事或复古调侃　例句：「很久很久以前，剪一条视频要一整天。」（意图：讲故事 / 场景 / 人物、新闻 / 资讯 / 发布）
- 示例：`motion/templates/newsreel/examples/charleston.json`

### notif-stack（通知轰炸）
- `time`：锁屏时间　默认：`09:41`
- `date`：日期　默认：`12月4日 星期五`
- `items`：通知 JSON：[{app, icon, text}]　默认：`[{"app": "邮件", "icon": "✉️", "text": "客户：方案今天能发吗？"}, {"app": "飞书", "icon": "💬", "text": "老板：周报写了吗"}, {"app": "日历", "icon": "📅", "text": "10:00 周会，还有 15 分钟"},…`
- `count`：最后未读数字　默认：`128`
- `punch`：最后一句（可空）　默认：`每天早上都是这样？`
- 用途：通知一条条压下来，信息过载、被打扰　例句：「早上一睁眼，99+ 条消息。」（意图：痛点 / 焦虑场景、开场钩子 / 片名）
- 示例：`motion/templates/notif-stack/examples/monday.json`

### numbered-list（编号清单）
- `title`：标题　默认：`5 个让我效率翻倍的 AI 工具`
- `items`：条目 JSON：[{text, sub?}]，3–6 条　默认：`[{"text":"Claude","sub":"写作 + 编程"},{"text":"Obsidian","sub":"第二大脑"},{"text":"MiniMax","sub":"配音"},{"text":"剪映","sub":"剪辑"},{"text":"Notion","sub":"项目管理"}]`
- `highlight`：红笔圈注的条目序号（0 = 不圈）　默认：`0`
- 隐藏开关：`reveal`（模板里支持但没列说明，比如 `reveal: "skeleton"` = 先占位再填）
- 用途：最标准的编号清单　例句：「让我效率翻倍的 5 个 AI 工具。」（意图：列清单 / 盘点几个）
- 示例：`motion/templates/numbered-list/examples/ai-tools.json`

### office-helper（办公小助手）
- `window`：窗口标题　默认：`文案.docx`
- `ask`：小助手的问题　默认：`看起来你在写口播稿，需要帮忙吗？`
- `options`：选项按钮 JSON：["…"] 2–3 个　默认：`["帮我写开头", "帮我改短", "不用了"]`
- `pick`：最后被点中的选项（从 1 数）　默认：`1`
- 用途：调侃「AI 助手主动来帮忙」的场景　例句：「你刚打开文档，AI 就跳出来问：要我帮你写吗？」（意图：节奏点 / 调侃 / 情绪起伏、演示操作（没有录屏时）、痛点 / 焦虑场景）
- 示例：`motion/templates/office-helper/examples/write.json`

### one-line（一笔画）
- `title`：标题（可空）　默认：`从小白到做出第一个 Bot`
- `steps`：节点 JSON：["…"] 3–7 个，按顺序　默认：`["第一次和 AI 聊天", "学会写提示词", "让它写代码", "存成 Skill", "做出自己的 Bot"]`
- `final`：线尾写下的一句（可空）　默认：`接下来，轮到你`
- 用途：一根线串起所有节点，强调一气呵成　例句：「从选题到发布，一条线走到底。」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/one-line/examples/path.json`

### option-wall（多方案对比）
- `title`：标题　默认：`AI 写作工具怎么选？`
- `options`：方案 JSON：[{name, tag?, points:[..]}]，2–4 个　默认：`[{"name": "Claude", "tag": "长文", "points": ["逻辑稳", "文风自然", "上下文长"]}, {"name": "ChatGPT", "tag": "全能", "points": ["插件多", "联网快", "出图方便"]}, {"name": "Kimi", "ta…`
- `winner`：推荐的方案序号（0 = 不推荐）　默认：`1`
- 用途：几个方案摆一墙，标价格 / 优缺点　例句：「市面上五个剪辑工具，我都试过了。」（意图：多方案比较 / 选型 / 优先级）
- 示例：`motion/templates/option-wall/examples/writing-tools.json`

### origami-fold（折纸成形）
- `steps`：每一折的说明 JSON：["…"] 2–4 步　默认：`["对折：先定目标", "再折：拆成步骤", "压平：每步可执行"]`
- `result`：折好后的卡片字　默认：`一份能落地的计划`
- 用途：一步步折出来，最后展开成结论　例句：「一张白纸折三下，就是一个完整的视频结构。」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/origami-fold/examples/plan.json`

### pain-solution（痛点→方案）
- `title`：标题　默认：`Bot 越用越多，最怕什么？`
- `pains`：痛点 JSON，2–4 条 [{text, level?: warn}]　默认：`[{"text": "越用越多、越杂"}, {"text": "账号丢了，记录全没了", "level": "warn"}, {"text": "想搬去别的 AI，不会迁"}]`
- `solution`：方案 JSON {name, desc, points[]}　默认：`{"name": "记忆管家", "desc": "帮你同步、保留每一个 Bot", "points": ["一键导出人设和规则", "不用装软件，只要一个私有仓库"]}`
- 用途：痛点在上、方案在下的标准卡　例句：「剪辑太慢？一键出草稿。」（意图：痛点 / 焦虑场景）
- 示例：`motion/templates/pain-solution/examples/memory-keeper.json`

### pastel-picks（种草卡片）
- `title`：标题　默认：`我离不开的 4 个小工具`
- `items`：卡片 JSON：[{icon, name, note?}] 2–6 张　默认：`[{"icon": "🧠", "name": "Claude", "note": "写稿搭子"}, {"icon": "🎬", "name": "剪映", "note": "最后精修"}, {"icon": "📒", "name": "Obsidian", "note": "存灵感"}, {"icon": "🤖"…`
- 用途：种草清单，粉彩卡片弹出来，小红书感　例句：「这三个小众 App，用过就回不去了。」（意图：列清单 / 盘点几个）
- 示例：`motion/templates/pastel-picks/examples/tools.json`

### pen-plotter（绘图仪画曲线）
- `title`：标题　默认：`我的粉丝是怎么涨起来的`
- `series`：曲线 JSON：[{label, values: [数字…]}] 1–3 条　默认：`[{"label": "粉丝", "values": [120, 180, 260, 240, 520, 900, 1400, 2600, 4100]}, {"label": "发布数", "values": [2, 3, 3, 4, 6, 8, 8, 10, 12]}]`
- `xlabels`：横轴刻度 JSON：["…"]（可空）　默认：`["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月"]`
- `final`：笔最后写下的字　默认：`4,100`
- `note`：底部一句（可空）　默认：``
- 用途：笔头一笔笔画出数据曲线　例句：「这是我过去 12 个月的播放量曲线。」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/pen-plotter/examples/fans.json`

### pen-wash（钢笔淡彩）
- `place`：画面上的地名 / 主题　默认：`我的工作室`
- `caption`：底下一句（可空）　默认：`在这里，每天做一条视频`
- 用途：城市、街景、场景感的回忆　例句：「那年我在杭州，每天下班后去咖啡馆写东西。」（意图：讲故事 / 场景 / 人物）
- 示例：`motion/templates/pen-wash/examples/studio.json`

### pencil-hatch（彩铅排线）
- `title`：标题（可空）　默认：`一条视频的时间都花在哪`
- `parts`：色块 JSON：[{label, value: 占比 0–1}] 2–5 块　默认：`[{"label": "写稿", "value": 0.35}, {"label": "录制", "value": 0.15}, {"label": "剪辑", "value": 0.4}, {"label": "发布", "value": 0.1}]`
- 用途：科普插画感，先勾轮廓再涂色标注　例句：「大脑处理信息，大概分三个区域。」（意图：定义 / 讲一个概念、框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/pencil-hatch/examples/time.json`

### phrase-gloss（双语词组对照）
- `title`：短标题，建议 14 字以内　默认：`把一句话读成意群`
- `pairs`：2–3 个双语意群。每项 original 原文，gloss 释义　默认：`[{"original": "I ran into", "gloss": "我偶然碰见了"}, {"original": "an old friend", "gloss": "一位老朋友"}, {"original": "on my way home.", "gloss": "在我回家的路上"}]`
- `focus`：最后停在哪组重点词，序号从 1 开始　默认：`1`
- `note`：可选，底部一句搭配提示　默认：`run into somebody = 偶然遇见某人`
- 用途：讲一句外语里的 2–3 个词组或搭配时，同步点亮原文和对应释义。适合解释口语语块或译法差别；原文按意群切分，释义用短语　例句：「I ran into an old friend on my way home，重点是 ran into，意思是偶然碰见。」（意图：定义 / 讲一个概念、二选一对比 / 前后变化）
- 示例：`motion/templates/phrase-gloss/examples/demo.json`

### pictogram-beats（图标卡点）
- `title`：最后出现的总结标题（可空）　默认：`一个 AI 工作日`
- `beats`：节拍 JSON：[{icon, text}]，3–6 个　默认：`[{"icon": "☀️", "text": "起床"}, {"icon": "🤖", "text": "AI 整理日程"}, {"icon": "✍️", "text": "写稿"}, {"icon": "🎬", "text": "剪辑"}, {"icon": "🌙", "text": "下班"}]`
- 用途：图标踩点出现，讲比例或节奏　例句：「每 10 个人里，有 7 个刷到就划走。」（意图：数据趋势 / 占比 / 排名 / 规模、节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/pictogram-beats/examples/ai-day.json`

### pictogram-count（符号阵列计数）
- `title`：标题（可空）　默认：`每 100 个看完视频的人里`
- `icon`：符号（emoji 或一个字）　默认：`🧍`
- `count`：一共几个（10–200）　默认：`100`
- `hl`：点亮几个　默认：`3`
- `caption`：点亮的那几个是什么　默认：`只有 3 个会点关注`
- 用途：同一个符号铺满一片，最后点亮其中几个　例句：「100 个人里，只有 1 个会真的去做。」（意图：数据趋势 / 占比 / 排名 / 规模、一个关键数字）
- 示例：`motion/templates/pictogram-count/examples/follow.json`

### pixel-quest（像素闯关）
- `title`：标题（可空）　默认：`新手做博主的五关`
- `stages`：平台 JSON：["…"] 3–6 个　默认：`["开号", "第一条", "第一个赞", "第一个爆款", "第一笔收入"]`
- `goal`：终点旗子上的字　默认：`通关！`
- 用途：像素小人一关关跳到终点，阶段性成长　例句：「新手村、第一千粉、第一个商单、全职，一关关打过来。」（意图：成长 / 升级 / 进度 / 坚持、流程 / 步骤 / 工作流）
- 示例：`motion/templates/pixel-quest/examples/newbie.json`

### pixel-rpg（像素 RPG 升级）
- `speaker`：说话的角色　默认：`村长`
- `lines`：对话 JSON：["…"] 1–3 句　默认：`["勇者啊，你终于学会了写提示词。", "现在，去打败拖延魔王吧！"]`
- `stats`：属性条 JSON：[{label, from: 0–1, to: 0–1}] 1–4 条　默认：`[{"label": "效率", "from": 0.3, "to": 0.9}, {"label": "产量", "from": 0.2, "to": 0.8}, {"label": "熬夜", "from": 0.9, "to": 0.2}]`
- `levelup`：升级字　默认：`LEVEL UP!`
- 用途：属性条上涨、LEVEL UP，学会一个技能 / 工具后的提升　例句：「学会这个 Skill，剪辑效率直接 +80。」（意图：成长 / 升级 / 进度 / 坚持、多方案比较 / 选型 / 优先级）
- 示例：`motion/templates/pixel-rpg/examples/hero.json`

### pop-wall（波普版画墙）
- `item`：被复制的东西（emoji 或 1–2 个字）　默认：`🍌`
- `odd`：不一样的那一格（emoji 或字）　默认：`⭐`
- `caption`：大字说明　默认：`做得一样，就会被划走`
- 用途：同一个东西印一面墙，最后有一格不一样（讲与众不同）　例句：「满屏都是一样的模板视频，你要做那个不一样的。」（意图：列清单 / 盘点几个、多方案比较 / 选型 / 优先级）
- 示例：`motion/templates/pop-wall/examples/same.json`

### popup-book（立体书翻开）
- `title`：标题（可空）　默认：`做一条视频，像搭一本立体书`
- `layers`：立起来的纸片 JSON：从后往前 ["…"] 2–5 层　默认：`["背景：选题", "中景：文案", "前景：画面"]`
- `final`：最前面的小牌子（可空）　默认：`翻开就是一条视频`
- 用途：一层层立起来，最后一层是结论　例句：「一层是选题，一层是结构，最上面一层是你的观点。」（意图：框架 / 层级 / 组成 / 原理、讲故事 / 场景 / 人物）
- 示例：`motion/templates/popup-book/examples/video.json`

### portal-worlds（传送门穿越）
- `title`：标题（可空）　默认：`如果你不用 AI 剪辑……`
- `worlds`：宇宙 JSON：["…"] 2–5 个，越来越离谱　默认：`["一条视频剪 3 天", "字幕一个字一个字敲", "剪完发现忘了开麦"]`
- `final`：最后回到的宇宙　默认：`这个宇宙：一句话出草稿`
- 用途：穿越几个平行世界（如果换一种选择会怎样）　例句：「如果当初我没开始做视频，现在会在哪个世界？」（意图：节奏点 / 调侃 / 情绪起伏、讲故事 / 场景 / 人物）
- 示例：`motion/templates/portal-worlds/examples/noai.json`

### precise-mechanism（齿轮联动）
- `title`：标题（可空）　默认：`一条自动化是怎么转起来的`
- `parts`：齿轮 JSON：[{label, desc?}] 2–5 个，按传动顺序　默认：`[{"label": "触发", "desc": "每天 8 点"}, {"label": "Bot", "desc": "读邮件"}, {"label": "Skill", "desc": "写摘要"}, {"label": "推送", "desc": "发到微信"}]`
- `note`：底部一句（可空）　默认：`卡住一个齿，后面全停`
- 用途：几个环节像齿轮联动，一个带动一个　例句：「选题带动写稿，写稿带动剪辑，一环扣一环。」（意图：框架 / 层级 / 组成 / 原理、原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/precise-mechanism/examples/auto.json`

### prism-fan（棱镜分色）
- `title`：短标题　默认：`一句话能读出什么？`
- `input`：输入，6 字内　默认：`原文`
- `outputs`：2–5 个维度，每项 5 字内　默认：`["发音", "搭配", "语法", "语境"]`
- 用途：让一束光折射成多束带标签的光线。适合从同一输入拆出多个维度，作为分解原理的视觉比喻　例句：「同一句原文，可以从发音、搭配、语法和语境四个角度读。」（意图：框架 / 层级 / 组成 / 原理、定义 / 讲一个概念）
- 示例：`motion/templates/prism-fan/examples/demo.json`

### prompt-form（提示词表单）
- `title`：表单标题　默认：`提示词 · 年终总结`
- `rows`：行 JSON：[{label, text, tag?}]（2–5 行）　默认：`[{"label": "背景", "text": "我是电商运营，这份年终总结要交给老板，老板最关心利润。", "tag": "告诉它你是谁"}, {"label": "要求", "text": "先写结论，再分成绩、问题、明年计划三块。", "tag": "要什么结果"}, {"label": "限制", "t…`
- `result`：全部填完后弹出的结果章（可空）　默认：`一次就能用`
- `hold`：全部出完后停几秒　默认：`2.0`
- 用途：一张表单（背景 / 要求 / 限制…）逐行高亮打字、弹出小标签，最后盖章「一次就能用」；讲提示词框架、模板怎么填　例句：「按这三段式来写：背景、要求、限制。」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/prompt-form/examples/green.json`, `motion/templates/prompt-form/examples/lme-reading.json`, `motion/templates/prompt-form/examples/year-report.json`

### proof-steps（逻辑推导）
- `title`：标题　默认：`为什么要先跑通一次再自动化？`
- `steps`：推导 JSON：[{text, why?}]，2–5 步　默认：`[{"text": "自动化 = 让它在你不看的时候干活", "why": "定义"}, {"text": "没跑通过，就不知道它会在哪出错", "why": "前提"}, {"text": "你不看的时候出错，就没人发现", "why": "推出"}]`
- `conclusion`：结论　默认：`所以：先手动跑通，再交给定时任务`
- 用途：一步步逻辑推导出结论　例句：「如果时间有限，又必须日更，那唯一的办法就是自动化。」（意图：原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/proof-steps/examples/run-first.json`

### quadrant（四象限矩阵）
- `title`：标题　默认：`这些 AI 工具，先学哪个`
- `x`：横轴 JSON：{low, high, name?}　默认：`{"low": "难上手", "high": "好上手", "name": "上手难度"}`
- `y`：纵轴 JSON：{low, high, name?}　默认：`{"low": "用处小", "high": "用处大", "name": "价值"}`
- `quads`：四个象限名 JSON：[右上, 左上, 左下, 右下]（可空）　默认：`["马上学", "值得啃", "先放着", "随手用"]`
- `items`：点 JSON：[{label, x: 0–1, y: 0–1, hl?: true}]　默认：`[{"label": "Claude", "x": 0.82, "y": 0.86, "hl": true}, {"label": "Cursor", "x": 0.38, "y": 0.78}, {"label": "剪映", "x": 0.9, "y": 0.44}, {"label": "Notion AI…`
- `note`：底部一句（可空）　默认：``
- 用途：两条轴分四类，讲优先级 / 分类　例句：「重要又紧急的先做，不重要不紧急的直接删。」（意图：多方案比较 / 选型 / 优先级）
- 示例：`motion/templates/quadrant/examples/tools.json`

### quest-list（任务清单）
- `title`：标题　默认：`新手村任务：学会用 AI`
- `level`：等级徽章文字　默认：`Lv.1`
- `quests`：任务 JSON：[{text, xp?}]，3–6 条　默认：`[{"text": "注册一个 AI 账号", "xp": 50}, {"text": "问出第一个好问题", "xp": 100}, {"text": "让 AI 帮你写一封邮件", "xp": 150}, {"text": "搭一个自动化工作流", "xp": 300}]`
- `done`：完成了几条（从上往下打勾）　默认：`3`
- 用途：任务清单逐个打勾，有闯关感　例句：「今天的任务：写稿、录音、剪辑，全部完成。」（意图：列清单 / 盘点几个、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/quest-list/examples/ai-newbie.json`

### queue-buffer（队列缓冲演示）
- `title`：短标题，建议 14 字以内　默认：`任务是怎么排队的`
- `input`：左栏，来源名称　默认：`提交`
- `buffer`：中栏，队列名称　默认：`等待队列`
- `output`：右栏，处理端名称　默认：`取走处理`
- `items`：2–5 个任务名，按到达顺序填写　默认：`["片头素材", "讲解录屏", "字幕文件"]`
- 用途：当任务先到、处理稍后发生时，按先进先出的顺序展示入队、等待、逐项取走。适合后台任务、批处理、生产与消费速度不同的场景　例句：「素材先进入队列，剪辑台每次取走一条，下一条继续等。」（意图：流程 / 步骤 / 工作流、演示操作（没有录屏时））
- 示例：`motion/templates/queue-buffer/examples/demo.json`

### quote-card（金句）
- `quote`：金句 / 观点（≤ 40 字为佳）　默认：`工具会过时，但搭建系统的能力不会。`
- `marks`：荧光笔重点词 JSON 数组　默认：`["搭建系统的能力"]`
- `author`：署名 / 出处（可空）　默认：`—— 作者`
- `label`：左上角小标签（可空），如 观点 / 金句 / 划重点　默认：`划重点`
- 用途：最标准的金句卡　例句：「工具会过时，但搭建系统的能力不会。」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/quote-card/examples/system.json`

### radar（雷达图）
- `title`：标题　默认：`Claude vs GPT：写作能力对比`
- `axes`：维度 JSON：[{label, a: 0–10, b?: 0–10}]，3–8 个　默认：`[{"label": "长文逻辑", "a": 9, "b": 7}, {"label": "中文语感", "a": 8, "b": 7}, {"label": "听指令", "a": 9, "b": 8}, {"label": "联网搜索", "a": 6, "b": 9}, {"label": "出图", "…`
- `names`：两组名字 JSON：{a, b}（只有一组就只填 a）　默认：`{"a": "Claude", "b": "GPT"}`
- `note`：底部一句（可空）　默认：``
- 用途：多维能力对比（3–8 项）　例句：「从速度、质量、价格、易用、生态五个维度比一比。」（意图：多方案比较 / 选型 / 优先级）
- 示例：`motion/templates/radar/examples/writing.json`

### radar-scan（雷达扫描）
- `title`：标题（可空）　默认：`这周 AI 圈的信号`
- `blips`：目标 JSON：[{label, angle: 0–360, dist: 0–1, hot?: true}] 2–6 个　默认：`[{"label": "Claude 新模型", "angle": 40, "dist": 0.7, "hot": true}, {"label": "剪映 AI 字幕", "angle": 130, "dist": 0.5}, {"label": "Sora 开放", "angle": 220, "dist":…`
- `callout`：最后一句（可空）　默认：`最强信号：Claude 新模型`
- 用途：扫描一圈，目标一个个被发现　例句：「我扫了一遍最近的热门选题，发现这几个机会。」（意图：证据 / 辟谣 / 核对 / 揭秘、新闻 / 资讯 / 发布）
- 示例：`motion/templates/radar-scan/examples/week.json`

### rank-ribbons（名次交叉图）
- `title`：短标题　默认：`哪门课反超了？`
- `periods`：两个时期　默认：`["上周", "本周"]`
- `before`：前期排名，2–5 项，不重名　默认：`["听力课", "语法课", "精读课", "口语课"]`
- `after`：后期排名，名称与前期一致　默认：`["精读课", "听力课", "口语课", "语法课"]`
- 用途：把两期榜单按名次连线，展示谁上升、谁被反超。输入同一批对象的两份有序名单，第一项排第一　例句：「上周排第三的精读课，这周超过了听力课，升到第一。」（意图：数据趋势 / 占比 / 排名 / 规模、二选一对比 / 前后变化）
- 示例：`motion/templates/rank-ribbons/examples/demo.json`

### ransom-title（剪报拼字）
- `word`：拼的大字（英文或短中文，≤6 个字最好看）　默认：`STYLE`
- `tags`：圈注小标签 JSON：["…"] 0–3 个　默认：`["定格动效", "拼贴风"]`
- `note`：便利贴上的字 JSON：["…"] 0–3 行（可空）　默认：`["一张提示词", "换个风格", "直接复用"]`
- 用途：杂志剪下的字母一个个拍上来拼成大字，旁边贴圈注和便利贴；适合风格展示、结尾点题、关键词定格　例句：「更多的动效风格，我整理成了一份文档。」（意图：开场钩子 / 片名、金句 / 观点 / 结论、回顾总结）
- 示例：`motion/templates/ransom-title/examples/style.json`

### reader-mail（读者来信开场）
- `sender`：投稿人或示例标识　默认：`读者来信 · 示例`
- `question`：一个问题，32 字内　默认：`单词都认识，为什么连起来就听不懂？`
- `reply`：接下来的回应，16 字内　默认：`先听一听词和词的连接`
- 用途：信封展开，抽出署名和一个具体问题。适合以读者投稿、评论区提问开场，只有真实投稿才填读者姓名　例句：「有个问题我自己也遇到过，单词都认识，为什么连起来就听不懂？」（意图：开场钩子 / 片名、讲故事 / 场景 / 人物）
- 示例：`motion/templates/reader-mail/examples/demo.json`

### recap（回顾总结）
- `title`：标题　默认：`今天这期你学到了`
- `items`：要点 JSON，2–5 条　默认：`["Agent 是能自己把事做完的 AI", "PARA 用四个文件夹管好笔记", "先搭系统，再换工具"]`
- `cta`：结尾引导（可空）　默认：`觉得有用就点个收藏吧`
- 用途：最标准的回顾总结　例句：「总结一下今天的三个要点。」（意图：回顾总结）
- 示例：`motion/templates/recap/examples/episode.json`

### receipt（小票清单）
- `title`：标题（店名位置）　默认：`AI 工具月度账单`
- `items`：条目 JSON：[{name, value}]　默认：`[{"name": "ChatGPT Plus", "value": "¥145"}, {"name": "Claude Pro", "value": "¥145"}, {"name": "Midjourney", "value": "¥72"}, {"name": "剪映 VIP", "value": "¥30"}]`
- `total`：合计 JSON：{name, value}　默认：`{"name": "合计", "value": "¥392"}`
- `footer`：底部一句话　默认：`每天省 2 小时，值不值？`
- 用途：像小票一样列出花了什么 / 得到什么，最后有合计　例句：「做一条视频的成本清单：时间 2 小时，工具 0 元。」（意图：列清单 / 盘点几个、回顾总结）
- 示例：`motion/templates/receipt/examples/ai-bill.json`

### recipe（配方）
- `title`：标题　默认：`一条好提示词的配方`
- `vessel`：容器名（可空）　默认：`提示词`
- `items`：配料 JSON：[{name, amount}]，按倒入顺序，2–6 个　默认：`[{"name": "角色", "amount": "1 句"}, {"name": "背景信息", "amount": "3–5 句"}, {"name": "具体任务", "amount": "1 段"}, {"name": "输出格式", "amount": "1 份示例"}, {"name": "限制条件…`
- `result`：成品一句话（可空）　默认：`照着配，Claude 一次就懂`
- 用途：像调配方一样把几种配料按比例倒进去　例句：「好提示词的配方：角色 1 份，任务 2 份，例子 3 份。」（意图：流程 / 步骤 / 工作流、框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/recipe/examples/prompt.json`

### retro-lesson（老科普小课堂）
- `kicker`：片头小字　默认：`知识小课堂`
- `title`：这节讲什么　默认：`为什么 AI 会一本正经地胡说`
- `points`：要点 JSON：["…"] 2–4 条　默认：`["它在猜下一个字", "猜得像，不等于对", "给它资料，它就少猜"]`
- 用途：老科普片口吻讲一个知识点，轻松有梗　例句：「小朋友们，今天我们来认识一下什么叫 API。」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/retro-lesson/examples/hallu.json`

### riso-layers（三版套印）
- `layers`：三版分别代表 JSON：["…"] 3 个　默认：`["想法", "文案", "画面"]`
- `result`：套印出来的大字　默认：`一条好视频`
- 用途：几层叠加才得到完整画面（几个要素缺一不可）　例句：「内容、包装、发布时机，三层叠在一起才有爆款。」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/riso-layers/examples/video.json`

### route-map（路线图）
- `title`：标题　默认：`我的 AI 学习路线`
- `stations`：站点 JSON：[{name, sub?}]，3–7 站　默认：`[{"name": "会提问", "sub": "第 1 周"}, {"name": "会写提示词", "sub": "第 2 周"}, {"name": "用 AI 写作", "sub": "第 1 月"}, {"name": "搭工作流", "sub": "第 2 月"}, {"name": "做自己的 Ag…`
- `highlight`：终点后加大号站牌（1 = 加）　默认：`1`
- 用途：学习 / 成长路线图，几个站点　例句：「零基础学 AI 剪辑，按这条路线走。」（意图：流程 / 步骤 / 工作流、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/route-map/examples/ai-learning.json`

### rubber-sign（弹跳小人举牌）
- `sign`：牌子上的字　默认：`别再手动剪了！`
- `say`：气泡里的话（可空）　默认：`听我的～`
- `body`：小人的样子：cup（咖啡杯）/ blob（团子）　默认：`cup`
- 用途：小人蹦出来举牌说一句话，俏皮提醒　例句：「注意！这一步千万别跳过。」（意图：节奏点 / 调侃 / 情绪起伏、引导关注 / 导流 / 下期）
- 示例：`motion/templates/rubber-sign/examples/stop.json`

### satellite-briefing（卫星前后对比）
- `place`：左上角地点 / 对象　默认：`我的待办清单`
- `before`：之前 JSON：{label, size: 0–1}　默认：`{"label": "2025 年 1 月", "size": 0.85}`
- `after`：之后 JSON：{label, size: 0–1}　默认：`{"label": "2026 年 1 月", "size": 0.25}`
- `stat`：结论数字（可空）　默认：`-70%`
- 用途：同一个地方前后两张俯视图滑块对比　例句：「一年前和现在的工作台，你看变化有多大。」（意图：二选一对比 / 前后变化）
- 示例：`motion/templates/satellite-briefing/examples/todo.json`

### scale-zoom（尺度漫游）
- `stops`：站点 JSON：[{icon, label, scale}] 3–6 个，按顺序　默认：`[{"icon": "🌍", "label": "全网的视频", "scale": "每天 1 亿条"}, {"icon": "📱", "label": "你的推荐页", "scale": "每天 300 条"}, {"icon": "👀", "label": "你停下来看的", "scale": "每天 20 …`
- 用途：从大到小一层层缩，讲规模 / 筛选　例句：「全网 1 亿条视频，推给你 300 条，你只看完 1 条。」（意图：数据趋势 / 占比 / 排名 / 规模、一个关键数字）
- 示例：`motion/templates/scale-zoom/examples/funnel.json`

### scatter-relation（散点关系图）
- `title`：短标题，建议 14 字以内　默认：`练得越多，读得越快吗？`
- `xLabel`：横轴名称和单位　默认：`练习次数`
- `yLabel`：纵轴名称和单位　默认：`词 / 分钟`
- `points`：3–12 个点。每项 x、y 填数值，可给一个点写 label 标注　默认：`[{"x": 2, "y": 72}, {"x": 4, "y": 86}, {"x": 5, "y": 103}, {"x": 7, "y": 81, "label": "例外"}, {"x": 9, "y": 114}]`
- `note`：图注，演示时请说明数据为示意　默认：`示意数据，不代表因果关系。`
- 用途：同一批样本每项有两个数值时，用散点展示关联、离群样本或分布。至少给出 3 个真实数据点，可标一处；示意数据请明确写明　例句：「练习次数越多，通常读得越快，但这组数据里也有例外。」（意图：数据趋势 / 占比 / 排名 / 规模、证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/scatter-relation/examples/demo.json`

### scope-wave（示波器波形）
- `title`：左上角读数标题（可空）　默认：`我的状态 · CH1`
- `states`：波形 JSON：[{label, type: flat|noise|sine|spike|square}] 2–4 段　默认：`[{"label": "刚开始：一片平", "type": "flat"}, {"label": "乱试一通", "type": "noise"}, {"label": "找到节奏", "type": "sine"}, {"label": "爆款来了", "type": "spike"}]`
- 用途：波形从乱变稳（或反过来），讲状态变化　例句：「用了这套系统，我的更新节奏终于稳定了。」（意图：二选一对比 / 前后变化、数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/scope-wave/examples/state.json`

### score-gauge（分数仪表盘）
- `title`：标题（可空）　默认：`加强版到底强多少？`
- `from`：起始分　默认：`42`
- `to`：最终分　默认：`66`
- `max`：满分　默认：`100`
- `unit`：单位　默认：`分`
- `from_label`：起始分的说明　默认：`上一版`
- `to_label`：最终分的说明　默认：`这一版`
- `sub`：底部一句（可空）　默认：`四组对比，一条都没手动改`
- 用途：分数从旧分摆到新分，讲提升　例句：「上一版 42 分，这一版 66 分。」（意图：二选一对比 / 前后变化、一个关键数字、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/score-gauge/examples/upgrade.json`

### scoreboard（比分牌）
- `title`：顶部小字（赛事名）　默认：`长文写作 · 第 3 回合`
- `left`：左方 JSON：{name, score}　默认：`{"name": "Claude", "score": 3}`
- `right`：右方 JSON：{name, score}　默认：`{"name": "ChatGPT", "score": 2}`
- `comment`：解说一句话　默认：`Claude 在逻辑连贯上再拿一分！`
- 用途：两方比分对决　例句：「Claude 对 GPT，三局两胜。」（意图：二选一对比 / 前后变化）
- 示例：`motion/templates/scoreboard/examples/writing-match.json`

### scratch-film（胶片直刻）
- `text`：刻出来的一句话　默认：`在黑暗里，也要自己发光`
- `shape`：先刻出的形状：fish（小鱼）/ star（星星）/ heart（心）　默认：`fish`
- 用途：黑底发光刻线，孤独但坚持的一句话　例句：「在黑暗里，也要自己发光。」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/scratch-film/examples/light.json`

### screen-annotate（录屏圈注）
- `annotations`：标注 JSON 数组，见 meta.yaml　默认：`[]`
- `preset`：圈注样式预设：redpen / marker / sticky / tape / badge / scribble / bracket / spotlight　默认：`redpen`
- 用途：录屏上画圈、箭头标注（写在 screen 句的 annotate 里）　例句：「注意看左上角这个按钮。」（意图：叠在录屏 / 实拍上）
- 示例：`motion/templates/screen-annotate/examples/apex-db-rec5.json`, `motion/templates/screen-annotate/examples/apex-db-rec5.say.json`

### security-xray（安检扫描）
- `title`：标题（可空）　默认：`你的提示词，过一遍安检`
- `items`：过机的东西 JSON：[{label, flag?: true, reason?}] 2–5 件　默认：`[{"label": "角色设定"}, {"label": "任务目标"}, {"label": "\"写得好一点\"", "flag": true, "reason": "太模糊"}, {"label": "输出格式"}]`
- 用途：一件件过安检，揪出有问题的那个　例句：「这五条文案里，只有一条有问题，你看出来了吗？」（意图：证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/security-xray/examples/prompt.json`

### semantic-rerank（按语义重排搜索结果）
- `title`：短标题　默认：`同一问题，结果为什么换位`
- `query`：搜索词或问题　默认：`给初学者的英文阅读练习`
- `results`：2–4 个结果，各填 label、lexical 词面分、semantic 语义分（0–100）　默认：`[{"label": "英文阅读网站合集", "lexical": 93, "semantic": 67}, {"label": "从短篇读到原版书", "lexical": 58, "semantic": 95}, {"label": "分级跟读练习", "lexical": 74, "semantic": 88}]`
- `note`：可选图注　默认：`示意分数。`
- 用途：同一批结果先按词面分、再按语义分重排。适合介绍语义检索、RAG 或搜索排序差异；填写两列真实分值或注明示意　例句：「它们没写完全一样的词，但最符合我想找的内容那条排到了第一。」（意图：二选一对比 / 前后变化、演示操作（没有录屏时））
- 示例：`motion/templates/semantic-rerank/examples/demo.json`

### sentence-segments（原句拆块）
- `title`：短标题，建议 14 字以内　默认：`模型怎么切开一句话`
- `segments`：2–8 个依序相连的原文片段，空格可保留在片段里　默认：`["Read", " the", " text", " in", " context."]`
- `unit`：片段的计数单位，如「词」或「块」　默认：`块`
- `note`：可选，底部说明。讲 Token 时可注明切法取决于分词器　默认：`切分仅作示意，实际边界取决于分词器。`
- 用途：把一整句拆成 2–8 个可数的最小片段，展示同一串文本切开后的边界。适合解释分词、Token 或断句原则；片段需按原顺序连续填写　例句：「这一句怎么切，决定了模型会看到多少个片段。」（意图：定义 / 讲一个概念、框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/sentence-segments/examples/demo.json`

### series-open（系列开场）
- `series`：系列标签　默认：`我看谁不学`
- `title`：大标题　默认：`Obsidian`
- `issue`：期数贴纸　默认：`第 4 期`
- `tools_label`：工具区小标题　默认：`这期用到`
- `tools`：本期工具 JSON　默认：`["双链", "Dataview", "Apex 看板"]`
- 用途：系列节目的固定开场　例句：「欢迎来到 AI 工作流第 3 期。」（意图：开场钩子 / 片名）
- 示例：`motion/templates/series-open/examples/obsidian-s4.json`

### setting-effect（开关与即时效果）
- `title`：短标题　默认：`先自己读一遍`
- `setting`：开关名　默认：`显示译文`
- `content`：常驻内容，50 字内　默认：`The train pulled in just as we arrived.`
- `extra`：开启时显示的内容，28 字内　默认：`我们刚到，火车就进站了。`
- `enable`：最后状态，开启 true、关闭 false　默认：`false`
- 用途：拨动一项设置，同时展示受它影响的具体内容。适合开关字幕、隐藏译文或切换阅读模式的操作示意　例句：「把显示译文关掉，就可以先自己读一遍原文。」（意图：演示操作（没有录屏时）、二选一对比 / 前后变化）
- 示例：`motion/templates/setting-effect/examples/demo.json`

### shadow-play（皮影戏幕）
- `scenes`：每一幕的台词 JSON：["…"] 2–4 幕　默认：`["从前，有个博主天天熬夜剪片", "后来，他做了一个工作台", "现在，他每天十点就睡了"]`
- `title`：幕布上方的戏名（可空）　默认：`《剪片记》`
- 用途：像皮影戏一样讲一段寓言 / 小故事　例句：「从前有个博主，每天都在等灵感。」（意图：讲故事 / 场景 / 人物）
- 示例：`motion/templates/shadow-play/examples/story.json`

### shape-morph（形变几何）
- `steps`：每个形状对应的词 JSON：["…"] 2–5 个（依次是圆、方、三角、星、六边形）　默认：`["灵感", "结构", "重点", "爆点"]`
- `caption`：底部一句（可空）　默认：`同一个想法，换个形状讲`
- 用途：同一个东西换几种形态，每种对应一个词　例句：「同一个想法，可以是笔记、是视频、也可以是课程。」（意图：定义 / 讲一个概念、转场 / 章节切换）
- 示例：`motion/templates/shape-morph/examples/idea.json`

### side-tags（侧边关键词）
- `tags`：关键词 JSON：["词 1", "词 2", …]（建议 2–5 个，每个 ≤6 字）　默认：`["理解素材", "挑选片段", "黄金 3 秒"]`
- `title`：胶囊上方小标题（可空）　默认：`官方剪辑 Skill`
- `side`：放哪边：right / left　默认：`right`
- `gap`：两个胶囊之间隔几秒　默认：`0.7`
- `hold`：全部出完后停几秒　默认：`2.5`
- 用途：录屏旁一列关键词胶囊随口播弹出　例句：「装插件、配密钥、跑起来，三步。」（意图：叠在录屏 / 实拍上）
- 示例：`motion/templates/side-tags/examples/chatcut-skill.json`, `motion/templates/side-tags/examples/paper.json`

### signal-superposition（双波形叠加）
- `title`：短标题，建议 14 字以内　默认：`反向的声音怎么抵消`
- `labels`：三条轨的短标题，依次是信号 A、信号 B、叠加结果　默认：`["外界噪声", "反向信号", "叠加结果"]`
- `amplitudes`：两个信号相对振幅，取值 0–1　默认：`[0.85, 0.85]`
- `phase`：信号 B 相位差（角度），180 度为反相　默认：`180`
- `note`：图注，提示画面为原理示意　默认：`示意：两路同频信号逐点相加。`
- 用途：解释两个同周期信号逐点相加后如何增强或抵消。上下三轨共享尺度并按同一位置推进；适合降噪和波形干涉的原理示意　例句：「两个等大的波反向叠加，峰顶刚好抵掉谷底。」（意图：原因分析 / 推导 / 拆问题、框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/signal-superposition/examples/demo.json`

### silhouette-beat（剪影律动）
- `crowd`：大家是谁　默认：`日更的博主们`
- `odd`：慢半拍的那个是谁　默认：`你`
- `caption`：最后一句（可空）　默认：`找到自己的节奏，就跟上了`
- 用途：大家都在一个节奏，只有你慢半拍（焦虑 / 同辈压力）　例句：「身边的人都在日更，只有你还卡在第一条。」（意图：痛点 / 焦虑场景、节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/silhouette-beat/examples/rhythm.json`

### sketch-to-real（草图到成品）
- `title`：标题（可空）　默认：`从一个想法到能用的工具`
- `stages`：三个阶段名 JSON：[..]　默认：`["草图", "蓝图", "成品"]`
- `name`：成品名字　默认：`周报生成器`
- `fields`：成品里的几行 JSON：[..]，2–4 行　默认：`["选择本周会议记录", "按项目自动分组", "一键导出到飞书"]`
- `cta`：成品按钮文字　默认：`生成`
- 用途：草图→蓝图→成品，想法落地　例句：「这是我画在纸上的草图，这是最后做出来的样子。」（意图：二选一对比 / 前后变化、流程 / 步骤 / 工作流）
- 示例：`motion/templates/sketch-to-real/examples/tool.json`

### sketchnote-map（视觉笔记）
- `center`：中心主题　默认：`一人公司`
- `branches`：分支 JSON：[{icon, text}] 3–6 个　默认：`[{"icon": "💡", "text": "一个好产品"}, {"icon": "📣", "text": "一个内容号"}, {"icon": "🤖", "text": "一堆 Bot"}, {"icon": "💰", "text": "一个付费点"}, {"icon": "⏰", "text": "守住时间"}]`
- 用途：中间一个主题，四周长出要点，像视觉笔记　例句：「围绕「个人品牌」，我总结了六个关键词。」（意图：回顾总结、框架 / 层级 / 组成 / 原理、预告本期内容）
- 示例：`motion/templates/sketchnote-map/examples/opc.json`

### soft-icons（柔和 3D 图标）
- `title`：标题（可空）　默认：`今天要用到的 5 个工具`
- `items`：图标 JSON：[{icon, label}] 2–6 个　默认：`[{"icon": "🧠", "label": "写稿"}, {"icon": "🎙", "label": "录音"}, {"icon": "✂️", "label": "粗剪"}, {"icon": "🎞", "label": "版式"}, {"icon": "🚀", "label": "发布"}]`
- 用途：几个 3D 图标逐个亮起，讲功能 / 工具组合　例句：「笔记、日历、剪辑、发布，四个工具串成一条线。」（意图：列清单 / 盘点几个、预告本期内容）
- 示例：`motion/templates/soft-icons/examples/tools.json`

### source-extract（原文摘引与出处）
- `title`：短标题　默认：`别漏读这个限定`
- `passage`：原文，90 字内　默认：`On the first read, keep going. On the second, look up the words that matter.`
- `quote`：原文中的连续片段　默认：`On the first read`
- `source`：真实出处或明确标明示例　默认：`示例笔记 · 阅读方法 / 第 2 段`
- 用途：从一段原文抽出连续引文并保留出处。quote 须逐字包含在 passage 中，缺少匹配时只展示原段　例句：「这段话里有个容易漏读的限定，作者说的是第一遍阅读。」（意图：证据 / 辟谣 / 核对 / 揭秘、金句 / 观点 / 结论）
- 示例：`motion/templates/source-extract/examples/demo.json`

### spine-shelf（书脊上架选读）
- `title`：标题　默认：`从哪种英文读物开始？`
- `books`：2–6 个名称，每个 6 字内　默认：`["短篇", "随笔", "访谈", "传记", "游记"]`
- `pick`：抽出第几本，从 1 数起　默认：`3`
- `note`：推荐理由，22 字内　默认：`访谈里有很多真实的口语问答`
- 用途：一本本竖排书脊落在书架上，抽出其中一本并说明选读理由。用于书单、栏目或分册推荐　例句：「这五类读物里，想先练日常表达，可以从访谈开始。」（意图：列清单 / 盘点几个、回顾总结）
- 示例：`motion/templates/spine-shelf/examples/demo.json`

### split-flap（翻牌揭晓）
- `label`：上方小字　默认：`Apex Dashboard 累计下载`
- `value`：翻出来的内容（≤10 个字符最好看）　默认：`68,000+`
- `sub`：下方一句话（可空）　默认：`一个人做的 Obsidian 插件`
- 用途：翻牌一格格翻出答案，揭晓感　例句：「答案是：AI 剪辑。」（意图：一个关键数字、开场钩子 / 片名）
- 示例：`motion/templates/split-flap/examples/apex-downloads.json`

### spreadsheet（表格动画）
- `title`：标题（可空）　默认：`只看总数，你会选错`
- `columns`：表头 JSON：["…"] 2–6 列　默认：`["方案", "总转化", "新粉转化", "老粉转化"]`
- `rows`：行 JSON：[[…], …] 2–6 行　默认：`[["A", "8%", "12%", "6%"], ["B", "10%", "9%", "5%"]]`
- `hidden`：先藏起来、后面才打开的列（从 0 数，可空）　默认：`2`
- `highlight`：要高亮的格子 JSON：[[行, 列], …]（从 0 数，可空）　默认：`[[0, 2], [0, 3]]`
- `note`：底部一句（可空）　默认：`拆开一看，A 每一组都更好`
- 用途：表格逐行填，最后翻出藏起来的一列让结论反转　例句：「看价格它最便宜，但算上时间成本，它最贵。」（意图：多方案比较 / 选型 / 优先级、数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/spreadsheet/examples/simpson.json`

### spy-titles（间谍片头）
- `kicker`：片名上方小字（可空）　默认：`你的账号名 出品`
- `title`：片名（短）　默认：`偷走你时间的 Bot`
- `subtitle`：片名下方一句（可空）　默认：`一场 24 小时的追踪`
- 用途：复古间谍片头，碎片拼出片名，悬疑感开场　例句：「代号 OneDraft，任务：一个人做完整条视频。」（意图：开场钩子 / 片名）
- 示例：`motion/templates/spy-titles/examples/bot.json`

### stained-window（彩窗点亮）
- `title`：标题（可空）　默认：`一个好作品的五块拼图`
- `panes`：玻璃块 JSON：["…"] 3–6 块　默认：`["真实", "具体", "有用", "好看", "能复用"]`
- `center`：最顶上的圆窗（可空）　默认：`作品`
- 用途：几块彩色玻璃逐块点亮，每块一个词　例句：「专注、复盘、分享，这三个习惯照亮了我这一年。」（意图：列清单 / 盘点几个、回顾总结、预告本期内容）
- 示例：`motion/templates/stained-window/examples/work.json`

### station-path（站点路线）
- `stations`：站点 JSON：["名字"] 或 [{name, desc?}]　默认：`["和 AI 聊天", "让它做规划", "vibe coding", "Harness", "工作台"]`
- `current`：当前第几站（从 1 开始）　默认：`3`
- `title`：本站大标题（可空，默认用站点名）　默认：``
- `accent`：标题里要标强调色的词（可空）　默认：``
- `desc`：标题下一句（可空）　默认：``
- `kicker`：左上小字（可空，默认 STATION N · 站名）　默认：``
- `mascot`：小人：on / off　默认：`on`
- 用途：长视频章节切换，小人走到下一站　例句：「第二站：写稿。」（意图：转场 / 章节切换、流程 / 步骤 / 工作流、时间线 / 历程）
- 示例：`motion/templates/station-path/examples/first-stop.json`, `motion/templates/station-path/examples/vibe-coding.json`

### stick-teacher（火柴人讲解）
- `title`：白板标题（可空）　默认：`开头三秒要做到`
- `items`：要点 JSON：["…"] 2–5 条　默认：`["让人停下来", "让人看懂", "让人想看完"]`
- 用途：火柴人拿教鞭一条条讲要点　例句：「写开头记住三点。」（意图：定义 / 讲一个概念、列清单 / 盘点几个）
- 示例：`motion/templates/stick-teacher/examples/hook.json`

### sticker-slap（贴纸拍上来）
- `title`：标题（可空）　默认：`一个好开头的 3 个零件`
- `stickers`：贴纸 JSON：[{icon, text}] 2–6 张　默认：`[{"icon": "❓", "text": "抛问题"}, {"icon": "🔥", "text": "给反差"}, {"icon": "🎁", "text": "许好处"}]`
- `center`：中间大字（可空）　默认：`前 3 秒`
- 隐藏开关：`burst`, `hold`, `mode`, `tone`（模板里支持但没列说明，比如 `reveal: "skeleton"` = 先占位再填）
- 用途：贴纸啪啪拍上来，一个个关键词 / 标签　例句：「拖延、焦虑、完美主义，你中了几个？」（意图：列清单 / 盘点几个、开场钩子 / 片名）
- 示例：`motion/templates/sticker-slap/examples/brush-yellow.json`, `motion/templates/sticker-slap/examples/brush.json`, `motion/templates/sticker-slap/examples/hook.json`

### sticker-swap（贴纸换主）
- `title`：标题（可空）　默认：`同一个功能，被叫过多少名字`
- `place`：那块东西 / 地方　默认：`自动回复`
- `owners`：依次贴上的标签 JSON：[{year, name}] 2–5 个　默认：`[{"year": "2015", "name": "关键词回复"}, {"year": "2020", "name": "智能客服"}, {"year": "2023", "name": "AI 助手"}, {"year": "2026", "name": "Agent"}]`
- `note`：最后一句（可空）　默认：`名字一直在换，它干的活没变`
- 用途：同一个东西被一次次换标签，本质没变（调侃）　例句：「它从「效率工具」变成「AI 助手」又变成「Agent」，其实还是那个东西。」（意图：二选一对比 / 前后变化、节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/sticker-swap/examples/agent.json`

### synthwave-title（合成波片头）
- `title`：大标题　默认：`AI 剪辑 2026`
- `sub`：副标题（可空）　默认：`NEW SEASON`
- 用途：霓虹复古未来感的片名　例句：「2026，AI 剪辑元年。」（意图：开场钩子 / 片名）
- 示例：`motion/templates/synthwave-title/examples/season.json`

### tablet-sketch（平板速写）
- `title`：画布顶上的标题（可空）　默认：`Bot 是怎么接活的`
- `nodes`：依次画出的框 JSON：["…"] 2–5 个，自动用箭头连起来　默认：`["你发一句话", "Bot 拆任务", "调用 Skill", "交付结果"]`
- 用途：平板上边画边讲，画框、箭头和字　例句：「我画一下你就懂了：这边是输入，这边是输出。」（意图：定义 / 讲一个概念、演示操作（没有录屏时））
- 示例：`motion/templates/tablet-sketch/examples/bot.json`

### tape-title（胶带大字）
- `kicker`：上方小字（可空）　默认：`这期只讲一件事`
- `text`：大字（建议 2–8 个字）　默认：`AI 剪辑`
- `sub`：下方一句（可空）　默认：`动效包装怎么做`
- `tilt`：胶带倾斜角度　默认：`-5`
- 用途：超粗大字压在胶带上，定格一个关键词　例句：「重点就一个词：自动化。」（意图：开场钩子 / 片名、金句 / 观点 / 结论）
- 示例：`motion/templates/tape-title/examples/ai-edit.json`

### teardown（分层拆开）
- `title`：标题（可空）　默认：`一个 Skill 里面有什么`
- `layers`：层 JSON：从上到下 [{label, size?}] 2–6 层　默认：`[{"label": "说明（SKILL.md）", "size": "1 页"}, {"label": "示例", "size": "3 个"}, {"label": "脚本", "size": "可选"}, {"label": "素材 / 模板", "size": "可选"}]`
- `name`：合上后显示的名字　默认：`一个 Skill`
- 用途：一层层拆开再合上，讲内部构成　例句：「把这个爆款拆开，一共四层。」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/teardown/examples/skill.json`

### telestrator（战术板画线）
- `title`：标题（可空）　默认：`这个开头，三秒钟做了三件事`
- `image`：底图（项目里的图片路径或网址，可空；空则画一块示意屏）　默认：``
- `marks`：标注 JSON：[{type: circle|arrow|box, x, y, x2?, y2?, r?, label}]，坐标 0–1　默认：`[{"type": "circle", "x": 0.3, "y": 0.3, "r": 0.12, "label": "① 大字钩子"}, {"type": "arrow", "x": 0.75, "y": 0.2, "x2": 0.6, "y2": 0.55, "label": "② 手指向结果"}, {"t…`
- 用途：画面定格，在上面画圈画箭头分析（像体育解说）　例句：「暂停一下，你看这里，就是这一步做错了。」（意图：叠在录屏 / 实拍上、原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/telestrator/examples/hook.json`

### term-chain（概念换算卡）
- `cards`：卡片 JSON：[{icon, name, sub?}]（1–4 张；icon 写 emoji 或 1–2 个字）　默认：`[{"icon": "🪙", "name": "TOKEN", "sub": "使用额度"}, {"icon": "📞", "name": "话费", "sub": "用多少扣多少"}]`
- `tags`：卫星标签 JSON：["…"]（填了就是「中心卡 + 标签」模式，只用第一张卡）　默认：`[]`
- `pos`：位置：top（画面上方，默认，给顶部标题条留位）/ middle　默认：`top`
- `hold`：全部出完后停几秒（口播一句一换时用 1 左右）　默认：`1.2`
- 用途：画面上方白底小卡：名词 → 比喻、中心卡 + 卫星标签、几张卡串成链条；绿幕叠在口播上，一句一换　例句：「Token 就是话费，API 就是插座。」（意图：定义 / 讲一个概念、列清单 / 盘点几个）
- 示例：`motion/templates/term-chain/examples/agent-chain.json`, `motion/templates/term-chain/examples/paper-chain.json`, `motion/templates/term-chain/examples/skill-tags.json`, `motion/templates/term-chain/examples/token-pair.json`

### terminal（终端打字）
- `title`：标题（可空）　默认：`一句话让 Claude 写好周报`
- `window`：窗口标题　默认：`Claude Code`
- `lines`：行 JSON：[{type: in|out, text}]；in 是输入（逐字打出），out 是回复　默认：`[{"type": "in", "text": "帮我把这周的会议记录整理成周报，按项目分组"}, {"type": "out", "text": "好的，读取了 12 份会议记录……"}, {"type": "out", "text": "✓ 已按 3 个项目整理，保存为 周报-12月第1周.md"}]`
- 用途：命令行一行行打字运行　例句：「输入这一行命令，回车，就装好了。」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/terminal/examples/weekly-report.json`

### text-flash-cuts（文字闪切）
- `words`：依次闪出的词 JSON：["…"] 3–8 个　默认：`["一个提示词", "一个 Skill", "一个定时任务", "一整晚"]`
- `final`：最后停住的一句　默认：`它替你干完了`
- `hold`：每个词停几秒　默认：`0.55`
- 隐藏开关：`mode`（模板里支持但没列说明，比如 `reveal: "skeleton"` = 先占位再填）
- 用途：一句一闪、硬切推进，强节奏　例句：「不是工具不行，是你不会用。」（意图：开场钩子 / 片名、节奏点 / 调侃 / 情绪起伏、转场 / 章节切换）
- 示例：`motion/templates/text-flash-cuts/examples/night.json`, `motion/templates/text-flash-cuts/examples/relay-paper.json`, `motion/templates/text-flash-cuts/examples/relay.json`

### thermal-camera（热成像找热点）
- `title`：标题（可空）　默认：`你的时间都烧在哪了`
- `spots`：热点 JSON：[{label, temp, x: 0–1, y: 0–1}] 2–5 个　默认：`[{"label": "回消息", "temp": "38°", "x": 0.25, "y": 0.35}, {"label": "找文件", "temp": "34°", "x": 0.7, "y": 0.3}, {"label": "重复剪辑", "temp": "45°", "x": 0.55, "y":…`
- `hot`：最热的那个（填 label，可空）　默认：`重复剪辑`
- 用途：扫一遍找出「最热」的地方（最耗时、最费钱、最火）　例句：「我扫了一遍一天的时间，最烫的是这里：剪辑。」（意图：证据 / 辟谣 / 核对 / 揭秘、痛点 / 焦虑场景）
- 示例：`motion/templates/thermal-camera/examples/time.json`

### ticket-invite（活动票根撕取）
- `event`：活动名称，12 字内　默认：`周末英文共读`
- `time`：日期和时间　默认：`本周六 · 20:00`
- `venue`：场地或平台　默认：`线上读书室 · 示例场次`
- `action`：行动，6 字内　默认：`预约参加`
- 用途：票根沿虚线撕开，将活动场次和参与方式分开呈现。适合直播预告、公开课邀请，时间地点按文稿填写　例句：「周六晚八点，一起读一篇英文短文，记得提前预约。」（意图：引导关注 / 导流 / 下期、新闻 / 资讯 / 发布）
- 示例：`motion/templates/ticket-invite/examples/demo.json`

### tilt-shift（移轴微缩）
- `title`：标题（可空）　默认：`你的一天，在 AI 眼里是这样`
- `spots`：沿路的地点 JSON：["…"] 2–6 个　默认：`["起床", "开会", "写稿", "剪辑", "下班"]`
- 用途：移轴小世界俯视，讲一个场景里同时发生的几件事　例句：「在这个小镇里，每个人都在做自己的小生意。」（意图：讲故事 / 场景 / 人物）
- 示例：`motion/templates/tilt-shift/examples/day.json`

### timeline（时间线）
- `title`：标题　默认：`AI 编程工具这一年`
- `events`：事件 JSON：[{time, text}]，3–6 个　默认：`[{"time": "2025.02", "text": "Vibe Coding 一词走红"}, {"time": "2025.05", "text": "Claude Code 正式发布"}, {"time": "2025.09", "text": "Agent 能连续工作数小时"}, {"time": "2…`
- `highlight`：红笔圈出第几个（0 = 不圈）　默认：`4`
- 用途：最标准的时间线　例句：「我做博主这三年，经历了这四个阶段。」（意图：时间线 / 历程）
- 示例：`motion/templates/timeline/examples/ai-coding.json`

### tool-card（工具卡）
- `name`：工具名　默认：`Obsidian`
- `icon`：图标文字（1–2 字，可空则取名字首字母）　默认：``
- `tagline`：一句话介绍　默认：`本地优先的 Markdown 笔记，搭第二大脑的首选`
- `tags`：标签 JSON　默认：`["免费", "本地存储", "插件生态"]`
- `features`：亮点 JSON，2–4 条　默认：`["双向链接，笔记自动成网", "上千个社区插件", "数据全在自己电脑里"]`
- `footer`：底部（价格 / 网址，可空）　默认：`obsidian.md`
- 用途：介绍一个工具：名字、用途、价格　例句：「第一个工具：Claude，写长文最稳。」（意图：列清单 / 盘点几个）
- 示例：`motion/templates/tool-card/examples/obsidian.json`

### trailer（下期预告）
- `lines`：逐句闪现的字幕 JSON：[..]，2–5 句　默认：`["你以为 AI 只能聊天", "其实它能替你上班", "下一期"]`
- `title`：最后的大标题　默认：`让 Bot 自己跑一整天`
- `date`：上线时间（可空）　默认：`周五 晚 8 点`
- 用途：下期预告 / 系列预告，电影预告片感　例句：「下期，我会把整个工作台开源。」（意图：引导关注 / 导流 / 下期、开场钩子 / 片名）
- 示例：`motion/templates/trailer/examples/next-episode.json`

### transfer-board（对象迁移图）
- `title`：标题　默认：`一篇文章怎样发布`
- `object`：移动对象　默认：`周刊初稿`
- `items`：条目 JSON，[{text, sub?}]，1–5 条　默认：`[{"text": "写作", "sub": "完成第一版"}, {"text": "校对", "sub": "核对事实与出处"}, {"text": "发布", "sub": "发送给读者"}]`
- 用途：沿固定路径移动同一个对象，保留走过的节点。　例句：「草稿先送到编辑手里，核对后再发布。」（意图：流程 / 步骤 / 工作流、框架 / 层级 / 组成 / 原理、原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/transfer-board/examples/demo.json`

### transfer-stream（文件传输进度）
- `title`：短标题　默认：`这份笔记传到哪了？`
- `file`：文件名　默认：`Reading notes.pdf`
- `sender`：来源，6 字内　默认：`本机`
- `receiver`：目标，6 字内　默认：`资料库`
- `progress`：百分数，0–100　默认：`80`
- 用途：单个文件从来源传到目标，粒子流和进度同步推进。可停在任意百分比，只用于传输过程示意　例句：「这一页笔记已经上传了百分之八十，还在同步。」（意图：演示操作（没有录屏时）、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/transfer-stream/examples/demo.json`

### transit-map（线路图生长）
- `title`：标题（可空）　默认：`我的知识网络，三年长成这样`
- `lines`：线路 JSON：[{name, stations: ["…"]}] 1–5 条　默认：`[{"name": "AI 工具", "stations": ["ChatGPT", "Claude", "Cursor", "Agent"]}, {"name": "剪辑", "stations": ["剪映", "字幕", "版式", "自动化"]}, {"name": "写作", "stations": […`
- `years`：年份范围 JSON：[开始, 结束]（可空）　默认：`[2023, 2026]`
- `total`：右下角总数（可空，如 21 条线）　默认：`12 站`
- 用途：线路一条条长出来，讲扩张 / 版图变大　例句：「从一个账号开始，现在长成了五条产品线。」（意图：数据趋势 / 占比 / 排名 / 规模、时间线 / 历程）
- 示例：`motion/templates/transit-map/examples/net.json`

### travel-poster（旅行海报）
- `place`：大字（地名 / 目的地）　默认：`OneDraft 岛`
- `tagline`：上方小字　默认：`下一站：`
- `date`：底部小字（可空）　默认：`2026 · 冬季开航`
- 用途：讲一个地方、一次出发　例句：「这期，我们去大理。」（意图：开场钩子 / 片名、讲故事 / 场景 / 人物）
- 示例：`motion/templates/travel-poster/examples/island.json`

### trial-chance（重复尝试概率）
- `title`：短标题　默认：`试一百次，就一定成功吗？`
- `rate`：单次成功率百分数，0–100　默认：`1`
- `trials`：独立尝试次数，1–100　默认：`100`
- 用途：单次概率固定、各次独立时，演示尝试多次至少成功一次的概率。只用于符合前提的概率例题　例句：「每次独立尝试成功率百分之一，试一百次，至少成功一次的概率约为百分之六十三。」（意图：一个关键数字、原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/trial-chance/examples/demo.json`

### ui-morph（界面变形）
- `title`：标题（可空）　默认：`一个按钮背后发生了什么`
- `states`：状态 JSON：[{kind: button|loader|search|toggle|card|check, label, text?}]，3–6 个　默认：`[{"kind": "button", "label": "你点了「生成」", "text": "生成周报"}, {"kind": "loader", "label": "读取会议记录"}, {"kind": "search", "label": "检索相关文件", "text": "会议记录 本周"}, {"k…`
- 用途：一个形状变成按钮→加载→搜索框→卡片，讲点一下背后发生了什么　例句：「你只点了一下，后台已经跑完了五步。」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/ui-morph/examples/generate.json`

### ukiyo-scroll（卷轴展开）
- `label`：竖排题签（4–8 字）　默认：`做号三年记`
- `lines`：说明 JSON：["…"] 2–4 行　默认：`["第一年：什么都试", "第二年：只做一件事", "第三年：把它做成产品"]`
- 用途：卷轴展开，讲一段历史或古意故事　例句：「活字印刷用了 400 年，才走到今天。」（意图：讲故事 / 场景 / 人物、时间线 / 历程）
- 示例：`motion/templates/ukiyo-scroll/examples/years.json`

### variety-pop（综艺花字）
- `words`：花字 JSON：["…"] 1–4 个，依次砸出　默认：`["什么？！", "一句话", "剪完了"]`
- `sub`：下方小字（可空）　默认：`这也太省事了吧`
- 用途：综艺花字砸出来，情绪高点　例句：「我直接震惊！」（意图：开场钩子 / 片名、节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/variety-pop/examples/wow.json`

### venn（维恩图）
- `title`：标题　默认：`好用的 AI 工作流 = 三件事的交集`
- `sets`：圈 JSON：2–3 个 [{label, items?: ["…"]}]　默认：`[{"label": "会提问", "items": ["说清目标"]}, {"label": "有素材", "items": ["笔记 / 资料"]}, {"label": "能复用", "items": ["存成 Skill"]}]`
- `center`：交集里的字　默认：`自动化`
- `note`：底部一句（可空）　默认：``
- 用途：两三个圈的交集，讲「恰好在中间的那个」　例句：「你擅长的、喜欢的、别人需要的，交集就是你的选题。」（意图：二选一对比 / 前后变化、定义 / 讲一个概念）
- 示例：`motion/templates/venn/examples/workflow.json`

### vertical-frame（竖版装饰框）
- `title`：竖版标题（可含 \n 手动换行）　默认：`Apex 数据库：
5 种视图 + 自动分组`
- `subtitle`：副标题 / 栏目名（可空）　默认：`Obsidian 插件教程`
- `brand`：底部署名（可空）　默认：`@你的账号名`
- `frame`：装饰框款式：tape 手帐胶带 / notebook 笔记本 / sticky 便利贴 / polaroid 拍立得　默认：`tape`
- `title_mode`：标题：html 由本模板绘制 / jianying 只留位置，标题用剪映花字　默认：`html`
- `palette`：背景配色：cream 奶油 / mint 薄荷 / sakura 樱花 / sky 天空蓝 / kraft 牛皮纸 / night 夜间　默认：`cream`
- `caption`：拍立得下沿的手写说明（可空，仅 polaroid）　默认：``
- `window`：录屏窗口 JSON：{x,y,w,h}（画布像素）　默认：`{"x":40,"y":470,"w":1000,"h":750}`
- 用途：把横版素材装进竖版装饰框（工作台自动用）　例句：「（横版录屏放进竖版时自动加）」（意图：叠在录屏 / 实拍上）

### vhs-tape（录像带画面）
- `lines`：字幕 JSON：["…"] 2–4 行　默认：`["凌晨 2:13", "他还在剪那条视频", "这已经是第 7 版了"]`
- `stamp`：右下角时间码　默认：`DEC 04 2026`
- 用途：深夜、监控视角、被困住的感觉　例句：「凌晨两点，他还在改第七版。」（意图：痛点 / 焦虑场景、讲故事 / 场景 / 人物）
- 示例：`motion/templates/vhs-tape/examples/night.json`

### weekly-timeblocks（周计划时间块）
- `title`：短标题　默认：`把精读排进这一周`
- `days`：2–5 个列名　默认：`["周一", "周二", "周三", "周四", "周五"]`
- `events`：事件数组，每项 day 列序号从 1 起，slot 早／午／晚（填 1–3），label 短标题　默认：`[{"day": 1, "slot": 1, "label": "精读"}, {"day": 3, "slot": 2, "label": "回顾"}, {"day": 4, "slot": 3, "label": "听读"}, {"day": 5, "slot": 2, "label": "整理"}]`
- `note`：可选说明　默认：`每格对应一天内的一个时间段。`
- 用途：给出 2–5 个工作日与各自安排，用同一周里的留白和占位表现频率或间隔。适合学习习惯、发布排期或一周回顾　例句：「周一精读、周三回顾、周五整理，把输入时间固定下来。」（意图：时间线 / 历程、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/weekly-timeblocks/examples/demo.json`

### weighted-decision（加权评分拆解）
- `title`：短标题　默认：`我的评分怎么算出来`
- `criteria`：2–5 项。label、score（0–100）、weight（非负相对权重）　默认：`[{"label": "准确率", "score": 90, "weight": 60}, {"label": "速度", "score": 80, "weight": 25}, {"label": "价格", "score": 70, "weight": 15}]`
- 用途：按「指标分 × 权重占比＝贡献分」拆解加权决策。适合工具测评、选型和评分解释；指标分须使用同一尺度　例句：「我把准确率权重设得最高，再合并速度和价格，就有一个可复核的总分。」（意图：多方案比较 / 选型 / 优先级、原因分析 / 推导 / 拆问题）
- 示例：`motion/templates/weighted-decision/examples/demo.json`

### whiteboard-flow（白板讲流程）
- `title`：标题（可空）　默认：`从灵感到发布`
- `steps`：步骤 JSON：["…"] 2–5 步　默认：`["记下灵感", "写成文案", "录口播", "一键出草稿"]`
- 用途：白板上边讲边画流程　例句：「整个流程我画一下：写稿、录音、剪辑。」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/whiteboard-flow/examples/flow.json`

### woodcut-carve（木刻刻字）
- `text`：刻出来的字（8 字以内最好）　默认：`一刀一刀来`
- `sub`：下方小字（可空）　默认：`慢就是快`
- 用途：一刀刀刻出来的一句话，坚定、有分量　例句：「能坚持下来的人，最后都赢了。」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/woodcut-carve/examples/slow.json`

### word-assembly（词根词缀合成）
- `title`：短标题　默认：`这个词是怎么长出来的？`
- `parts`：2–3 项，part 和 meaning　默认：`[{"part": "re", "meaning": "再次"}, {"part": "read", "meaning": "读"}, {"part": "ing", "meaning": "动作名词"}]`
- `word`：完整拼写　默认：`rereading`
- `meaning`：成词释义　默认：`重读，重新阅读`
- 用途：把词根和词缀从分散的释义卡合入完整单词。使用两个或三个构词成分，成词时可单独指定拼写　例句：「re 表示再次，read 是读，合上 ing 就成了 rereading。」（意图：定义 / 讲一个概念、成长 / 升级 / 进度 / 坚持）
- 示例：`motion/templates/word-assembly/examples/demo.json`

### workflow-flow（流程）
- `title`：标题　默认：`我的 AI 写作工作流`
- `nodes`：节点 JSON：[{label,sub}]，3–5 个　默认：`[{"label":"收集灵感","sub":"Readwise"},{"label":"整理大纲","sub":"Obsidian"},{"label":"AI 初稿","sub":"Claude"},{"label":"发布","sub":"小红书"}]`
- `highlight`：红笔圈注的节点序号（从 1 开始，0 = 不圈）　默认：`3`
- 用途：最标准的工作流节点图　例句：「我的自动化工作流：触发、处理、输出。」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/workflow-flow/examples/ai-video.json`

### xray-reveal（透视揭秘）
- `title`：标题（可空）　默认：`你看到的 vs 它实际在做的`
- `surface`：表面这一层（一句话）　默认：`「帮我写周报」`
- `surface_label`：表面标签　默认：`你看到的`
- `inside`：里面那一层 JSON：[..]，3–6 条　默认：`["读取 12 份会议记录", "识别 3 个项目", "抽出进展和风险", "按模板排版", "存到飞书文档"]`
- `inside_label`：里层标签　默认：`它实际在做的`
- 用途：聚光圈扫过表面，露出底下真正在做的事　例句：「表面上它只是个按钮，底下其实跑了五个步骤。」（意图：框架 / 层级 / 组成 / 原理、证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/xray-reveal/examples/weekly.json`

### zone-pair（双城时差换算）
- `title`：短标题　默认：`约在同一个时刻`
- `cities`：两地名称　默认：`["北京", "洛杉矶"]`
- `startTime`：第一地时间，24 小时制 HH:MM　默认：`08:30`
- `offsetMinutes`：第二地减第一地的时差分钟，需考虑当日夏令时　默认：`-960`
- 用途：把同一时刻换算到另一城市并显示是否跨日。按当天已确认的时差分钟数计算，适合跨时区会议、直播或出行　例句：「北京时间早上八点半，洛杉矶冬令时还是前一天下午四点半。」（意图：时间线 / 历程、二选一对比 / 前后变化）
- 示例：`motion/templates/zone-pair/examples/demo.json`

## 标题入场动效（任意版式的 `data.title_fx`，可空）

- 空：上浮淡入（默认）
- `mask` 遮罩显现：从下往上揭开
- `scramble` 乱码解码：先乱码再逐字变成正字，适合科技 / 揭秘
- `shine` 扫光：出现后一道亮光扫过字面
- `glitch` 故障抖动：红蓝错位抖几下，适合暗色科技风
- 包装预设可以统一指定（`layouts.title_fx`），版式自己写了就以版式为准。动效叫法对照见 `motion/catalog/motion_vocab.md`。

## 风格包（`style_pack` / `visual.style`）

**常用（优先选，第一个是默认）**：`botoffice`、`botoffice-night`、`handdrawn-notes`、`swiss`、`neo-brutal`、`warm-cinema`、`watercolor`、`glass-gradient`、`peach-studio`

- `bauhaus` 包豪斯：暖米色底、红黄蓝三原色 + 黑、几何大圆块、方角粗线。适合设计感强的框架、对比、方法论。
- `book-leaf` 书脊衬线：薄荷灰书页、深青衬线字和窄书脊。适合文献、读书笔记和原文精读。
- `botoffice` BotOffice 纸感红（常用）：品牌主风格：暖纸色底 + 墨黑粗描边 + 硬投影 + 樱桃红点缀（和 botoffice.ai、BotOffice 办公室同一套色）。片头片尾、讲产品、讲观点用。
- `botoffice-night` BotOffice 夜班（常用）：深紫夜色方格底（对应 BotOffice「下班后办公室还在加班」的夜景），手机 / 远程 / 收尾段落用；标题白字，卡片仍是白底黑字。
- `chalk-green` 墨绿粉笔：绿黑板、灰白粉笔字和黄色重点，带擦拭纹理。适合公式和课堂推演。
- `citrus-register` 橙黑裁切版：满版橙底、黑色裁切线和暖白信息区，适合快节奏转场和产品演示。
- `collage-zine` 拼贴杂志：暖白报纸底 + 细颗粒，黑粗体字，白卡片配朱红错位硬投影，黄色胶带划重点。适合 AI 工具教程、包装感强的口播。来源：对标「Codex 包装视频自动剪辑动效」（只取风格特征，重新实现）。
- `console-grid` 暗场任务台：项目实操和多步教学。荧光绿标当前步骤，观看成品时撤下导航。
- `cream-etch` 可可奶油线稿：深可可底与奶油墨线，金色双框和书写标题。适合读书手记和答疑。
- `dispatch` 调度图解：角色分工和协作流程。暖白底配砖红批注，操作结束后回看分工。
- `editorial-serif` 文学社论：深墨绿底、金线描边卡片、米白字、金黄强调、宋体大标题，像一份讲究的杂志社论。适合观点、金句、人文话题。
- `evidence-sheet` 侧签实测：实测和选择建议。浅底横条展示数据，薄荷色提取当前证据。
- `film-noir` 黑白胶片：暗灰底、胶片颗粒和暗角、纯白字、一道血红强调。适合悬念开场、反转、"真相是……"类内容。
- `glass-gradient` 渐变玻璃（常用）：浅灰蓝底 + 左上淡蓝、右下淡粉两团柔光，半透明磨砂白卡、深蓝字。适合年轻向、潮流工具、产品发布。12-04 改：背景和「玻璃产品展示」版式一致。
- `handdrawn-notes` 手绘标注（常用）：纸面点阵、手写楷体、荧光笔、抖动线条。常用默认风格。
- `indigo-brass` 靛蓝黄铜：深靛底、黄铜金线与报刊衬线标题。适合档案、人物和历史叙述。
- `ink-pop` 粉黄网印：藕粉网点纸、黑墨字和柠檬黄色版，适合轻快的知识卡、练习和趣味挑战。
- `keynote` 发布会：纯黑舞台、大号白字、一圈柔和的彩色光晕、细描边卡片。适合产品发布、重大更新、金句收尾。
- `lime-studio` 青柠演播室：荧光青柠边带、深绿底和强对比圆角信息块。适合产品发布、测评和快节奏口播。
- `line-art` 黑金细线：黑底香槟金细线，干净克制的极简图解。适合概念图解、框架讲解。
- `mint-workbook` 薄荷方格：薄荷绿方格纸、深绿字、橙色批注和白色练习卡，适合跟读、例题和逐步演示。
- `mono-editorial` 黑白大版：暖白底、石墨压边、黑白反相面板和粗黑标题。适合操作演示、观点页和高对比知识讲解。
- `neo-brutal` 米白粗描边（常用）：米白点阵底、黑粗描边圆角卡 + 硬投影、荧光黄标题。原「黑黄粗描边」，12-04 改名。来源：对标拆解 01（只取风格特征，重新实现）。
- `neo-brutal-yellow` 黑黄粗描边：整屏荧光黄底、黑粗描边白卡 + 硬投影、粉色荧光笔。来源：对标拆解 01（只取风格特征，重新实现）。
- `peach-studio` 杏桃工作室（常用）：杏桃渐变底 + 点阵、磨砂浅杏卡片、四角裁切线、黑色超粗黑体压在倾斜橙胶带上、红色细线点缀，适合 AI 工具教程、动效包装、剪辑类内容。来源：对标拆解（只取风格特征，重新实现）。
- `prism-trim` 棱彩边框：深墨紫面、青紫双色边线和克制的冷色光带。适合技术图解、剪辑示意和产品机制说明。
- `red-metrics` 朱红数据板：暗朱红底、浅色表格和两档对比色，适合评分、进度、选型及交付复盘。
- `sandbox` 浅底推演：原理分解和过程推演。蓝黄绿固定区域，跟着同一对象看变化。
- `soft-clay` 黏土实验台：浅紫工作台、珊瑚色与柔软的立体压边。适合实物类比和趣味学习。
- `swiss` 瑞士排版（常用）：米灰底、黑字、一抹正红、细线方格、零装饰。适合干净的观点、数据、信息讲解。
- `warm-cinema` 暖纸电影感（常用）：米白暖纸 + 柔和暗角、衬线中文标题、单一橙色强调、细线卡片和黑色代码窗，适合全动画独白、经验分享、AI 方法讲解。来源：对标拆解（只取风格特征，重新实现）。
- `warm-notebook` 暖纸点点本：米白点点笔记本纸（和竖版录屏装饰框同一种纸）、衬线中文标题、单一橙色强调、细线卡片和黑色代码窗，适合全动画独白、经验分享、AI 方法讲解。由暖纸电影感改来（12-04 晚：从暖纸故事那版改成点点笔记本纸的背景）。
- `watercolor` 水彩（常用）：暖白纸、晕染色块、柔和蓝绿和橙、轻微抖动的手写线。适合温柔的情绪段、生活方式、读书分享。

## 音效（`sfx` 只能填这些名字）

打字声、哇呜、滴，提示音、球赛喝彩、打字机键盘敲击声2、鼠标单击、键盘打字（快）、Ding，可爱提示音、叮叮、嗖、关门、关门声、日本小风铃清脆悦耳声音效、敲玻璃窗音效、键盘打字长音效2、啵1、手机打字声音、闪光 魔法音效、地铁驶入隧道后轮子的音效、鼠标敲击声、咔嚓，拍照声1、闪闪发光音效、闪亮登场音效、手机按快门的声音、突然、男声急喘气、带有紧张感的转场音效、心跳、突然加速、安静的街道附近的噪音、按下按钮 咔哒 开关音、空荡的走廊脚步声、bye、嘟咚，提示音1、女生说拜拜的声音、萌娃，拜拜、获取能源、叮、任务完成、唰、书本翻页声、拍照声1、提示音、嗖、弹出1、叮，关注，点赞、Woosh、想到好点子

## 标题样式（`visual.title.preset`）

常用：botoffice、botoffice-night、handdrawn-notes、swiss、neo-brutal、warm-cinema、watercolor、glass-gradient、peach-studio

全部：砖红批注、青玉结论、青柠进度、蓝墨分区、荧光便签、综艺描边、手帐描边、撞色描边、常用·新青年体+云朵、常用·抖音美好体+爱心、瑞士红条、暖纸宋体、玻璃白卡、杏桃圆体、水彩文楷、黄底黑字、黄色手写大字、黄字粗衬线、重点词、重点词·无动画、夜幕白宋、蓝光选区、墨绿金签、剪贴黄签、薄荷题签、黑金字幕、几何蓝标

## 录屏圈注（`visual.annotate`）

redpen 红笔、marker 荧光笔、sticky 便利贴、tape 和纸胶带、badge 序号徽章、scribble 涂鸦、bracket 括号、spotlight 聚光灯
