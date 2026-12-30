# 版式目录（自动生成，勿手改）

**配画面先看 `layout_guide.md`（按句子意图挑版式）**，这里查变量。写导演稿时 `visual.layout` 只能填下面的英文名；`visual.data` 的键只能用该版式列出的变量 id。
值是数组 / 对象的变量，直接写 JSON（不要写成字符串）。`bg` 一般不填（工作台自己定）。

共 816 个版式、33 个风格包。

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

### data-story（折线趋势）
- `title`：标题　默认：`Apex Dashboard 下载量`
- `points`：数据 JSON：[{x, y}]，4–12 个　默认：`[{"x": "1月", "y": 3}, {"x": "3月", "y": 8}, {"x": "5月", "y": 15}, {"x": "7月", "y": 26}, {"x": "9月", "y": 41}, {"x": "11月", "y": 68}]`
- `unit`：单位（显示在最后一个点）　默认：`K`
- `notes`：标注 JSON：[{at: 第几个点(从1数), text}]　默认：`[{"at": 3, "text": "上了插件市场首页"}, {"at": 6, "text": "出了视频教程"}]`
- 用途：一条折线讲涨跌，标出拐点　例句：「粉丝在第三个月突然涨起来，就是因为这条视频。」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/data-story/examples/apex-growth.json`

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

### dot-bridge（圆点接力转场）
- `previous`：上段关键词，8 字内　默认：`怎么选书`
- `next`：下段关键词，8 字内　默认：`怎么读完`
- 用途：用一个圆点扩散成点阵，再收进下一段标题。适合两个短概念之间的节奏切换　例句：「说完怎么选书，再说怎么读。」（意图：转场 / 章节切换、节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/dot-bridge/examples/demo.json`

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

### effects-attention-indicators（注意力指示组合）
- `props`：可编辑数据（JSON）　默认：`{"title": "让观众看这里"}`
- 用途：注意力指示组合，文字与数据可在 props 中编辑　例句：「注意力指示组合」（意图：证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/effects-attention-indicators/examples/editable.json`

### effects-bar-chart-race（动态排名条形图）
- `props`：可编辑的 JSON 数据　默认：`{"title": "每周阅读时长", "ticks": ["第 1 周", "第 2 周", "第 3 周", "第 4 周", "第 5 周", "第 6 周"], "series": [{"label": "原著", "color": "#4cc9f0", "values": [18, 21, 28, 36…`
- 用途：动态排名条形图，通过 props 改示例数据　例句：「每周阅读时长」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/effects-bar-chart-race/examples/editable.json`

### effects-bubble-pack（圆团占比图）
- `props`：可编辑数据（JSON）　默认：`{"title": "阅读时间分配", "subtitle": "面积代表相对份额"}`
- 用途：圆团占比图，文字与数据可在 props 中编辑　例句：「圆团占比图」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/effects-bubble-pack/examples/editable.json`

### effects-bullet-pop-list（要点逐条弹入）
- `props`：可编辑的 JSON 数据　默认：`{"title": "读原文的三个动作", "kicker": "阅读方法", "items": [{"text": "先连读", "note": "先找主语和动作"}, {"text": "再回看", "note": "标出影响理解的词"}, {"text": "试着复述", "note": "用自己的话讲一遍…`
- 用途：要点逐条弹入，通过 props 改示例数据　例句：「读原文的三个动作」（意图：列清单 / 盘点几个）
- 示例：`motion/templates/effects-bullet-pop-list/examples/editable.json`

### effects-chapter-divider（章节合页）
- `props`：可编辑的 JSON 数据　默认：`{"number": "02", "title": "进入下一章", "subtitle": "从理解到复述"}`
- 用途：章节合页，通过 props 改示例数据　例句：「进入下一章」（意图：转场 / 章节切换）
- 示例：`motion/templates/effects-chapter-divider/examples/editable.json`

### effects-char-drop-spring（字符落下回弹）
- `props`：可编辑的 JSON 数据　默认：`{"text": "起跑", "eyebrow": "本期练习"}`
- 用途：字符落下回弹，通过 props 改示例数据　例句：「None」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-char-drop-spring/examples/editable.json`

### effects-checklist-ticks（清单逐项打勾）
- `props`：可编辑的 JSON 数据　默认：`{"title": "保存前检查", "items": ["素材来源已记录", "字幕与画面同步", "导出尺寸符合要求", "片尾信息已更新"]}`
- 用途：清单逐项打勾，通过 props 改示例数据　例句：「保存前检查」（意图：列清单 / 盘点几个）
- 示例：`motion/templates/effects-checklist-ticks/examples/editable.json`

### effects-chord-diagram（弦带关系图）
- `props`：可编辑数据（JSON）　默认：`{"title": "用户接下来去了哪里", "subtitle": "弦带表示不同入口的流量关系"}`
- 用途：弦带关系图，文字与数据可在 props 中编辑　例句：「弦带关系图」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/effects-chord-diagram/examples/editable.json`

### effects-cinematic-tech-intro（科技字标开场）
- `props`：可编辑数据（JSON）　默认：`{"title": "FIELD NOTES", "subtitle": "从观察到记录"}`
- 用途：科技字标开场，文字与数据可在 props 中编辑　例句：「科技字标开场」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-cinematic-tech-intro/examples/editable.json`

### effects-count-up-stat（关键数字递增）
- `props`：可编辑的 JSON 数据　默认：`{"label": "已完成的阅读笔记", "caption": "截至本周", "value": 128, "prefix": "", "suffix": " 条"}`
- 用途：关键数字递增，通过 props 改示例数据　例句：「已完成的阅读笔记」（意图：一个关键数字）
- 示例：`motion/templates/effects-count-up-stat/examples/editable.json`

### effects-countdown-leader（胶片倒数场记）
- `props`：可编辑的 JSON 数据　默认：`{"from": 3, "finalWord": "开录", "grain": false}`
- 用途：胶片倒数场记，通过 props 改示例数据　例句：「None」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-countdown-leader/examples/editable.json`

### effects-css-card-flip（空间双面翻卡）
- `props`：可编辑的 JSON 数据　默认：`{"front": {"eyebrow": "修改前", "title": "逐字查词", "body": "读一句停一次"}, "back": {"eyebrow": "修改后", "title": "先读完一段", "body": "保留理解所需的线索"}}`
- 用途：空间双面翻卡，通过 props 改示例数据　例句：「None」（意图：二选一对比 / 前后变化）
- 示例：`motion/templates/effects-css-card-flip/examples/editable.json`

### effects-device-rise（设备立体升起）
- `props`：可编辑数据（JSON）　默认：`{"headline": "亮相", "subhead": "打开移动阅读新视角"}`
- 用途：设备立体升起，文字与数据可在 props 中编辑　例句：「设备立体升起」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/effects-device-rise/examples/editable.json`

### effects-donut-progress（环形进度组）
- `title`：图表标题　默认：`本周输入进度`
- `items`：指标数组，每项为名称与 0 至 100 数值　默认：`[["阅读", 82], ["听力", 64], ["复盘", 40]]`
- 用途：多指标完成率并排揭晓　例句：「本周输入进度」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/effects-donut-progress/examples/custom.json`

### effects-extruded-text（立体厚字摇摆）
- `props`：可编辑的 JSON 数据　默认：`{"text": "立体", "caption": "文字在空间中转动"}`
- 用途：立体厚字摇摆，通过 props 改示例数据　例句：「None」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-extruded-text/examples/editable.json`

### effects-force-network（力导向关系网络）
- `props`：可编辑数据（JSON）　默认：`{"title": "模块关联图", "subtitle": "连线表示依赖关系"}`
- 用途：力导向关系网络，文字与数据可在 props 中编辑　例句：「力导向关系网络」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/effects-force-network/examples/editable.json`

### effects-freeze-trail（文字时间拖影）
- `props`：可编辑数据（JSON）　默认：`{"word": "GO", "caption": "一帧快照接续另一帧"}`
- 用途：文字时间拖影，文字与数据可在 props 中编辑　例句：「文字时间拖影」（意图：节奏点 / 调侃 / 情绪起伏）
- 示例：`motion/templates/effects-freeze-trail/examples/editable.json`

### effects-glitch-text（文字错色抖动）
- `props`：可编辑数据（JSON）　默认：`{"text": "SIGNAL", "subtitle": "信号正恢复"}`
- 用途：文字错色抖动，文字与数据可在 props 中编辑　例句：「文字错色抖动」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-glitch-text/examples/editable.json`

### effects-gradient-text-sweep（流动渐变标题）
- `props`：可编辑的 JSON 数据　默认：`{"title": "渐变", "subtitle": "色带扫过字面"}`
- 用途：流动渐变标题，通过 props 改示例数据　例句：「渐变」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-gradient-text-sweep/examples/editable.json`

### effects-headline-highlight（报纸标题划重点）
- `props`：可编辑的 JSON 数据　默认：`{"kicker": "读原文", "headline": [{"text": "先找主句", "highlight": true}, {"text": "，再读修饰部分", "highlight": false}], "byline": "阅读练习", "meta": "本期示例"}`
- 用途：报纸标题划重点，通过 props 改示例数据　例句：「None」（意图：证据 / 辟谣 / 核对 / 揭秘）
- 示例：`motion/templates/effects-headline-highlight/examples/editable.json`

### effects-kinetic-word-reveal（短词错拍入场）
- `props`：可编辑的 JSON 数据　默认：`{"words": ["读懂", "再", "复述"]}`
- 用途：短词错拍入场，通过 props 改示例数据　例句：「None」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-kinetic-word-reveal/examples/editable.json`

### effects-line-chart-draw（折线随时间描出）
- `props`：可编辑的 JSON 数据　默认：`{"title": "近六周阅读量", "labels": ["一", "二", "三", "四", "五", "六"], "values": [8, 12, 10, 17, 23, 28], "unit": "页"}`
- 用途：折线随时间描出，通过 props 改示例数据　例句：「近六周阅读量」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/effects-line-chart-draw/examples/editable.json`

### effects-metaball-goo（液态圆团融合）
- `props`：可编辑数据（JSON）　默认：`{"title": "聚合", "caption": "多个节点汇向同一中心"}`
- 用途：液态圆团融合，文字与数据可在 props 中编辑　例句：「液态圆团融合」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/effects-metaball-goo/examples/editable.json`

### effects-orbit-system（多层轨道运行）
- `props`：可编辑数据（JSON）　默认：`{"bodies": [{"name": "内环", "color": "#77A8E9", "radius": 206, "size": 30, "speed": 2.6, "phase": 0.4}, {"name": "外环", "color": "#F4BA62", "radius": 422, "siz…`
- 用途：多层轨道运行，文字与数据可在 props 中编辑　例句：「多层轨道运行」（意图：框架 / 层级 / 组成 / 原理）
- 示例：`motion/templates/effects-orbit-system/examples/editable.json`

### effects-parallax-layers（多层景深视差）
- `props`：可编辑数据（JSON）　默认：`{"title": "DEPTH", "subtitle": "视觉距离随镜头平移"}`
- 用途：多层景深视差，文字与数据可在 props 中编辑　例句：「多层景深视差」（意图：讲故事 / 场景 / 人物）
- 示例：`motion/templates/effects-parallax-layers/examples/editable.json`

### effects-particle-field（粒子氛围场）
- `props`：可编辑数据（JSON）　默认：`{"title": "NIGHT", "subtitle": "微光随空间漂移"}`
- 用途：粒子氛围场，文字与数据可在 props 中编辑　例句：「粒子氛围场」（意图：讲故事 / 场景 / 人物）
- 示例：`motion/templates/effects-particle-field/examples/editable.json`

### effects-quote-slam（引言逐行入场）
- `props`：可编辑的 JSON 数据　默认：`{"quote": "把复杂的问题\n拆成可验证的小步。", "author": "创作手记", "role": "第 2 章"}`
- 用途：引言逐行入场，通过 props 改示例数据　例句：「None」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/effects-quote-slam/examples/editable.json`

### effects-sankey-flow（双列桑基流）
- `title`：图表标题　默认：`新读者从哪来，读到哪`
- `left`：来源名称数组　默认：`["搜索", "推荐", "社群"]`
- `right`：去向名称数组　默认：`["入门文章", "进阶文章", "收藏待读"]`
- `matrix`：按来源排列的非负数矩阵，每列对应一个去向　默认：`[[38, 11, 6], [14, 13, 14], [5, 8, 12]]`
- 用途：显示来源如何分流到不同去向　例句：「新读者从哪来，读到哪」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/effects-sankey-flow/examples/custom.json`

### effects-split-flap-board（机械看板翻字）
- `props`：可编辑的 JSON 数据　默认：`{"title": "发车预告", "rows": [{"label": "09:15", "value": "NORTH"}, {"label": "10:40", "value": "SOUTH"}, {"label": "12:05", "value": "EAST"}]}`
- 用途：机械看板翻字，通过 props 改示例数据　例句：「发车预告」（意图：新闻 / 资讯 / 发布）
- 示例：`motion/templates/effects-split-flap-board/examples/editable.json`

### effects-stat-slam（数字撞入落版）
- `props`：可编辑的 JSON 数据　默认：`{"stat": "73%", "context": "本周复习完成率", "source": "来源为自建示例数据"}`
- 用途：数字撞入落版，通过 props 改示例数据　例句：「None」（意图：一个关键数字）
- 示例：`motion/templates/effects-stat-slam/examples/editable.json`

### effects-step-progress（流程节点依次点亮）
- `props`：可编辑的 JSON 数据　默认：`{"title": "从录制到成片", "steps": [{"label": "录制", "detail": "保留原始素材"}, {"label": "粗剪", "detail": "先定叙事顺序"}, {"label": "包装", "detail": "补字幕和动效"}, {"label": "导出", …`
- 用途：流程节点依次点亮，通过 props 改示例数据　例句：「从录制到成片」（意图：流程 / 步骤 / 工作流）
- 示例：`motion/templates/effects-step-progress/examples/editable.json`

### effects-streamgraph（河流趋势图）
- `props`：可编辑数据（JSON）　默认：`{"title": "团队投入随时间变化", "subtitle": "色带厚度表示各项用量"}`
- 用途：河流趋势图，文字与数据可在 props 中编辑　例句：「河流趋势图」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/effects-streamgraph/examples/editable.json`

### effects-subscribe-button（关注按钮反馈）
- `props`：可编辑数据（JSON）　默认：`{"channel": "阅读手记", "subscribers": "每周更新", "label": "关注", "subscribedLabel": "已关注"}`
- 用途：关注按钮反馈，文字与数据可在 props 中编辑　例句：「关注按钮反馈」（意图：引导关注 / 导流 / 下期）
- 示例：`motion/templates/effects-subscribe-button/examples/editable.json`

### effects-sunburst-rings（旭日分层图）
- `title`：图表标题　默认：`输入时间花在哪`
- `groups`：分组数组，每组为名称与子项数组，子项为名称和正数　默认：`[["听力", [["访谈", 35], ["播客", 30]]], ["阅读", [["新闻", 20], ["原著", 15]]]]`
- 用途：分解总量与二级分类的占比　例句：「输入时间花在哪」（意图：数据趋势 / 占比 / 排名 / 规模）
- 示例：`motion/templates/effects-sunburst-rings/examples/custom.json`

### effects-text-mask-reveal（字内流光遮罩）
- `props`：可编辑的 JSON 数据　默认：`{"title": "光影", "caption": "从字形里看见流动"}`
- 用途：字内流光遮罩，通过 props 改示例数据　例句：「光影」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-text-mask-reveal/examples/editable.json`

### effects-text-scramble（字符扰动复原）
- `props`：可编辑的 JSON 数据　默认：`{"text": "READ", "subtitle": "替换字符后还原原字"}`
- 用途：字符扰动复原，通过 props 改示例数据　例句：「None」（意图：开场钩子 / 片名）
- 示例：`motion/templates/effects-text-scramble/examples/editable.json`

### effects-typewriter-terminal（终端命令逐行打出）
- `props`：可编辑的 JSON 数据　默认：`{"lines": [{"prompt": ">", "text": "open workspace", "color": "#f2f2f4"}, {"text": "workspace ready", "color": "#82eed6"}, {"prompt": ">", "text": "load note…`
- 用途：终端命令逐行打出，通过 props 改示例数据　例句：「None」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/effects-typewriter-terminal/examples/editable.json`

### effects-versus-table（双列对照揭示）
- `props`：可编辑的 JSON 数据　默认：`{"title": "泛读和精读", "kicker": "两种输入方式", "left": {"heading": "泛读", "rows": ["快速浏览", "抓大意", "允许跳词"], "color": "#ff5c39", "good": false}, "right": {"heading": "精…`
- 用途：双列对照揭示，通过 props 改示例数据　例句：「泛读和精读」（意图：二选一对比 / 前后变化）
- 示例：`motion/templates/effects-versus-table/examples/editable.json`

### effects-viz-gallery--area（图解 · Area chart）
- `source`：图解数据 (EDD)　默认：`viz area "Storage Used" {
  yTitle: "TB"
  item "2021" 14
  item "2022" 22
  item "2023" 31
  item "2024" 52
  item "2025" 78
}`
- 用途：Area chart，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--balance（图解 · Balance）
- `source`：图解数据 (EDD)　默认：`viz balance "Work-Life Balance" {
  side "Career Growth" {
    item "Promotions" { icon: trend-up }
    item "Learning" { icon: book }
  }
  side "Personal W…`
- 用途：Balance，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--bar（图解 · Bar chart）
- `source`：图解数据 (EDD)　默认：`viz bar "Revenue by Quarter" {
  yTitle: "Revenue ($k)"
  item "Q1" 120
  item "Q2" 180
  item "Q3" 150
  item "Q4" 240
}`
- 用途：Bar chart，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--bar-horizontal（图解 · Bar — horizontal）
- `source`：图解数据 (EDD)　默认：`viz bar-horizontal "Team Capacity" {
  item "Engineering" 34 { icon: gear }
  item "Design" 12 { icon: heart }
  item "Marketing" 18 { icon: megaphone }
  it…`
- 用途：Bar — horizontal，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--bottleneck（图解 · Bottleneck）
- `source`：图解数据 (EDD)　默认：`viz bottleneck "Review Bottleneck" {
  in: "30 PRs/week"
  out: "8 merged"
  neck: "Two reviewers"
}`
- 用途：Bottleneck，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--bridge（图解 · Bridge）
- `source`：图解数据 (EDD)　默认：`viz bridge "Migration Plan" {
  from "Legacy stack" "Monolith on VMs"
  to "New platform" "Services on Kubernetes"
  item "Extract auth"
  item "Move billing…`
- 用途：Bridge，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：原因分析 / 推导 / 拆问题）

### effects-viz-gallery--bullet-chart（图解 · Bullet chart）
- `source`：图解数据 (EDD)　默认：`viz bullet-chart "Q3 Scorecard" {
  kpi "Revenue" 74 90
  kpi "NPS" 61 55
  kpi "Uptime" 99.5 99.9
  kpi "Hiring" 6 10
}`
- 用途：Bullet chart，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--bullseye（图解 · Bullseye）
- `source`：图解数据 (EDD)　默认：`viz bullseye "Target Market" {
  item "Addressable market" "Everyone who could buy" { icon: globe }
  item "Serviceable market" "Who we can reach today" { ic…`
- 用途：Bullseye，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--business-model-canvas（图解 · Business Model Canvas）
- `source`：图解数据 (EDD)　默认：`viz business-model-canvas "EDodo, Inc." {
  partners { item "Cloud provider"; item "Design agencies" }
  activities { item "Engine development"; item "Commun…`
- 用途：Business Model Canvas，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--challenges（图解 · Challenges）
- `source`：图解数据 (EDD)　默认：`viz challenges "Path to Launch" {
  from "Prototype" "Works on my machine"
  to "Production" "Reliable for everyone"
  item "Security review" "Close the audi…`
- 用途：Challenges，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：原因分析 / 推导 / 拆问题）

### effects-viz-gallery--clouds（图解 · Clouds）
- `source`：图解数据 (EDD)　默认：`viz clouds "What We Heard" {
  item "Onboarding is confusing" { icon: warning }
  item "Docs are loved" { icon: heart }
  item "Pricing feels fair" { icon: d…`
- 用途：Clouds，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--converge（图解 · Converge）
- `source`：图解数据 (EDD)　默认：`viz converge "Strategy Inputs" {
  item "Customer interviews" { icon: chat }
  item "Usage analytics" { icon: chart }
  item "Market research" { icon: search…`
- 用途：Converge，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--cycle（图解 · Cycle）
- `source`：图解数据 (EDD)　默认：`viz cycle "Build-Measure-Learn" {
  item "Build" "Ship the smallest useful slice" { icon: gear }
  item "Measure" "Watch real usage, not opinions" { icon: ch…`
- 用途：Cycle，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：流程 / 步骤 / 工作流）

### effects-viz-gallery--decision（图解 · Decision）
- `source`：图解数据 (EDD)　默认：`viz decision "Where should we deploy?" {
  item "Cloud" "Fastest to start, elastic scale" { icon: cloud }
  item "On-prem" "Full control, higher ops load" { …`
- 用途：Decision，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--decision-tree（图解 · Decision tree）
- `source`：图解数据 (EDD)　默认：`viz decision-tree "Should we build it?" {
  item "Build or buy?" {
    item "Core to product?" { when: "build" } {
      item "Build in-house" { when: "yes",…`
- 用途：Decision tree，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--dialogue（图解 · Dialogue）
- `source`：图解数据 (EDD)　默认：`viz dialogue "Discovery Call" {
  a: "Customer"
  b: "Sales"
  msg "We spend hours copying data between tools." { speaker: a }
  msg "What would change if th…`
- 用途：Dialogue，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--diverge（图解 · Diverge）
- `source`：图解数据 (EDD)　默认：`viz diverge "How might we grow?" {
  item "New markets" "Expand geographically" { icon: globe }
  item "New products" "Adjacent use cases" { icon: bulb }
  i…`
- 用途：Diverge，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--domino（图解 · Domino）
- `source`：图解数据 (EDD)　默认：`viz domino "How the Outage Spread" {
  item "Config typo" "Deployed on Friday"
  item "Cache stampede"
  item "API brownout"
  item "Checkout down" "43 minut…`
- 用途：Domino，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：原因分析 / 推导 / 拆问题）

### effects-viz-gallery--drop-off（图解 · Drop-off）
- `source`：图解数据 (EDD)　默认：`viz drop-off "Signup Funnel Loss" {
  item "Visit" 100 { icon: eye }
  item "Sign up" 42 { icon: user }
  item "Activate" 18 { icon: check }
}`
- 用途：Drop-off，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--dumbbell-horizontal（图解 · Dumbbell — horizontal）
- `source`：图解数据 (EDD)　默认：`viz dumbbell-horizontal "Goal Progress" {
  item "Docs coverage" 80 "80%"
  item "Test coverage" 65 "65%"
  item "Accessibility" 90 "90%"
  item "Performance…`
- 用途：Dumbbell — horizontal，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--dumbbell-vertical（图解 · Dumbbell — vertical）
- `source`：图解数据 (EDD)　默认：`viz dumbbell-vertical "Year over Year" {
  item "Speed Score" "+15%" { icon: rocket, detail: "Increased from 70 to 85." }
  item "Retention" "+8%" { icon: he…`
- 用途：Dumbbell — vertical，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--ecosystem（图解 · Ecosystem）
- `source`：图解数据 (EDD)　默认：`viz ecosystem "Platform" {
  center "EDodo Core" { icon: gear }
  ring "Builders" {
    item "Plugin devs" { icon: wrench }
    item "Template authors" { ico…`
- 用途：Ecosystem，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--fishbone（图解 · Fishbone）
- `source`：图解数据 (EDD)　默认：`viz fishbone "Why Releases Slip" {
  bone "People" { item "Training gaps"; item "Turnover" }
  bone "Process" { item "No code review"; item "Manual QA" }
  b…`
- 用途：Fishbone，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：原因分析 / 推导 / 拆问题）

### effects-viz-gallery--flowchart（图解 · Flowchart）
- `source`：图解数据 (EDD)　默认：`viz flowchart "Content Publishing" {
  direction: right
  item "Draft" "Outline, then a first pass" { icon: doc }
  item "Review" "Editor and one peer" { ico…`
- 用途：Flowchart，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：流程 / 步骤 / 工作流）

### effects-viz-gallery--flywheel（图解 · Flywheel）
- `source`：图解数据 (EDD)　默认：`viz flywheel "Marketplace Flywheel" {
  center: "Growth"
  item "More sellers" { icon: users }
  item "More selection" { icon: star }
  item "More buyers" { …`
- 用途：Flywheel，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--funnel（图解 · Funnel）
- `source`：图解数据 (EDD)　默认：`viz funnel "Sales Funnel" {
  input: "Potential customers"
  output: "Closed deals"
  item "Awareness" 5000
  item "Interest" 1800
  item "Evaluation" 420
  …`
- 用途：Funnel，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--gantt（图解 · Gantt）
- `source`：图解数据 (EDD)　默认：`viz gantt "Release Plan" {
  scale: ["Wk 1", "Wk 2", "Wk 3", "Wk 4", "Wk 5", "Wk 6"]
  deadline: 5
  task "Design" 0 1.5
  task "Build" 1 3.5
  task "QA" 3 4…`
- 用途：Gantt，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：流程 / 步骤 / 工作流）

### effects-viz-gallery--gauge（图解 · Gauge）
- `source`：图解数据 (EDD)　默认：`viz gauge "System Health" {
  value: 87
  label: "Uptime score"
}`
- 用途：Gauge，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--head-thoughts（图解 · Head thoughts）
- `source`：图解数据 (EDD)　默认：`viz head-thoughts "Inside the Customer's Head" {
  who: "Your customer"
  item "Will this save me time?" { icon: clock }
  item "Can I trust it?" { icon: shi…`
- 用途：Head thoughts，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--heatmap（图解 · Heatmap）
- `source`：图解数据 (EDD)　默认：`viz heatmap "Incidents per Service" {
  cols: ["Q1", "Q2", "Q3", "Q4"]
  row "API" [3, 5, 2, 1]
  row "Web" [1, 2, 1, 0]
  row "Billing" [4, 6, 5, 2]
  row "…`
- 用途：Heatmap，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--hex-cluster（图解 · Hex cluster）
- `source`：图解数据 (EDD)　默认：`viz hex-cluster "What makes a healthy team" {
  center "Team Health" { icon: heart }
  item "Clarity" { icon: target }
  item "Trust" { icon: handshake }
  i…`
- 用途：Hex cluster，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--hole（图解 · Hole）
- `source`：图解数据 (EDD)　默认：`viz hole "Technical Debt Trap" {
  pit: "Shortcuts"
  ladder: "Refactor sprints"
  caption: "Every shortcut digs it deeper"
}`
- 用途：Hole，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--iceberg（图解 · Iceberg）
- `source`：图解数据 (EDD)　默认：`viz iceberg "Project Effort" {
  above "The demo" "What stakeholders see" { icon: eye }
  below "Testing & hardening" "Edge cases, monitoring, rollback"
  be…`
- 用途：Iceberg，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--impact（图解 · Impact）
- `source`：图解数据 (EDD)　默认：`viz impact "Faster Releases" {
  cause "Weekly ship cadence" { icon: rocket }
  item "Happier customers" "Fixes land in days, not months" { icon: heart }
  i…`
- 用途：Impact，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--journey（图解 · Journey）
- `source`：图解数据 (EDD)　默认：`viz journey "User Journey" {
  item "Discover" "Finds us via search or a friend"
  item "Try" "Signs up for the free tier"
  item "Adopt" "Invites the team, …`
- 用途：Journey，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：流程 / 步骤 / 工作流）

### effects-viz-gallery--kanban（图解 · Kanban）
- `source`：图解数据 (EDD)　默认：`viz kanban "Sprint 12" {
  column "To do" {
    item "Rate limiting"
    item "Billing webhooks"
    item "Dark mode"
  }
  column "Doing" {
    item "Checko…`
- 用途：Kanban，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：流程 / 步骤 / 工作流）

### effects-viz-gallery--key-ideas（图解 · Key ideas）
- `source`：图解数据 (EDD)　默认：`viz key-ideas "Retreat Themes" {
  item "Focus" "Fewer projects, finished properly"
  item "Craft" "Raise the quality bar everywhere"
  item "Speed" "Ship we…`
- 用途：Key ideas，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--lens（图解 · Lens）
- `source`：图解数据 (EDD)　默认：`viz lens "Research Focus" {
  item "Interviews" { icon: chat }
  item "Surveys" { icon: doc }
  item "Analytics" { icon: chart }
  output "Insight report" { …`
- 用途：Lens，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--lighthouse（图解 · Lighthouse）
- `source`：图解数据 (EDD)　默认：`viz lighthouse "Compliance Guidance" {
  ship: "Launch plan"
  item "Data residency" "EU hosting required"
  item "Audit gaps" "SOC 2 evidence missing"
  ite…`
- 用途：Lighthouse，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--line（图解 · Line chart）
- `source`：图解数据 (EDD)　默认：`viz line "Active Users" {
  yTitle: "Users"
  xTitle: "Month"
  item "Jan" 1200
  item "Feb" 1350
  item "Mar" 1600
  item "Apr" 1580
  item "May" 1900
  ite…`
- 用途：Line chart，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--list（图解 · List）
- `source`：图解数据 (EDD)　默认：`viz list "Core Values" {
  item "Ship it" "Progress over polish theater" { icon: rocket }
  item "Own it" "No one else is coming" { icon: user }
  item "Say …`
- 用途：List，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--magnet（图解 · Magnet）
- `source`：图解数据 (EDD)　默认：`viz magnet "Why Devs Stay" {
  label: "Developer experience"
  item "Fast CI" { icon: rocket }
  item "Clear docs" { icon: book }
  item "Small PRs" { icon: …`
- 用途：Magnet，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--milestone-path（图解 · Milestone path）
- `source`：图解数据 (EDD)　默认：`viz milestone-path "Road to Launch" {
  item "Prototype" "Q1 — clickable demo"
  item "Private beta" "Q2 — 20 design partners"
  item "Pricing" "Q3 — packagi…`
- 用途：Milestone path，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--mindmap（图解 · Mindmap）
- `source`：图解数据 (EDD)　默认：`viz mindmap "Product Launch" {
  item "Marketing" { item "Landing page"; item "Email campaign"; item "Social posts" }
  item "Engineering" { item "Feature fr…`
- 用途：Mindmap，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--mindmap-horizontal（图解 · Mindmap — horizontal）
- `source`：图解数据 (EDD)　默认：`viz mindmap-horizontal "Docs Site Map" {
  item "Getting started" { item "Install"; item "First diagram" }
  item "Language" { item "Nodes & edges"; item "St…`
- 用途：Mindmap — horizontal，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--mindmap-left（图解 · Mindmap — left）
- `source`：图解数据 (EDD)　默认：`viz mindmap-left "Where Bugs Come From" {
  item "Unclear specs" { item "Unwritten assumptions"; item "Late scope changes" }
  item "Thin tests" { item "Unte…`
- 用途：Mindmap — left，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--mindmap-right（图解 · Mindmap — right）
- `source`：图解数据 (EDD)　默认：`viz mindmap-right "Onboarding Plan" {
  item "Week 1" { item "Laptop + accounts"; item "Meet the team"; item "Ship a typo fix" }
  item "Month 1" { item "Own…`
- 用途：Mindmap — right，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--mindmap-vertical（图解 · Mindmap — vertical）
- `source`：图解数据 (EDD)　默认：`viz mindmap-vertical "Engineering Org" {
  item "Platform" { item "Runtime"; item "Data" }
  item "Product" { item "Web"; item "Mobile" }
  item "Quality" { …`
- 用途：Mindmap — vertical，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--okr（图解 · OKR）
- `source`：图解数据 (EDD)　默认：`viz okr "Objective: Best-loved dev tool" {
  kr "NPS above 60" 0.72
  kr "P95 latency under 200ms" 0.45
  kr "10k weekly active teams" 0.31
}`
- 用途：OKR，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--performance（图解 · Performance）
- `source`：图解数据 (EDD)　默认：`viz performance "Quarterly KPIs" {
  summary: "All three programs are trending above target."
  item "Uptime" 99 "Rolling 90-day availability" { icon: shield…`
- 用途：Performance，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--personas（图解 · Personas）
- `source`：图解数据 (EDD)　默认：`viz personas "The Launch Team" {
  item "The Builder" "Ships fast, hates meetings" { pose: confident, prop: wrench }
  item "The Skeptic" "Asks the hard ques…`
- 用途：Personas，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--pestel（图解 · PESTEL）
- `source`：图解数据 (EDD)　默认：`viz pestel "Market Environment" {
  item "Political" "Trade policy shifts" { item "Tariff changes" }
  item "Economic" "Rate environment" { item "Consumer sp…`
- 用途：PESTEL，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--pie（图解 · Pie chart）
- `source`：图解数据 (EDD)　默认：`viz pie "Market Share" {
  item "Alpha" 45
  item "Beta" 30
  item "Gamma" 15
  item "Others" 10
}`
- 用途：Pie chart，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--pillar（图解 · Pillar）
- `source`：图解数据 (EDD)　默认：`viz pillar "Company Pillars" {
  mission: "A product people trust"
  item "Trust" "Security and reliability first" { icon: shield }
  item "Craft" "Quality i…`
- 用途：Pillar，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--podium（图解 · Podium）
- `source`：图解数据 (EDD)　默认：`viz podium "Hackathon Winners" {
  item "Team Rocket" { icon: trophy }
  item "Null Pointers" { icon: medal }
  item "Bit Crushers" { icon: medal }
}`
- 用途：Podium，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--porters（图解 · Porter's Five Forces）
- `source`：图解数据 (EDD)　默认：`viz porters "Industry Forces" {
  item "Rivalry" "Many similar competitors" { icon: users }
  item "New entrants" "Low barriers to entry" { icon: rocket }
  …`
- 用途：Porter's Five Forces，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--pricing-tiers（图解 · Pricing tiers）
- `source`：图解数据 (EDD)　默认：`viz pricing-tiers "Plans" {
  period: "/mo"
  tier "Starter" 0 {
    item "3 projects"
    item "Community support"
  }
  tier "Pro" 29 { highlight: true
   …`
- 用途：Pricing tiers，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--prism（图解 · Prism）
- `source`：图解数据 (EDD)　默认：`viz prism "One Strategy, Many Wins" {
  input "Platform bet" { icon: diamond }
  item "Faster features" { icon: rocket }
  item "Lower costs" { icon: dollar …`
- 用途：Prism，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--problem-solution（图解 · Problem / solution）
- `source`：图解数据 (EDD)　默认：`viz problem-solution "Support Overload" {
  problem "Ticket backlog" "400 open tickets, 3-day replies"
  solution "Self-serve help center"
  outcome "Faster …`
- 用途：Problem / solution，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：原因分析 / 推导 / 拆问题）

### effects-viz-gallery--pros-and-cons（图解 · Pros and cons）
- `source`：图解数据 (EDD)　默认：`viz pros-and-cons "Remote Work" {
  pro "No commute time"
  pro "Global talent pool"
  pro "Lower office costs"
  pro "Flexible schedules"
  con "Harder to o…`
- 用途：Pros and cons，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--pyramid（图解 · Pyramid）
- `source`：图解数据 (EDD)　默认：`viz pyramid "Brand Pyramid" {
  item "Essence" "One promise"
  item "Personality" "How we sound and feel"
  item "Benefits" "What customers get"
  item "Attr…`
- 用途：Pyramid，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--quadrant（图解 · Quadrant）
- `source`：图解数据 (EDD)　默认：`viz quadrant "Prioritization" {
  xLabels: ["Not urgent", "Urgent"]
  yLabels: ["Not important", "Important"]
  item "Schedule" "Plan deliberately" { icon: c…`
- 用途：Quadrant，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--quote（图解 · Quote）
- `source`：图解数据 (EDD)　默认：`viz quote "The best way to predict the future is to invent it." {
  by: "Alan Kay"
  pose: presenting
}`
- 用途：Quote，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：列清单 / 盘点几个）

### effects-viz-gallery--race（图解 · Race）
- `source`：图解数据 (EDD)　默认：`viz race "Market Race" {
  item "Us" "38% share, up 6 pts" 78
  item "Competitor X" "31% share, flat" 61
}`
- 用途：Race，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--radar（图解 · Radar）
- `source`：图解数据 (EDD)　默认：`viz radar "Platform Assessment" {
  axis "Security"
  axis "Performance"
  axis "Docs"
  axis "Ecosystem"
  axis "DX"
  series "Today" [3, 4, 2, 3, 2]
  seri…`
- 用途：Radar，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--relationship（图解 · Relationship）
- `source`：图解数据 (EDD)　默认：`viz relationship "Product Ecosystem" {
  center "Platform" { icon: home }
  item "Mobile app" { icon: phone }
  item "API" { icon: gear }
  item "Marketplace…`
- 用途：Relationship，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--roadmap-lanes（图解 · Roadmap lanes）
- `source`：图解数据 (EDD)　默认：`viz roadmap-lanes "2027 Roadmap" {
  scale: ["Q1", "Q2", "Q3", "Q4"]
  lane "Platform" {
    task "SSO + RBAC" 0 1.5
    task "Audit log" 2 3
    icon: gear
…`
- 用途：Roadmap lanes，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--root-causes（图解 · Root causes）
- `source`：图解数据 (EDD)　默认：`viz root-causes "Why Releases Slip" {
  item "Unclear scope" "Requirements change mid-sprint"
  item "Hidden dependencies" "Teams discover coupling late"
  i…`
- 用途：Root causes，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：原因分析 / 推导 / 拆问题）

### effects-viz-gallery--sankey（图解 · Sankey）
- `source`：图解数据 (EDD)　默认：`viz sankey "Energy Mix" {
  flow "Coal" -> "Industry" 25
  flow "Coal" -> "Homes" 10
  flow "Solar" -> "Homes" 30
  flow "Solar" -> "Industry" 12
  flow "Win…`
- 用途：Sankey，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--sequence（图解 · Sequence）
- `source`：图解数据 (EDD)　默认：`viz sequence "Customer Onboarding" {
  item "Sign up" "Create an account with email or SSO."
  item "Verify" "Confirm the email address."
  item "Profile" "A…`
- 用途：Sequence，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：流程 / 步骤 / 工作流）

### effects-viz-gallery--slope-chart（图解 · Slope chart）
- `source`：图解数据 (EDD)　默认：`viz slope-chart "Ticket Volume" {
  left: "2026"
  right: "2027"
  item "Billing" 340 120
  item "Onboarding" 210 190
  item "API" 90 160
  item "Other" 150 …`
- 用途：Slope chart，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--spectrum（图解 · Spectrum）
- `source`：图解数据 (EDD)　默认：`viz spectrum "Working Styles" {
  item "Introvert" "Recharges alone, deep focus" { icon: book }
  item "Ambivert" "Adapts to the situation" { icon: scale }
 …`
- 用途：Spectrum，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--stacked-bar（图解 · Stacked bar）
- `source`：图解数据 (EDD)　默认：`viz stacked-bar "Budget by Quarter" {
  series "People"
  series "Tools"
  series "Marketing"
  item "Q1" [80, 20, 30]
  item "Q2" [90, 25, 45]
  item "Q3" […`
- 用途：Stacked bar，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--stacked-bar-horizontal（图解 · Stacked bar — horizontal）
- `source`：图解数据 (EDD)　默认：`viz stacked-bar-horizontal "Department Budgets" {
  series "Salaries"
  series "Equipment"
  series "Travel"
  item "Engineering" [120000, 30000, 12000]
  it…`
- 用途：Stacked bar — horizontal，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-viz-gallery--stairs（图解 · Stairs）
- `source`：图解数据 (EDD)　默认：`viz stairs "Growth Ladder" {
  item "Learn" { icon: book }
  item "Build" { icon: gear }
  item "Ship" { icon: rocket }
  item "Scale" { icon: trend-up }
}`
- 用途：Stairs，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：流程 / 步骤 / 工作流）

### effects-viz-gallery--swimlane-flow（图解 · Swimlane flow）
- `source`：图解数据 (EDD)　默认：`viz swimlane-flow "Release Process" {
  lane "Product" {
    step "Spec" 0 { icon: doc }
    step "Sign-off" 3 { icon: check }
  }
  lane "Engineering" {
   …`
- 用途：Swimlane flow，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：流程 / 步骤 / 工作流）

### effects-viz-gallery--swot（图解 · SWOT）
- `source`：图解数据 (EDD)　默认：`viz swot "SWOT — Acme Corp" {
  item "Strengths" {
    item "Loyal customer base"
    item "Strong brand recognition"
  }
  item "Weaknesses" {
    item "Sin…`
- 用途：SWOT，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--table（图解 · Table）
- `source`：图解数据 (EDD)　默认：`viz table "Plan Comparison" {
  header "Feature" ["Free", "Pro", "Enterprise"]
  row "Projects" ["3", "Unlimited", "Unlimited"]
  row "Members" ["5", "50", "…`
- 用途：Table，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--timeline（图解 · Timeline）
- `source`：图解数据 (EDD)　默认：`viz timeline "Company Milestones" {
  item "2019" "Founded in a garage" { icon: home }
  item "2021" "First 1,000 customers" { icon: users }
  item "2023" "S…`
- 用途：Timeline，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--transformation（图解 · Transformation）
- `source`：图解数据 (EDD)　默认：`viz transformation "Workflow Cleanup" {
  before "Manual chaos" "Spreadsheets and email threads"
  after "Streamlined flow" "One automated pipeline"
}`
- 用途：Transformation，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：原因分析 / 推导 / 拆问题）

### effects-viz-gallery--trend（图解 · Trend）
- `source`：图解数据 (EDD)　默认：`viz trend "Maturity Curve" {
  item "Ad hoc" "Heroics and hotfixes" { icon: fire }
  item "Repeatable" "Checklists and runbooks" { icon: doc }
  item "Automa…`
- 用途：Trend，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--value-chain（图解 · Value chain）
- `source`：图解数据 (EDD)　默认：`viz value-chain "How We Deliver" {
  support "Infrastructure & tooling"
  support "People & culture"
  item "Source" { icon: search }
  item "Build" { icon: …`
- 用途：Value chain，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--venn（图解 · Venn）
- `source`：图解数据 (EDD)　默认：`viz venn "Product Sweet Spot" {
  set "Desirable" "What users want" { icon: heart }
  set "Feasible" "What we can build" { icon: gear }
  set "Viable" "What …`
- 用途：Venn，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--versus（图解 · Versus）
- `source`：图解数据 (EDD)　默认：`viz versus "Buy vs Build" {
  left "Buy"
  right "Build"
  criterion "Time to value" { icon: clock, left: "Weeks", right: "Quarters" }
  criterion "Total cos…`
- 用途：Versus，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：二选一对比 / 前后变化）

### effects-viz-gallery--vision（图解 · Vision）
- `source`：图解数据 (EDD)　默认：`viz vision "Where We're Headed" {
  current "Today" "Regional player, 2 products"
  vision "Global platform" "The door is open by 2028"
}`
- 用途：Vision，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：框架 / 层级 / 组成 / 原理）

### effects-viz-gallery--waterfall（图解 · Waterfall）
- `source`：图解数据 (EDD)　默认：`viz waterfall "Cash Flow" {
  item "Opening" 500
  item "Rent" -200
  item "Payroll" -120
  item "Marketing" -40
  total "Closing"
}`
- 用途：Waterfall，按图解格式填 source　例句：「把关系和数据按图解结构展开。」（意图：数据趋势 / 占比 / 排名 / 规模）

### effects-voronoi-shatter（多边碎片转场）
- `props`：可编辑数据（JSON）　默认：`{"word": "NEXT", "caption": "进入下一节"}`
- 用途：多边碎片转场，文字与数据可在 props 中编辑　例句：「多边碎片转场」（意图：转场 / 章节切换）
- 示例：`motion/templates/effects-voronoi-shatter/examples/editable.json`

### effects-write-on-text（文字描边写入）
- `props`：可编辑数据（JSON）　默认：`{"lines": ["Read slowly.", "Notice more."], "caption": "先出现轮廓，再铺上颜色"}`
- 用途：文字描边写入，文字与数据可在 props 中编辑　例句：「文字描边写入」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/effects-write-on-text/examples/editable.json`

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

### option-wall（多方案对比）
- `title`：标题　默认：`AI 写作工具怎么选？`
- `options`：方案 JSON：[{name, tag?, points:[..]}]，2–4 个　默认：`[{"name": "Claude", "tag": "长文", "points": ["逻辑稳", "文风自然", "上下文长"]}, {"name": "ChatGPT", "tag": "全能", "points": ["插件多", "联网快", "出图方便"]}, {"name": "Kimi", "ta…`
- `winner`：推荐的方案序号（0 = 不推荐）　默认：`1`
- 用途：几个方案摆一墙，标价格 / 优缺点　例句：「市面上五个剪辑工具，我都试过了。」（意图：多方案比较 / 选型 / 优先级）
- 示例：`motion/templates/option-wall/examples/writing-tools.json`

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

### popup-book（立体书翻开）
- `title`：标题（可空）　默认：`做一条视频，像搭一本立体书`
- `layers`：立起来的纸片 JSON：从后往前 ["…"] 2–5 层　默认：`["背景：选题", "中景：文案", "前景：画面"]`
- `final`：最前面的小牌子（可空）　默认：`翻开就是一条视频`
- 用途：一层层立起来，最后一层是结论　例句：「一层是选题，一层是结构，最上面一层是你的观点。」（意图：框架 / 层级 / 组成 / 原理、讲故事 / 场景 / 人物）
- 示例：`motion/templates/popup-book/examples/video.json`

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

### remocn-abacus-count（Abacus Count）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "renders this week", "value": 48216, "separator": ",", "accent": "#3B5BFD"}`
- 用途：Abacus Count，可改 props 中列出的文案或数据　例句：「Abacus Count」（意图：一个关键数字）
- 示例：`motion/templates/remocn-abacus-count/examples/editable.json`

### remocn-absorb-stack（Absorb Stack）
- `props`：可编辑的动效参数（JSON）　默认：`{"stagger": 5}`
- 用途：Absorb Stack，可改 props 中列出的文案或数据　例句：「Absorb Stack」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-absorb-stack/examples/editable.json`

### remocn-accordion-unfold（Accordion Unfold）
- `props`：可编辑的动效参数（JSON）　默认：`{"panels": 6, "foldAngle": 82, "shade": 0.55, "color": "#FFFFFF", "backgroundColor": "#111111"}`
- 用途：Accordion Unfold，可通过 props 调整文字或数据　例句：「Accordion Unfold」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-accordion-unfold/examples/editable.json`

### remocn-activity-rings（Activity Rings）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "This month", "goalLabel": "of goal", "fill": 42, "accent": "#3B5BFD"}`
- 用途：Activity Rings，可通过 props 调整文字或数据　例句：「Activity Rings」（意图：一个关键数字）
- 示例：`motion/templates/remocn-activity-rings/examples/editable.json`

### remocn-agent-run（Agent Run）
- `props`：可编辑的动效参数（JSON）　默认：`{"accentColor": "#2563eb", "compression": 3, "seed": 1}`
- 用途：Agent Run，通过 props 调整可编辑的字段　例句：「Agent Run」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-agent-run/examples/editable.json`

### remocn-anagram-shuffle（Anagram Shuffle）
- `props`：可编辑的动效参数（JSON）　默认：`{"stagger": 3, "travel": 30, "accent": "#3B5BFD"}`
- 用途：Anagram Shuffle，可改 props 中列出的文案或数据　例句：「Anagram Shuffle」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-anagram-shuffle/examples/editable.json`

### remocn-anamorphic-flare（Anamorphic Flare）
- `props`：可编辑的动效参数（JSON）　默认：`{"ghosts": 4, "y": 0.5, "seed": 2, "tint": "#E5322D", "coreColor": "#FFFFFF", "backgroundColor": "#111111"}`
- 用途：Anamorphic Flare，通过 props 调整可编辑的字段　例句：「Anamorphic Flare」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-anamorphic-flare/examples/editable.json`

### remocn-animated-bar-chart（Animated Bar Chart）
- `props`：可编辑的动效参数（JSON）　默认：`{"barColor": "#0ea5e9", "gap": 16, "staggerFrames": 6}`
- 用途：Animated Bar Chart，通过 props 调整可编辑的字段　例句：「Animated Bar Chart」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-animated-bar-chart/examples/editable.json`

### remocn-baseline-drop（Baseline Drop）
- `props`：可编辑的动效参数（JSON）　默认：`{"fall": 15, "hold": 20, "accent": "#3B5BFD"}`
- 用途：Baseline Drop，可改 props 中列出的文案或数据　例句：「Baseline Drop」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-baseline-drop/examples/editable.json`

### remocn-bauhaus-build（Bauhaus Build）
- `props`：可编辑的动效参数（JSON）　默认：`{"seed": 1, "inkColor": "#1c1a17", "accentColor": "#e4572e", "secondaryColor": "#cbbc9f", "tertiaryColor": "#7e776b"}`
- 用途：Bauhaus Build，可改 props 中列出的文案或数据　例句：「Bauhaus Build」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-bauhaus-build/examples/editable.json`

### remocn-beam-split（Beam Split）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "Ship the story", "inner": "with motion you own", "hold": 32, "accent": "#3B5BFD", "innerColor": "#f4f7ff"}`
- 用途：Beam Split，可改 props 中列出的文案或数据　例句：「Beam Split」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-beam-split/examples/editable.json`

### remocn-beeswarm（Beeswarm）
- `props`：可编辑的动效参数（JSON）　默认：`{"axisLabel": "launch videos shipped per quarter", "totalLabel": "200 teams", "count": 200, "tickStep": 2, "split": 32, "accent": "#3B5BFD"}`
- 用途：Beeswarm，可改 props 中列出的文案或数据　例句：「Beeswarm」（意图：一个关键数字）
- 示例：`motion/templates/remocn-beeswarm/examples/editable.json`

### remocn-block-city（Block City）
- `props`：可编辑的动效参数（JSON）　默认：`{"prefix": "+", "suffix": "%", "caption": "renders", "value": 340, "countUp": 40, "accent": "#3B5BFD"}`
- 用途：Block City，可改 props 中列出的文案或数据　例句：「Block City」（意图：一个关键数字）
- 示例：`motion/templates/remocn-block-city/examples/editable.json`

### remocn-blueprint（Blueprint）
- `props`：可编辑的动效参数（JSON）　默认：`{"blueprintColor": "#173C8F", "lineColor": "#FFFFFF", "calloutColor": "#E5322D", "productColor": "#E5322D", "background": "#FFFFFF"}`
- 用途：Blueprint，可改 props 中列出的文案或数据　例句：「Blueprint」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-blueprint/examples/editable.json`

### remocn-blur-out-up（Blur Out Up）
- `props`：可编辑的动效参数（JSON）　默认：`{"staggerDelay": 1, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Blur Out Up，可改 props 中列出的文案或数据　例句：「Blur Out Up」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-blur-out-up/examples/editable.json`

### remocn-bottom-up-letters（Bottom-Up Letters）
- `props`：可编辑的动效参数（JSON）　默认：`{"staggerDelay": 3, "distance": 46, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Bottom-Up Letters，可改 props 中列出的文案或数据　例句：「Bottom-Up Letters」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-bottom-up-letters/examples/editable.json`

### remocn-bracket-focus（Bracket Focus）
- `props`：可编辑的动效参数（JSON）　默认：`{"subject": "1.8s", "tag": "Render time", "fly": 22, "accent": "#3B5BFD"}`
- 用途：Bracket Focus，可改 props 中列出的文案或数据　例句：「Bracket Focus」（意图：一个关键数字）
- 示例：`motion/templates/remocn-bracket-focus/examples/editable.json`

### remocn-branch-tree（Branch Tree）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "variants", "rootLabel": "1 component", "depth": 3, "grow": 12, "accent": "#3B5BFD"}`
- 用途：Branch Tree，可通过 props 调整文字或数据　例句：「Branch Tree」（意图：一个关键数字）
- 示例：`motion/templates/remocn-branch-tree/examples/editable.json`

### remocn-brick-mosaic（Brick Mosaic）
- `props`：可编辑的动效参数（JSON）　默认：`{"cols": 24, "rows": 14, "rowDelay": 3, "background": "#111111"}`
- 用途：Brick Mosaic，可改 props 中列出的文案或数据　例句：「Brick Mosaic」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-brick-mosaic/examples/editable.json`

### remocn-bubble-pack（Bubble Pack）
- `props`：可编辑的动效参数（JSON）　默认：`{"highlight": 0, "stagger": 3, "accent": "#3B5BFD"}`
- 用途：Bubble Pack，可通过 props 调整文字或数据　例句：「Bubble Pack」（意图：一个关键数字）
- 示例：`motion/templates/remocn-bubble-pack/examples/editable.json`

### remocn-candle-rally（Candle Rally）
- `props`：可编辑的动效参数（JSON）　默认：`{"symbol": "RMCN", "headline": "All-time", "headline2": "high", "levelLabel": "PREV HIGH", "price": 128.4, "prevHigh": 112, "accent": "#3B5BFD"}`
- 用途：Candle Rally，可改 props 中列出的文案或数据　例句：「Candle Rally」（意图：一个关键数字）
- 示例：`motion/templates/remocn-candle-rally/examples/editable.json`

### remocn-caption-active-pop（逐词字幕 · Caption Active Pop）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Active Pop」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-active-pop/examples/editable.json`

### remocn-caption-blur-in（逐词字幕 · Caption Blur In）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Blur In」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-blur-in/examples/editable.json`

### remocn-caption-bounce-in（逐词字幕 · Caption Bounce In）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Bounce In」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-bounce-in/examples/editable.json`

### remocn-caption-cube（逐词字幕 · Caption Cube）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Cube」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-cube/examples/editable.json`

### remocn-caption-dim-progress（逐词字幕 · Caption Dim Progress）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Dim Progress」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-dim-progress/examples/editable.json`

### remocn-caption-drop（逐词字幕 · Caption Drop）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Drop」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-drop/examples/editable.json`

### remocn-caption-handwrite（Caption Handwrite）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：Caption Handwrite，可通过 props 调整文字或数据　例句：「Caption Handwrite」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-handwrite/examples/editable.json`

### remocn-caption-karaoke（逐词字幕 · Caption Karaoke）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Karaoke」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-karaoke/examples/editable.json`

### remocn-caption-label-maker（逐词字幕 · Caption Label Maker）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Label Maker」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-label-maker/examples/editable.json`

### remocn-caption-outline（逐词字幕 · Caption Outline）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Outline」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-outline/examples/editable.json`

### remocn-caption-prosody（逐词字幕 · Caption Prosody）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Prosody」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-prosody/examples/editable.json`

### remocn-caption-rise（逐词字幕 · Caption Rise）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Rise」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-rise/examples/editable.json`

### remocn-caption-scramble（逐词字幕 · Caption Scramble）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Scramble」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-scramble/examples/editable.json`

### remocn-caption-slice（Caption Slice）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：Caption Slice，可通过 props 调整文字或数据　例句：「Caption Slice」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-slice/examples/editable.json`

### remocn-caption-slot（逐词字幕 · Caption Slot）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Slot」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-slot/examples/editable.json`

### remocn-caption-speaker（逐词字幕 · Caption Speaker）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Speaker」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-speaker/examples/editable.json`

### remocn-caption-split-flap（逐词字幕 · Caption Split Flap）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Split Flap」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-split-flap/examples/editable.json`

### remocn-caption-stack（逐词字幕 · Caption Stack）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Stack」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-stack/examples/editable.json`

### remocn-caption-stamp（逐词字幕 · Caption Stamp）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Stamp」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-stamp/examples/editable.json`

### remocn-caption-subtitle（逐词字幕 · Caption Subtitle）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Subtitle」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-subtitle/examples/editable.json`

### remocn-caption-teleprompter（逐词字幕 · Caption Teleprompter）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Teleprompter」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-teleprompter/examples/editable.json`

### remocn-caption-timeline（逐词字幕 · Caption Timeline）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Timeline」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-timeline/examples/editable.json`

### remocn-caption-weight（逐词字幕 · Caption Weight）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Weight」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-weight/examples/editable.json`

### remocn-caption-word-pop（逐词字幕 · Caption Word Pop）
- `props`：动效数据（JSON）　默认：`{"captions": [{"text": "Read", "startMs": 0, "endMs": 235, "speaker": "A"}, {"text": " one", "startMs": 280, "endMs": 515, "speaker": "A"}, {"text": " good",…`
- 用途：按带毫秒时间的词条推进，可作文字画面或叠加　例句：「Caption Word Pop」（意图：金句 / 观点 / 结论）
- 示例：`motion/templates/remocn-caption-word-pop/examples/editable.json`

### remocn-cell-divide（Cell Divide）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "×2 every week", "generations": 6, "pause": 4, "accent": "#3B5BFD"}`
- 用途：Cell Divide，可改 props 中列出的文案或数据　例句：「Cell Divide」（意图：一个关键数字）
- 示例：`motion/templates/remocn-cell-divide/examples/editable.json`

### remocn-centered-word-build（Centered Word Build）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 52, "rise": 0.18, "zoomStep": 0.035, "settleFrames": 9, "color": "#fff3df", "text": "Words in motion"}`
- 用途：Centered Word Build，可改 props 中列出的文案或数据　例句：「Centered Word Build」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-centered-word-build/examples/editable.json`

### remocn-chart-morph（Chart Morph）
- `props`：可编辑的动效参数（JSON）　默认：`{"suffix": "k", "stagger": 3, "accent": "#3B5BFD"}`
- 用途：Chart Morph，可改 props 中列出的文案或数据　例句：「Chart Morph」（意图：一个关键数字）
- 示例：`motion/templates/remocn-chart-morph/examples/editable.json`

### remocn-chat-to-preview-layout（Chat to Preview Layout）
- `props`：可编辑的动效参数（JSON）　默认：`{"startChatRatio": 0.5, "endChatRatio": 0.25}`
- 用途：Chat to Preview Layout，可通过 props 调整文字或数据　例句：「Chat to Preview Layout」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-chat-to-preview-layout/examples/editable.json`

### remocn-chevron-run（Chevron Run）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "+312%", "caption": "growth since launch", "columns": 13, "accent": "#3B5BFD"}`
- 用途：Chevron Run，可改 props 中列出的文案或数据　例句：「Chevron Run」（意图：一个关键数字）
- 示例：`motion/templates/remocn-chevron-run/examples/editable.json`

### remocn-chromatic-wave（Chromatic Wave）
- `props`：可编辑的动效参数（JSON）　默认：`{"headline": "MUSIC", "kicker": "APPLES", "fill": "#ffffff", "waveHeight": 28, "maxDisplacementPx": 39, "turbulentAmount": 130}`
- 用途：Chromatic Wave，可改 props 中列出的文案或数据　例句：「Chromatic Wave」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-chromatic-wave/examples/editable.json`

### remocn-clock-sweep（Clock Sweep）
- `props`：可编辑的动效参数（JSON）　默认：`{"minutes": 4, "accent": "#3B5BFD"}`
- 用途：Clock Sweep，可改 props 中列出的文案或数据　例句：「Clock Sweep」（意图：一个关键数字）
- 示例：`motion/templates/remocn-clock-sweep/examples/editable.json`

### remocn-cloth-reveal（Cloth Reveal）
- `props`：可编辑的动效参数（JSON）　默认：`{"direction": "right", "clothColor": "#E5322D", "undersideColor": "#8E1A16", "background": "#111111", "seed": 2}`
- 用途：Cloth Reveal，通过 props 调整可编辑的字段　例句：「Cloth Reveal」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-cloth-reveal/examples/editable.json`

### remocn-column-reflow（Column Reflow）
- `props`：可编辑的动效参数（JSON）　默认：`{"accentWord": "room", "direction": "widen"}`
- 用途：Column Reflow，可改 props 中列出的文案或数据　例句：「Column Reflow」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-column-reflow/examples/editable.json`

### remocn-column-slide（Column Slide）
- `props`：可编辑的动效参数（JSON）　默认：`{"from": "Plan the launch", "to": "Launch day", "columns": 5, "stagger": 4, "accent": "#3B5BFD"}`
- 用途：Column Slide，可通过 props 调整文字或数据　例句：「Column Slide」（意图：转场 / 章节切换）
- 示例：`motion/templates/remocn-column-slide/examples/editable.json`

### remocn-comet-headline（Comet Headline）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "highlight": "in orbit", "subhead": "Reveals, feature heads and stats as drop-in Remotion scenes.", "flight": 26}`
- 用途：Comet Headline，可改 props 中列出的文案或数据　例句：「Comet Headline」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-comet-headline/examples/editable.json`

### remocn-concentric-scale（Concentric Scale）
- `props`：可编辑的动效参数（JSON）　默认：`{"beat": 30, "accent": "#3B5BFD"}`
- 用途：Concentric Scale，可通过 props 调整文字或数据　例句：「Concentric Scale」（意图：一个关键数字）
- 示例：`motion/templates/remocn-concentric-scale/examples/editable.json`

### remocn-confetti（Confetti）
- `props`：可编辑的动效参数（JSON）　默认：`{"particleCount": 140, "power": 17, "gravity": 0.45, "size": 13, "seed": 1}`
- 用途：Confetti，可改 props 中列出的文案或数据　例句：「Confetti」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-confetti/examples/editable.json`

### remocn-contribution-heatmap（Contribution Heatmap）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "renders this year", "value": 12480, "weeks": 52, "radius": 0.26, "accent": "#3B5BFD"}`
- 用途：Contribution Heatmap，可通过 props 调整文字或数据　例句：「Contribution Heatmap」（意图：一个关键数字）
- 示例：`motion/templates/remocn-contribution-heatmap/examples/editable.json`

### remocn-counter-reveal（Counter Reveal）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "word": "Beta", "line": "Out now.", "stagger": 3, "liftAt": 66}`
- 用途：Counter Reveal，可改 props 中列出的文案或数据　例句：「Counter Reveal」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-counter-reveal/examples/editable.json`

### remocn-crosshair-lock（Crosshair Lock）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "Peak", "value": "2.4k/min", "x": 0.7, "y": 0.94, "slide": 26, "accent": "#3B5BFD"}`
- 用途：Crosshair Lock，可改 props 中列出的文案或数据　例句：「Crosshair Lock」（意图：一个关键数字）
- 示例：`motion/templates/remocn-crosshair-lock/examples/editable.json`

### remocn-cursor-gravity（Cursor Gravity）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "Create something", "tension": 1, "cursorColor": "#fffaf0", "color": "#fffaf0", "textColor": "#32153c", "backgroundColor": "#a800b7"}`
- 用途：Cursor Gravity，可改 props 中列出的文案或数据　例句：「Cursor Gravity」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-cursor-gravity/examples/editable.json`

### remocn-cut-stat（Cut Stat）
- `props`：可编辑的动效参数（JSON）　默认：`{"prefix": "−", "suffix": "%", "caption": "vs. keyframing every scene by hand", "fromLabel": "Before", "value": 44, "decimals": 0, "stagger": 3, "accent": "#…`
- 用途：Cut Stat，可通过 props 调整文字或数据　例句：「Cut Stat」（意图：一个关键数字）
- 示例：`motion/templates/remocn-cut-stat/examples/editable.json`

### remocn-diagonal-split（Diagonal Split）
- `props`：可编辑的动效参数（JSON）　默认：`{"from": "Built in a weekend", "to": "Launched on Monday", "angle": 28, "move": 36, "accent": "#3B5BFD"}`
- 用途：Diagonal Split，可改 props 中列出的文案或数据　例句：「Diagonal Split」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-diagonal-split/examples/editable.json`

### remocn-distribution-shift（Distribution Shift）
- `props`：可编辑的动效参数（JSON）　默认：`{"unit": "ms", "label": "p99 latency", "fromLabel": "from", "after": 120, "shiftDuration": 52, "accent": "#3B5BFD"}`
- 用途：Distribution Shift，通过 props 调整可编辑的字段　例句：「Distribution Shift」（意图：一个关键数字）
- 示例：`motion/templates/remocn-distribution-shift/examples/editable.json`

### remocn-dolly-zoom（Dolly Zoom）
- `props`：可编辑的动效参数（JSON）　默认：`{"intensity": 1, "doorColor": "#E5322D", "figureColor": "#FFFFFF", "lineColor": "#FFFFFF"}`
- 用途：Dolly Zoom，通过 props 调整可编辑的字段　例句：「Dolly Zoom」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-dolly-zoom/examples/editable.json`

### remocn-domino-run（Domino Run）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "10×", "caption": "Every push tips a bigger one.", "count": 13, "accent": "#3B5BFD"}`
- 用途：Domino Run，可通过 props 调整文字或数据　例句：「Domino Run」（意图：一个关键数字）
- 示例：`motion/templates/remocn-domino-run/examples/editable.json`

### remocn-dot-globe（Dot Globe）
- `props`：可编辑的动效参数（JSON）　默认：`{"prefix": "Live in", "suffix": "countries", "count": 142, "stagger": 20, "flight": 32, "accent": "#3B5BFD"}`
- 用途：Dot Globe，可改 props 中列出的文案或数据　例句：「Dot Globe」（意图：一个关键数字）
- 示例：`motion/templates/remocn-dot-globe/examples/editable.json`

### remocn-dot-map（Dot Map）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "countries", "count": 142, "sweep": 66, "accent": "#3B5BFD"}`
- 用途：Dot Map，可改 props 中列出的文案或数据　例句：「Dot Map」（意图：一个关键数字）
- 示例：`motion/templates/remocn-dot-map/examples/editable.json`

### remocn-drift（Drift）
- `props`：可编辑的动效参数（JSON）　默认：`{"grow": 0.035}`
- 用途：Drift，通过 props 调整可编辑的字段　例句：「Drift」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-drift/examples/editable.json`

### remocn-echo-stack（Echo Stack）
- `props`：可编辑的动效参数（JSON）　默认：`{"text": "Bold.", "color": "#fafafa", "echoColor": "#fafafa", "direction": "up", "fontSize": 170, "echoes": 3, "echoOpacity": 0.35, "cycle": 60}`
- 用途：Echo Stack，可改 props 中列出的文案或数据　例句：「Echo Stack」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-echo-stack/examples/editable.json`

### remocn-ellipsis-resolve（Ellipsis Resolve）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "word": "Shipped", "resolveAt": 40, "sweepFrames": 26}`
- 用途：Ellipsis Resolve，可改 props 中列出的文案或数据　例句：「Ellipsis Resolve」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-ellipsis-resolve/examples/editable.json`

### remocn-escalate-cards（Escalate Cards）
- `props`：可编辑的动效参数（JSON）　默认：`{"firstBeat": 26, "accel": 0.6, "dateDelay": 14, "push": 0.045, "accent": "#3B5BFD"}`
- 用途：Escalate Cards，可改 props 中列出的文案或数据　例句：「Escalate Cards」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-escalate-cards/examples/editable.json`

### remocn-exploded-view（Exploded View）
- `props`：可编辑的动效参数（JSON）　默认：`{"layers": 4, "highlight": 1, "backgroundColor": "#111111", "labelColor": "#FFFFFF"}`
- 用途：Exploded View，通过 props 调整可编辑的字段　例句：「Exploded View」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-exploded-view/examples/editable.json`

### remocn-extrude-pop（Extrude Pop）
- `props`：可编辑的动效参数（JSON）　默认：`{"letter": "WIN", "bodyColor": "#e8192b", "faceColor": "#ffffff", "minimaxRadius": 80, "extrudeAngleDeg": -58.6}`
- 用途：Extrude Pop，可改 props 中列出的文案或数据　例句：「Extrude Pop」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-extrude-pop/examples/editable.json`

### remocn-fade-through（Fade Through）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 72, "color": "#171717"}`
- 用途：Fade Through，可改 props 中列出的文案或数据　例句：「Fade Through」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-fade-through/examples/editable.json`

### remocn-feature-headline（Feature Headline）
- `props`：可编辑的动效参数（JSON）　默认：`{"tag": "New", "label": "Captions", "highlight": "every word", "subhead": "31 transcript-driven caption styles, ready to drop into any video.", "align": "lef…`
- 用途：Feature Headline，可改 props 中列出的文案或数据　例句：「Feature Headline」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-feature-headline/examples/editable.json`

### remocn-feature-trio（Feature Trio）
- `props`：可编辑的动效参数（JSON）　默认：`{"hold": 36, "accent": "#3B5BFD"}`
- 用途：Feature Trio，可改 props 中列出的文案或数据　例句：「Feature Trio」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-feature-trio/examples/editable.json`

### remocn-flick-swap（Flick Swap）
- `props`：可编辑的动效参数（JSON）　默认：`{"dwell": 28, "blur": 1, "accent": "#3B5BFD"}`
- 用途：Flick Swap，可改 props 中列出的文案或数据　例句：「Flick Swap」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-flick-swap/examples/editable.json`

### remocn-flock-form（Flock Form）
- `props`：可编辑的动效参数（JSON）　默认：`{"count": 340, "stagger": 18, "birdSize": 1, "accent": "#3B5BFD"}`
- 用途：Flock Form，可改 props 中列出的文案或数据　例句：「Flock Form」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-flock-form/examples/editable.json`

### remocn-flow-arrow（Flow Arrow）
- `props`：可编辑的动效参数（JSON）　默认：`{"metric": "3×", "label": "faster growth", "accent": "#3B5BFD"}`
- 用途：Flow Arrow，可通过 props 调整文字或数据　例句：「Flow Arrow」（意图：一个关键数字）
- 示例：`motion/templates/remocn-flow-arrow/examples/editable.json`

### remocn-flow-field（Flow Field）
- `props`：可编辑的动效参数（JSON）　默认：`{"particles": 300, "trailLength": 72, "strokeWidth": 1.4, "accentRatio": 0.1, "loopFrames": 300, "seed": 1, "background": "#111111", "color": "#FFFFFF", "acc…`
- 用途：Flow Field，可改 props 中列出的文案或数据　例句：「Flow Field」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-flow-field/examples/editable.json`

### remocn-fluted-glass（Fluted Glass）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "In focus.", "fluteWidth": 26, "sweep": 46, "accent": "#3B5BFD"}`
- 用途：Fluted Glass，可改 props 中列出的文案或数据　例句：「Fluted Glass」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-fluted-glass/examples/editable.json`

### remocn-focus-blur-resolve（Focus Blur Resolve）
- `props`：可编辑的动效参数（JSON）　默认：`{"blur": 14, "fontSize": 72, "color": "#171717"}`
- 用途：Focus Blur Resolve，可改 props 中列出的文案或数据　例句：「Focus Blur Resolve」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-focus-blur-resolve/examples/editable.json`

### remocn-fog-rise（Fog Rise）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 304, "stagger": 5, "blur": 0.17, "tilt": 55, "depth": 5, "lift": 0.85, "drift": 0.005, "exitAt": 60, "exitAccel": 0.04, "mass": 1.3, "stiffness"…`
- 用途：Fog Rise，可改 props 中列出的文案或数据　例句：「Fog Rise」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-fog-rise/examples/editable.json`

### remocn-fourier-sum（Fourier Sum）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "Many parts. One signal.", "periods": 2, "accent": "#3B5BFD"}`
- 用途：Fourier Sum，可改 props 中列出的文案或数据　例句：「Fourier Sum」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-fourier-sum/examples/editable.json`

### remocn-fraction-split（Fraction Split）
- `props`：可编辑的动效参数（JSON）　默认：`{"accentPiece": 0, "stagger": 3, "radius": 8, "accent": "#3B5BFD"}`
- 用途：Fraction Split，可通过 props 调整文字或数据　例句：「Fraction Split」（意图：一个关键数字）
- 示例：`motion/templates/remocn-fraction-split/examples/editable.json`

### remocn-frosted-clear（Frosted Clear）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "10×", "kicker": "Faster renders", "clear": 64, "blur": 30, "accent": "#3B5BFD"}`
- 用途：Frosted Clear，可改 props 中列出的文案或数据　例句：「Frosted Clear」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-frosted-clear/examples/editable.json`

### remocn-full-bleed-type（Full Bleed Type）
- `props`：可编辑的动效参数（JSON）　默认：`{"beat": 11, "slam": 8}`
- 用途：Full Bleed Type，可改 props 中列出的文案或数据　例句：「Full Bleed Type」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-full-bleed-type/examples/editable.json`

### remocn-galton-stack（Galton Stack）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "95% of renders under 2s", "markerLabel": "2s", "count": 260, "marker": 0.733, "pourLength": 50, "accent": "#3B5BFD"}`
- 用途：Galton Stack，可通过 props 调整文字或数据　例句：「Galton Stack」（意图：一个关键数字）
- 示例：`motion/templates/remocn-galton-stack/examples/editable.json`

### remocn-gooey-morph（Gooey Morph）
- `props`：可编辑的动效参数（JSON）　默认：`{"blurRadius": 6, "displaceAmount": 20, "barTravelFrames": 30}`
- 用途：Gooey Morph，可改 props 中列出的文案或数据　例句：「Gooey Morph」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-gooey-morph/examples/editable.json`

### remocn-gradient-scale-cut-text（Gradient Scale Cut Text）
- `props`：可编辑的动效参数（JSON）　默认：`{"text": "Introducing", "giantFontSize": 520, "compactFontSize": 132, "anchorOffsetX": -16, "giantTravel": 400, "settleTravel": 160, "cutFrame": 13, "revealS…`
- 用途：Gradient Scale Cut Text，可改 props 中列出的文案或数据　例句：「Gradient Scale Cut Text」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-gradient-scale-cut-text/examples/editable.json`

### remocn-gravity-pile（Gravity Pile）
- `props`：可编辑的动效参数（JSON）　默认：`{"count": 30, "gravity": 1, "seed": 7, "accentColor": "#E5322D", "backgroundColor": "#111111"}`
- 用途：Gravity Pile，通过 props 调整可编辑的字段　例句：「Gravity Pile」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-gravity-pile/examples/editable.json`

### remocn-growth-line（Growth Line）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "100k", "label": "creators in the first year", "steepness": 4.6, "strokeWidth": 3, "accent": "#3B5BFD"}`
- 用途：Growth Line，可通过 props 调整文字或数据　例句：「Growth Line」（意图：一个关键数字）
- 示例：`motion/templates/remocn-growth-line/examples/editable.json`

### remocn-hairline-open（Hairline Open）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "from": "Write the story", "to": "Ship the film", "hold": 10}`
- 用途：Hairline Open，可改 props 中列出的文案或数据　例句：「Hairline Open」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-hairline-open/examples/editable.json`

### remocn-halftone-cut（Halftone Cut）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "from": "Draft one", "to": "Final cut", "spread": 34, "dotSize": 20}`
- 用途：Halftone Cut，可改 props 中列出的文案或数据　例句：「Halftone Cut」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-halftone-cut/examples/editable.json`

### remocn-hatch-shade（Hatch Shade）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "24", "caption": "new components, drawn for launch week", "density": 1, "accent": "#3B5BFD"}`
- 用途：Hatch Shade，可改 props 中列出的文案或数据　例句：「Hatch Shade」（意图：一个关键数字）
- 示例：`motion/templates/remocn-hatch-shade/examples/editable.json`

### remocn-heat-trace（Heat Trace）
- `props`：可编辑的动效参数（JSON）　默认：`{"eyebrow": "", "pass": 56, "stagger": 2, "accent": "#3B5BFD"}`
- 用途：Heat Trace，可改 props 中列出的文案或数据　例句：「Heat Trace」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-heat-trace/examples/editable.json`

### remocn-hex-fill（Hex Fill）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "of renders served from cache", "unit": "%", "value": 86, "rings": 7, "accent": "#3B5BFD"}`
- 用途：Hex Fill，可改 props 中列出的文案或数据　例句：「Hex Fill」（意图：一个关键数字）
- 示例：`motion/templates/remocn-hex-fill/examples/editable.json`

### remocn-hidden-word（Hidden Word）
- `props`：可编辑的动效参数（JSON）　默认：`{"stagger": 6, "accent": "#3B5BFD"}`
- 用途：Hidden Word，可改 props 中列出的文案或数据　例句：「Hidden Word」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-hidden-word/examples/editable.json`

### remocn-icon-activity（动效图标 · Activity）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": true, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Activity」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-activity/examples/editable.json`

### remocn-icon-alert-triangle（动效图标 · Alert Triangle）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Alert Triangle」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-alert-triangle/examples/editable.json`

### remocn-icon-arrow-down（动效图标 · Arrow Down）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Arrow Down」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-arrow-down/examples/editable.json`

### remocn-icon-arrow-left（动效图标 · Arrow Left）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Arrow Left」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-arrow-left/examples/editable.json`

### remocn-icon-arrow-right（动效图标 · Arrow Right）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Arrow Right」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-arrow-right/examples/editable.json`

### remocn-icon-arrow-up（动效图标 · Arrow Up）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Arrow Up」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-arrow-up/examples/editable.json`

### remocn-icon-at-sign（动效图标 · At Sign）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「At Sign」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-at-sign/examples/editable.json`

### remocn-icon-award（动效图标 · Award）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Award」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-award/examples/editable.json`

### remocn-icon-bar-chart-3（动效图标 · Bar Chart 3）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Bar Chart 3」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-bar-chart-3/examples/editable.json`

### remocn-icon-bell（动效图标 · Bell）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Bell」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-bell/examples/editable.json`

### remocn-icon-bookmark（动效图标 · Bookmark）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Bookmark」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-bookmark/examples/editable.json`

### remocn-icon-calendar（动效图标 · Calendar）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Calendar」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-calendar/examples/editable.json`

### remocn-icon-camera（动效图标 · Camera）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Camera」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-camera/examples/editable.json`

### remocn-icon-check（动效图标 · Check）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Check」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-check/examples/editable.json`

### remocn-icon-check-circle（动效图标 · Check Circle）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Check Circle」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-check-circle/examples/editable.json`

### remocn-icon-chevron-down（动效图标 · Chevron Down）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Chevron Down」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-chevron-down/examples/editable.json`

### remocn-icon-chevron-left（动效图标 · Chevron Left）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Chevron Left」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-chevron-left/examples/editable.json`

### remocn-icon-chevron-right（动效图标 · Chevron Right）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Chevron Right」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-chevron-right/examples/editable.json`

### remocn-icon-chevron-up（动效图标 · Chevron Up）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Chevron Up」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-chevron-up/examples/editable.json`

### remocn-icon-clock（动效图标 · Clock）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": true, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Clock」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-clock/examples/editable.json`

### remocn-icon-cloud（动效图标 · Cloud）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Cloud」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-cloud/examples/editable.json`

### remocn-icon-code（动效图标 · Code）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Code」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-code/examples/editable.json`

### remocn-icon-copy（动效图标 · Copy）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Copy」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-copy/examples/editable.json`

### remocn-icon-credit-card（动效图标 · Credit Card）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Credit Card」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-credit-card/examples/editable.json`

### remocn-icon-crown（动效图标 · Crown）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Crown」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-crown/examples/editable.json`

### remocn-icon-database（动效图标 · Database）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Database」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-database/examples/editable.json`

### remocn-icon-dollar-sign（动效图标 · Dollar Sign）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Dollar Sign」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-dollar-sign/examples/editable.json`

### remocn-icon-download（动效图标 · Download）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Download」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-download/examples/editable.json`

### remocn-icon-external-link（动效图标 · External Link）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「External Link」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-external-link/examples/editable.json`

### remocn-icon-eye（动效图标 · Eye）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Eye」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-eye/examples/editable.json`

### remocn-icon-eye-off（动效图标 · Eye Off）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Eye Off」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-eye-off/examples/editable.json`

### remocn-icon-file-text（动效图标 · File Text）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「File Text」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-file-text/examples/editable.json`

### remocn-icon-filter（动效图标 · Filter）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Filter」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-filter/examples/editable.json`

### remocn-icon-flame（动效图标 · Flame）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": true, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Flame」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-flame/examples/editable.json`

### remocn-icon-folder（动效图标 · Folder）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Folder」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-folder/examples/editable.json`

### remocn-icon-gem（动效图标 · Gem）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Gem」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-gem/examples/editable.json`

### remocn-icon-gift（动效图标 · Gift）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Gift」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-gift/examples/editable.json`

### remocn-icon-globe（动效图标 · Globe）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": true, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Globe」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-globe/examples/editable.json`

### remocn-icon-heart（动效图标 · Heart）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Heart」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-heart/examples/editable.json`

### remocn-icon-help-circle（动效图标 · Help Circle）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Help Circle」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-help-circle/examples/editable.json`

### remocn-icon-home（动效图标 · Home）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Home」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-home/examples/editable.json`

### remocn-icon-image（动效图标 · Image）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Image」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-image/examples/editable.json`

### remocn-icon-inbox（动效图标 · Inbox）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Inbox」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-inbox/examples/editable.json`

### remocn-icon-info（动效图标 · Info）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Info」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-info/examples/editable.json`

### remocn-icon-key（动效图标 · Key）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Key」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-key/examples/editable.json`

### remocn-icon-layout-grid（动效图标 · Layout Grid）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Layout Grid」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-layout-grid/examples/editable.json`

### remocn-icon-link（动效图标 · Link）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Link」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-link/examples/editable.json`

### remocn-icon-loader（动效图标 · Loader）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": true, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Loader」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-loader/examples/editable.json`

### remocn-icon-lock（动效图标 · Lock）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Lock」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-lock/examples/editable.json`

### remocn-icon-log-out（动效图标 · Log Out）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Log Out」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-log-out/examples/editable.json`

### remocn-icon-mail（动效图标 · Mail）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Mail」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-mail/examples/editable.json`

### remocn-icon-maximize（动效图标 · Maximize）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Maximize」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-maximize/examples/editable.json`

### remocn-icon-menu（动效图标 · Menu）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Menu」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-menu/examples/editable.json`

### remocn-icon-message-circle（动效图标 · Message Circle）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Message Circle」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-message-circle/examples/editable.json`

### remocn-icon-mic（动效图标 · Mic）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Mic」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-mic/examples/editable.json`

### remocn-icon-monitor（动效图标 · Monitor）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Monitor」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-monitor/examples/editable.json`

### remocn-icon-moon（动效图标 · Moon）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Moon」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-moon/examples/editable.json`

### remocn-icon-more-horizontal（动效图标 · More Horizontal）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「More Horizontal」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-more-horizontal/examples/editable.json`

### remocn-icon-package（动效图标 · Package）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Package」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-package/examples/editable.json`

### remocn-icon-party-popper（动效图标 · Party Popper）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Party Popper」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-party-popper/examples/editable.json`

### remocn-icon-pause（动效图标 · Pause）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Pause」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-pause/examples/editable.json`

### remocn-icon-pencil（动效图标 · Pencil）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Pencil」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-pencil/examples/editable.json`

### remocn-icon-phone（动效图标 · Phone）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Phone」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-phone/examples/editable.json`

### remocn-icon-play（动效图标 · Play）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Play」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-play/examples/editable.json`

### remocn-icon-plus（动效图标 · Plus）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Plus」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-plus/examples/editable.json`

### remocn-icon-plus-circle（动效图标 · Plus Circle）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Plus Circle」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-plus-circle/examples/editable.json`

### remocn-icon-refresh-cw（动效图标 · Refresh Cw）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": true, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Refresh Cw」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-refresh-cw/examples/editable.json`

### remocn-icon-rocket（动效图标 · Rocket）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Rocket」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-rocket/examples/editable.json`

### remocn-icon-save（动效图标 · Save）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Save」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-save/examples/editable.json`

### remocn-icon-search（动效图标 · Search）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Search」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-search/examples/editable.json`

### remocn-icon-send（动效图标 · Send）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Send」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-send/examples/editable.json`

### remocn-icon-settings（动效图标 · Settings）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Settings」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-settings/examples/editable.json`

### remocn-icon-share-2（动效图标 · Share 2）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Share 2」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-share-2/examples/editable.json`

### remocn-icon-shield（动效图标 · Shield）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Shield」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-shield/examples/editable.json`

### remocn-icon-shopping-cart（动效图标 · Shopping Cart）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Shopping Cart」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-shopping-cart/examples/editable.json`

### remocn-icon-skip-forward（动效图标 · Skip Forward）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Skip Forward」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-skip-forward/examples/editable.json`

### remocn-icon-smartphone（动效图标 · Smartphone）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Smartphone」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-smartphone/examples/editable.json`

### remocn-icon-sparkles（动效图标 · Sparkles）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": true, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Sparkles」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-sparkles/examples/editable.json`

### remocn-icon-star（动效图标 · Star）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Star」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-star/examples/editable.json`

### remocn-icon-sun（动效图标 · Sun）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Sun」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-sun/examples/editable.json`

### remocn-icon-tag（动效图标 · Tag）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Tag」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-tag/examples/editable.json`

### remocn-icon-target（动效图标 · Target）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Target」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-target/examples/editable.json`

### remocn-icon-terminal（动效图标 · Terminal）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Terminal」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-terminal/examples/editable.json`

### remocn-icon-thumbs-up（动效图标 · Thumbs Up）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Thumbs Up」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-thumbs-up/examples/editable.json`

### remocn-icon-timer（动效图标 · Timer）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Timer」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-timer/examples/editable.json`

### remocn-icon-trash（动效图标 · Trash）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Trash」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-trash/examples/editable.json`

### remocn-icon-trending-down（动效图标 · Trending Down）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Trending Down」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-trending-down/examples/editable.json`

### remocn-icon-trending-up（动效图标 · Trending Up）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Trending Up」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-trending-up/examples/editable.json`

### remocn-icon-trophy（动效图标 · Trophy）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Trophy」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-trophy/examples/editable.json`

### remocn-icon-upload（动效图标 · Upload）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Upload」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-upload/examples/editable.json`

### remocn-icon-user（动效图标 · User）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「User」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-user/examples/editable.json`

### remocn-icon-user-plus（动效图标 · User Plus）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「User Plus」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-user-plus/examples/editable.json`

### remocn-icon-users（动效图标 · Users）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Users」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-users/examples/editable.json`

### remocn-icon-video（动效图标 · Video）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Video」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-video/examples/editable.json`

### remocn-icon-volume-2（动效图标 · Volume 2）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Volume 2」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-volume-2/examples/editable.json`

### remocn-icon-volume-x（动效图标 · Volume X）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Volume X」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-volume-x/examples/editable.json`

### remocn-icon-wallet（动效图标 · Wallet）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Wallet」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-wallet/examples/editable.json`

### remocn-icon-x（动效图标 · X）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「X」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-x/examples/editable.json`

### remocn-icon-x-circle（动效图标 · X Circle）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「X Circle」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-x-circle/examples/editable.json`

### remocn-icon-zap（动效图标 · Zap）
- `props`：动效数据（JSON）　默认：`{"color": "#6346C8", "animation": "both", "loop": false, "size": 320, "strokeWidth": 1.7, "speed": 1}`
- 用途：线条绘入与图标动作，可调描边、颜色和速度　例句：「Zap」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-icon-zap/examples/editable.json`

### remocn-impact-shake（Impact Shake）
- `props`：可编辑的动效参数（JSON）　默认：`{"text": "LAUNCH", "intensity": 1, "impact": 7, "foregroundColor": "#FFFFFF", "backgroundColor": "#111111", "seed": 1}`
- 用途：Impact Shake，通过 props 调整可编辑的字段　例句：「Impact Shake」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-impact-shake/examples/editable.json`

### remocn-indent-steps（Indent Steps）
- `props`：可编辑的动效参数（JSON）　默认：`{"highlight": "tonight", "stagger": 20, "accent": "#3B5BFD"}`
- 用途：Indent Steps，可改 props 中列出的文案或数据　例句：「Indent Steps」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-indent-steps/examples/editable.json`

### remocn-infinite-bento-pan（Infinite Bento Pan）
- `props`：可编辑的动效参数（JSON）　默认：`{"panSpeed": 1, "accentColor": "#7c3aed"}`
- 用途：Infinite Bento Pan，通过 props 调整可编辑的字段　例句：「Infinite Bento Pan」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-infinite-bento-pan/examples/editable.json`

### remocn-infinite-marquee（Infinite Marquee）
- `props`：可编辑的动效参数（JSON）　默认：`{"text": "ship · build · animate · ", "fontSize": 120, "color": "#171717", "pixelsPerFrame": 4, "strokeColor": "#171717"}`
- 用途：Infinite Marquee，可改 props 中列出的文案或数据　例句：「Infinite Marquee」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-infinite-marquee/examples/editable.json`

### remocn-inflate（Inflate）
- `props`：可编辑的动效参数（JSON）　默认：`{"color": "#E5322D", "highlight": "#FFFFFF", "dotColor": "#111111", "backgroundColor": "#111111"}`
- 用途：Inflate，通过 props 调整可编辑的字段　例句：「Inflate」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-inflate/examples/editable.json`

### remocn-inline-highlight（Inline Highlight）
- `props`：可编辑的动效参数（JSON）　默认：`{"baseColor": "#171717", "highlightColor": "#ff5e3a"}`
- 用途：Inline Highlight，可改 props 中列出的文案或数据　例句：「Inline Highlight」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-inline-highlight/examples/editable.json`

### remocn-inline-pill-takeover（Inline Pill Takeover）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 52, "pillWidth": 260, "expandFrames": 12, "pillRevealHeightScale": 0.35, "pillGrowAt": 12, "pillGrowWidthScale": 1.08, "pillGrowHeightScale": 1.…`
- 用途：Inline Pill Takeover，可改 props 中列出的文案或数据　例句：「Inline Pill Takeover」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-inline-pill-takeover/examples/editable.json`

### remocn-introducing（Introducing）
- `props`：可编辑的动效参数（JSON）　默认：`{"eyebrow": "Introducing", "pass": 44, "stagger": 2, "accent": "#3B5BFD"}`
- 用途：Introducing，可通过 props 调整文字或数据　例句：「Introducing」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-introducing/examples/editable.json`

### remocn-isometric-build（Isometric Build）
- `props`：可编辑的动效参数（JSON）　默认：`{"grid": 5, "maxHeight": 2.2, "stagger": 2, "gap": 0.04, "seed": 4, "background": "#111111", "color": "#FFFFFF", "accent": "#E5322D"}`
- 用途：Isometric Build，可改 props 中列出的文案或数据　例句：「Isometric Build」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-isometric-build/examples/editable.json`

### remocn-italic-speed（Italic Speed）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "FASTER", "subtitle": "Ship at race pace.", "stagger": 1.2, "lean": 34, "accent": "#3B5BFD"}`
- 用途：Italic Speed，可改 props 中列出的文案或数据　例句：「Italic Speed」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-italic-speed/examples/editable.json`

### remocn-kerning-snap（Kerning Snap）
- `props`：可编辑的动效参数（JSON）　默认：`{"interval": 7, "firstSnap": 30, "accent": "#3B5BFD"}`
- 用途：Kerning Snap，可改 props 中列出的文案或数据　例句：「Kerning Snap」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-kerning-snap/examples/editable.json`

### remocn-keystroke（Keystroke）
- `props`：可编辑的动效参数（JSON）　默认：`{"platform": "mac", "accent": "#0a84ff", "size": 64, "linger": 30, "x": 0.5, "y": 0.86}`
- 用途：Keystroke，可改 props 中列出的文案或数据　例句：「Keystroke」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-keystroke/examples/editable.json`

### remocn-kinetic-center-build（Kinetic Center Build）
- `props`：可编辑的动效参数（JSON）　默认：`{"entryOffset": 88, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Kinetic Center Build，可改 props 中列出的文案或数据　例句：「Kinetic Center Build」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-kinetic-center-build/examples/editable.json`

### remocn-kinetic-morph-text（Kinetic Morph Text）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 100, "spread": 180, "rotation": 110, "morph": 0.75, "trails": 0.45, "transitionFrames": 54, "holdFrames": 42, "color": "#b4f4d9", "backgroundCol…`
- 用途：Kinetic Morph Text，可改 props 中列出的文案或数据　例句：「Kinetic Morph Text」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-kinetic-morph-text/examples/editable.json`

### remocn-launch-date（Launch Date）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "Coming soon", "order": "month-day", "accent": "#3B5BFD"}`
- 用途：Launch Date，可改 props 中列出的文案或数据　例句：「Launch Date」（意图：一个关键数字）
- 示例：`motion/templates/remocn-launch-date/examples/editable.json`

### remocn-led-ticker（Led Ticker）
- `props`：可编辑的动效参数（JSON）　默认：`{"scroll": 54, "dotSize": 0.45, "accent": "#3B5BFD"}`
- 用途：Led Ticker，可改 props 中列出的文案或数据　例句：「Led Ticker」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-led-ticker/examples/editable.json`

### remocn-letter-relay（Letter Relay）
- `props`：可编辑的动效参数（JSON）　默认：`{"hop": 10, "lift": 0.24, "accent": "#3B5BFD"}`
- 用途：Letter Relay，可改 props 中列出的文案或数据　例句：「Letter Relay」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-letter-relay/examples/editable.json`

### remocn-life-grid（Life Grid）
- `props`：可编辑的动效参数（JSON）　默认：`{"cols": 48, "density": 0.24, "framesPerGeneration": 5, "gap": 0.16, "seed": 7, "background": "#111111", "color": "#FFFFFF", "accent": "#E5322D"}`
- 用途：Life Grid，可改 props 中列出的文案或数据　例句：「Life Grid」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-life-grid/examples/editable.json`

### remocn-light-signature（Light Signature）
- `props`：可编辑的动效参数（JSON）　默认：`{"eyebrow": "The all-new", "tagline": "Launch-video scenes, ready to render.", "sweep": 40, "glow": 6, "accent": "#3B5BFD", "lightColor": "#e0202e"}`
- 用途：Light Signature，可通过 props 调整文字或数据　例句：「Light Signature」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-light-signature/examples/editable.json`

### remocn-lights-out（Lights Out）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "SHIP IT.", "beat": 10, "hold": 24, "slant": 11, "accent": "#3B5BFD"}`
- 用途：Lights Out，可改 props 中列出的文案或数据　例句：「Lights Out」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-lights-out/examples/editable.json`

### remocn-line-by-line-slide（Line-by-Line Slide）
- `props`：可编辑的动效参数（JSON）　默认：`{"distance": 48, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Line-by-Line Slide，可改 props 中列出的文案或数据　例句：「Line-by-Line Slide」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-line-by-line-slide/examples/editable.json`

### remocn-line-relief（Line Relief）
- `props`：可编辑的动效参数（JSON）　默认：`{"word": "LAUNCH", "count": 40, "sweep": 16, "accent": "#3B5BFD"}`
- 用途：Line Relief，可改 props 中列出的文案或数据　例句：「Line Relief」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-line-relief/examples/editable.json`

### remocn-liquid-fill（Liquid Fill）
- `props`：可编辑的动效参数（JSON）　默认：`{"liquidColor": "#E5322D", "outlineColor": "#FFFFFF", "bubbleColor": "#FFFFFF", "backgroundColor": "#111111"}`
- 用途：Liquid Fill，通过 props 调整可编辑的字段　例句：「Liquid Fill」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-liquid-fill/examples/editable.json`

### remocn-liquid-word（Liquid Word）
- `props`：可编辑的动效参数（JSON）　默认：`{"from": "draft", "to": "shipped", "meltAt": 12, "stagger": 3}`
- 用途：Liquid Word，可改 props 中列出的文案或数据　例句：「Liquid Word」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-liquid-word/examples/editable.json`

### remocn-live-code-compilation（Live Code Compilation）
- `props`：可编辑的动效参数（JSON）　默认：`{"accentColor": "#3b82f6"}`
- 用途：Live Code Compilation，通过 props 调整可编辑的字段　例句：「Live Code Compilation」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-live-code-compilation/examples/editable.json`

### remocn-log-rescale（Log Rescale）
- `props`：可编辑的动效参数（JSON）　默认：`{"linearLabel": "Linear", "logLabel": "Log", "morphAt": 64, "accent": "#3B5BFD"}`
- 用途：Log Rescale，可改 props 中列出的文案或数据　例句：「Log Rescale」（意图：一个关键数字）
- 示例：`motion/templates/remocn-log-rescale/examples/editable.json`

### remocn-long-shadow（Long Shadow）
- `props`：可编辑的动效参数（JSON）　默认：`{"angleFrom": 45, "angleTo": 135, "fade": 0, "shadowColor": "#ECEAE6", "background": "#FFFFFF", "iconColor": "#E5322D", "checkColor": "#FFFFFF"}`
- 用途：Long Shadow，可改 props 中列出的文案或数据　例句：「Long Shadow」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-long-shadow/examples/editable.json`

### remocn-marker-highlight（Marker Highlight）
- `props`：可编辑的动效参数（JSON）　默认：`{"markerColor": "#facc15", "baseColor": "#171717", "highlightedTextColor": "#171717", "fontSize": 72}`
- 用途：Marker Highlight，可改 props 中列出的文案或数据　例句：「Marker Highlight」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-marker-highlight/examples/editable.json`

### remocn-mask-reveal-up（Mask Reveal Up）
- `props`：可编辑的动效参数（JSON）　默认：`{"distance": 30, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Mask Reveal Up，可改 props 中列出的文案或数据　例句：「Mask Reveal Up」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-mask-reveal-up/examples/editable.json`

### remocn-matrix-decode（Matrix Decode）
- `props`：可编辑的动效参数（JSON）　默认：`{"charset": "!@#$%^&*()_+-=\u003c\u003e?/\\|", "fontSize": 72, "color": "#22c55e", "revealDuration": 60, "text": "Words in motion"}`
- 用途：Matrix Decode，可改 props 中列出的文案或数据　例句：「Matrix Decode」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-matrix-decode/examples/editable.json`

### remocn-max-q（Max Q）
- `props`：可编辑的动效参数（JSON）　默认：`{"speedLabel": "Speed", "speedUnit": "km/h", "altitudeLabel": "Altitude", "altitudeUnit": "km", "event": "Max Q", "eventDetail": "Maximum dynamic pressure", …`
- 用途：Max Q，可改 props 中列出的文案或数据　例句：「Max Q」（意图：一个关键数字）
- 示例：`motion/templates/remocn-max-q/examples/editable.json`

### remocn-micro-scale-fade（Micro Scale Fade）
- `props`：可编辑的动效参数（JSON）　默认：`{"scaleFrom": 0.96, "fontSize": 72, "color": "#171717"}`
- 用途：Micro Scale Fade，可改 props 中列出的文案或数据　例句：「Micro Scale Fade」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-micro-scale-fade/examples/editable.json`

### remocn-module-count（Module Count）
- `props`：可编辑的动效参数（JSON）　默认：`{"prefix": "", "suffix": "", "value": 48, "from": 0, "steps": 11, "stagger": 3}`
- 用途：Module Count，可通过 props 调整文字或数据　例句：「Module Count」（意图：一个关键数字）
- 示例：`motion/templates/remocn-module-count/examples/editable.json`

### remocn-moire-reveal（Moire Reveal）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "10×", "shape": "text", "lineSpacing": 7, "angle": 11, "accent": "#3B5BFD"}`
- 用途：Moire Reveal，可改 props 中列出的文案或数据　例句：「Moire Reveal」（意图：一个关键数字）
- 示例：`motion/templates/remocn-moire-reveal/examples/editable.json`

### remocn-mondrian-split（Mondrian Split）
- `props`：可编辑的动效参数（JSON）　默认：`{"seed": 7, "splits": 7, "lineWeight": 14, "expandCell": 0, "lineColor": "#121212", "redColor": "#d62d20", "yellowColor": "#f4c20d", "blueColor": "#1f4e9e", …`
- 用途：Mondrian Split，可改 props 中列出的文案或数据　例句：「Mondrian Split」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-mondrian-split/examples/editable.json`

### remocn-number-split（Number Split）
- `props`：可编辑的动效参数（JSON）　默认：`{"total": "300+", "label": "components", "hold": 36, "barHeight": 16, "accent": "#3B5BFD"}`
- 用途：Number Split，可改 props 中列出的文案或数据　例句：「Number Split」（意图：一个关键数字）
- 示例：`motion/templates/remocn-number-split/examples/editable.json`

### remocn-number-wheel（Number Wheel）
- `props`：可编辑的动效参数（JSON）　默认：`{"from": 0, "to": 24813, "fontSize": 120, "color": "#171717"}`
- 用途：Number Wheel，可改 props 中列出的文案或数据　例句：「Number Wheel」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-number-wheel/examples/editable.json`

### remocn-off-the-charts（Off The Charts）
- `props`：可编辑的动效参数（JSON）　默认：`{"unit": "%", "targetLabel": "Target", "caption": "of the Q4 target", "target": 100, "max": 150, "push": 26, "radius": 4, "accent": "#3B5BFD"}`
- 用途：Off The Charts，可改 props 中列出的文案或数据　例句：「Off The Charts」（意图：一个关键数字）
- 示例：`motion/templates/remocn-off-the-charts/examples/editable.json`

### remocn-orbit-lock（Orbit Lock）
- `props`：可编辑的动效参数（JSON）　默认：`{"moons": 3, "tilt": 64, "coreColor": "#E5322D", "moonColor": "#FFFFFF", "flashColor": "#FFFFFF", "backgroundColor": "#111111"}`
- 用途：Orbit Lock，通过 props 调整可编辑的字段　例句：「Orbit Lock」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-orbit-lock/examples/editable.json`

### remocn-outline-fill-track-text（Outline Fill Track Text）
- `props`：可编辑的动效参数（JSON）　默认：`{"leadText": "Keep", "valueText": "1000000000%", "fontSize": 368, "enterOffset": 240, "anchorOffsetX": -84, "trackDistance": 0, "wordGap": 220, "endPadding":…`
- 用途：Outline Fill Track Text，可改 props 中列出的文案或数据　例句：「Outline Fill Track Text」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-outline-fill-track-text/examples/editable.json`

### remocn-oval-type（Oval Type）
- `props`：可编辑的动效参数（JSON）　默认：`{"accentWord": 1, "beat": 9, "landLen": 18}`
- 用途：Oval Type，可改 props 中列出的文案或数据　例句：「Oval Type」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-oval-type/examples/editable.json`

### remocn-parallax-depth（Parallax Depth）
- `props`：可编辑的动效参数（JSON）　默认：`{"distance": 0.5, "push": 0.16, "seed": 3, "skyColor": "#111111", "sunColor": "#E5322D"}`
- 用途：Parallax Depth，通过 props 调整可编辑的字段　例句：「Parallax Depth」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-parallax-depth/examples/editable.json`

### remocn-path-search（Path Search）
- `props`：可编辑的动效参数（JSON）　默认：`{"startLabel": "Start", "goalLabel": "Goal", "cols": 17, "rows": 9, "accent": "#3B5BFD"}`
- 用途：Path Search，通过 props 调整可编辑的字段　例句：「Path Search」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-path-search/examples/editable.json`

### remocn-pattern-tile（Pattern Tile）
- `props`：可编辑的动效参数（JSON）　默认：`{"unit": "tiles", "zoom": 2.8, "accent": "#3B5BFD"}`
- 用途：Pattern Tile，可改 props 中列出的文案或数据　例句：「Pattern Tile」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-pattern-tile/examples/editable.json`

### remocn-pendulum-wave（Pendulum Wave）
- `props`：可编辑的动效参数（JSON）　默认：`{"count": 15, "cycles": 10, "loopFrames": 450, "background": "#111111", "color": "#FFFFFF", "accent": "#E5322D"}`
- 用途：Pendulum Wave，可改 props 中列出的文案或数据　例句：「Pendulum Wave」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-pendulum-wave/examples/editable.json`

### remocn-per-character-rise（Per Character Rise）
- `props`：可编辑的动效参数（JSON）　默认：`{"distance": 32, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Per Character Rise，可改 props 中列出的文案或数据　例句：「Per Character Rise」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-per-character-rise/examples/editable.json`

### remocn-per-word-crossfade（Per-Word Crossfade）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 72, "color": "#171717", "fromText": "Gather ideas", "toText": "Build a story"}`
- 用途：Per-Word Crossfade，可改 props 中列出的文案或数据　例句：「Per-Word Crossfade」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-per-word-crossfade/examples/editable.json`

### remocn-period-drop（Period Drop）
- `props`：可编辑的动效参数（JSON）　默认：`{"color": "#fafafa", "fontSize": 160, "dotSize": 0.2}`
- 用途：Period Drop，可改 props 中列出的文案或数据　例句：「Period Drop」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-period-drop/examples/editable.json`

### remocn-perspective-marquee（Perspective Marquee）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 84, "color": "#fafafa", "pixelsPerFrame": 2, "rotateY": -28, "rotateX": 8, "perspective": 1200, "fadeColor": "#050505"}`
- 用途：Perspective Marquee，可改 props 中列出的文案或数据　例句：「Perspective Marquee」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-perspective-marquee/examples/editable.json`

### remocn-perspective-squeeze（Perspective Squeeze）
- `props`：可编辑的动效参数（JSON）　默认：`{"lowerText": "BEST", "lineGap": 50}`
- 用途：Perspective Squeeze，可改 props 中列出的文案或数据　例句：「Perspective Squeeze」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-perspective-squeeze/examples/editable.json`

### remocn-phyllotaxis（Phyllotaxis）
- `props`：可编辑的动效参数（JSON）　默认：`{"count": 420, "size": 1, "arm": 21, "growFrames": 60, "pulseFrames": 45, "rotation": 4, "background": "#111111", "color": "#FFFFFF", "accent": "#E5322D"}`
- 用途：Phyllotaxis，可改 props 中列出的文案或数据　例句：「Phyllotaxis」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-phyllotaxis/examples/editable.json`

### remocn-pixel-bars（Pixel Bars）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "this quarter", "metric": "+64%", "stagger": 5, "rows": 14, "accent": "#3B5BFD"}`
- 用途：Pixel Bars，可通过 props 调整文字或数据　例句：「Pixel Bars」（意图：一个关键数字）
- 示例：`motion/templates/remocn-pixel-bars/examples/editable.json`

### remocn-puzzle-snap（Puzzle Snap）
- `props`：可编辑的动效参数（JSON）　默认：`{"seed": 3, "primaryColor": "#E5322D", "secondaryColor": "#FFFFFF", "sparkColor": "#FFFFFF", "backgroundColor": "#111111"}`
- 用途：Puzzle Snap，通过 props 调整可编辑的字段　例句：「Puzzle Snap」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-puzzle-snap/examples/editable.json`

### remocn-radial-bars（Radial Bars）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "2.4M", "label": "renders in the peak hour", "sweep": 54, "group": 5, "accent": "#3B5BFD"}`
- 用途：Radial Bars，可通过 props 调整文字或数据　例句：「Radial Bars」（意图：一个关键数字）
- 示例：`motion/templates/remocn-radial-bars/examples/editable.json`

### remocn-radial-burst（Radial Burst）
- `props`：可编辑的动效参数（JSON）　默认：`{"segments": 8, "radius": 210, "thickness": 30, "rotation": 135, "intensity": 1, "twist": 110, "echoes": 3, "color": "#ffffff", "accentColor": "#f4e4a7", "ba…`
- 用途：Radial Burst，可改 props 中列出的文案或数据　例句：「Radial Burst」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-radial-burst/examples/editable.json`

### remocn-raster-paint（Raster Paint）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "10x", "scanLength": 58, "trail": 12, "accent": "#3B5BFD"}`
- 用途：Raster Paint，可改 props 中列出的文案或数据　例句：「Raster Paint」（意图：一个关键数字）
- 示例：`motion/templates/remocn-raster-paint/examples/editable.json`

### remocn-replay-wipe（Replay Wipe）
- `props`：可编辑的动效参数（JSON）　默认：`{"liveLabel": "LIVE", "replayLabel": "REPLAY", "slowMoLabel": "Super slow-mo", "wipeLength": 18, "accent": "#3B5BFD"}`
- 用途：Replay Wipe，可改 props 中列出的文案或数据　例句：「Replay Wipe」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-replay-wipe/examples/editable.json`

### remocn-ridgeline（Ridgeline）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "2.6×", "caption": "more videos per team", "axisLabel": "videos per team, per month", "stagger": 7, "accent": "#3B5BFD"}`
- 用途：Ridgeline，可改 props 中列出的文案或数据　例句：「Ridgeline」（意图：一个关键数字）
- 示例：`motion/templates/remocn-ridgeline/examples/editable.json`

### remocn-ring-align（Ring Align）
- `props`：可编辑的动效参数（JSON）　默认：`{"rings": 6, "stagger": 8, "dotSize": 3.1, "accent": "#3B5BFD"}`
- 用途：Ring Align，可改 props 中列出的文案或数据　例句：「Ring Align」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-ring-align/examples/editable.json`

### remocn-rolling-number（Rolling Number）
- `props`：可编辑的动效参数（JSON）　默认：`{"from": 0, "to": 24813, "fontSize": 120, "color": "#171717"}`
- 用途：Rolling Number，可改 props 中列出的文案或数据　例句：「Rolling Number」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-rolling-number/examples/editable.json`

### remocn-row-count（Row Count）
- `props`：可编辑的动效参数（JSON）　默认：`{"prefix": "", "label": "frames rendered in every region, every night", "value": 273000, "from": 1}`
- 用途：Row Count，可通过 props 调整文字或数据　例句：「Row Count」（意图：一个关键数字）
- 示例：`motion/templates/remocn-row-count/examples/editable.json`

### remocn-rubberband-word（Rubberband Word）
- `props`：可编辑的动效参数（JSON）　默认：`{"hold": 8, "stretch": 1, "accent": "#3B5BFD"}`
- 用途：Rubberband Word，可改 props 中列出的文案或数据　例句：「Rubberband Word」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-rubberband-word/examples/editable.json`

### remocn-ruler-scrub（Ruler Scrub）
- `props`：可编辑的动效参数（JSON）　默认：`{"format": "{value}", "label": "The year launch videos became code", "from": 2012, "to": 2026, "step": 1, "scrubLength": 70, "accent": "#3B5BFD"}`
- 用途：Ruler Scrub，可改 props 中列出的文案或数据　例句：「Ruler Scrub」（意图：一个关键数字）
- 示例：`motion/templates/remocn-ruler-scrub/examples/editable.json`

### remocn-scale-down-fade（Scale Down Fade）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 72, "color": "#171717"}`
- 用途：Scale Down Fade，可改 props 中列出的文案或数据　例句：「Scale Down Fade」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-scale-down-fade/examples/editable.json`

### remocn-scan-reveal（Scan Reveal）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "Built frame by frame", "subtitle": "Launch films from components you own.", "scan": 56, "accent": "#3B5BFD"}`
- 用途：Scan Reveal，可改 props 中列出的文案或数据　例句：「Scan Reveal」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-scan-reveal/examples/editable.json`

### remocn-scrub-reveal（Scrub Reveal）
- `props`：可编辑的动效参数（JSON）　默认：`{"text": "Every frame is code. Every cut is yours. Ship the film your product deserves.", "highlight": "Every cut is yours.", "scrub": 118, "accent": "#3B5BFD"}`
- 用途：Scrub Reveal，可改 props 中列出的文案或数据　例句：「Scrub Reveal」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-scrub-reveal/examples/editable.json`

### remocn-search-reveal（Search Reveal）
- `props`：可编辑的动效参数（JSON）　默认：`{"fieldWidth": 464, "fontSize": 34, "framesPerCharacter": 4, "color": "#26232b", "fieldColor": "#ffffff", "ringColor": "#cbc5cf", "panelColor": "#a800b7", "a…`
- 用途：Search Reveal，通过 props 调整可编辑的字段　例句：「Search Reveal」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-search-reveal/examples/editable.json`

### remocn-shader-color-panels（着色动画 · Shader Color Panels）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "density": 3, "length": 1.1, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Color Panels」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-color-panels/examples/editable.json`

### remocn-shader-dot-orbit（着色动画 · Shader Dot Orbit）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "size": 1, "spreading": 1, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Dot Orbit」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-dot-orbit/examples/editable.json`

### remocn-shader-god-rays（着色动画 · Shader God Rays）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "intensity": 0.8, "density": 0.3, "bloom": 0.4, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader God Rays」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-god-rays/examples/editable.json`

### remocn-shader-grain-gradient（着色动画 · Shader Grain Gradient）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 0.6, "intensity": 0.2, "noise": 0.15, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient/examples/editable.json`

### remocn-shader-grain-gradient-arcade（着色动画 · Shader Grain Gradient Arcade）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 0.8, "intensity": 0.6, "noise": 0.35, "colorBack": "#111111"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Arcade」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-arcade/examples/editable.json`

### remocn-shader-grain-gradient-blush（着色动画 · Shader Grain Gradient Blush）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 0.9, "intensity": 0.2, "noise": 0.12, "colorBack": "#fff4ef"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Blush」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-blush/examples/editable.json`

### remocn-shader-grain-gradient-dune（着色动画 · Shader Grain Gradient Dune）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 1, "intensity": 0.35, "noise": 0.45, "colorBack": "#2b1a0e"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Dune」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-dune/examples/editable.json`

### remocn-shader-grain-gradient-horizon（着色动画 · Shader Grain Gradient Horizon）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 0.9, "intensity": 0.15, "noise": 0.25, "colorBack": "#0b1d3a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Horizon」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-horizon/examples/editable.json`

### remocn-shader-grain-gradient-nebula（着色动画 · Shader Grain Gradient Nebula）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 1, "intensity": 0.7, "noise": 0.2, "colorBack": "#05010f"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Nebula」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-nebula/examples/editable.json`

### remocn-shader-grain-gradient-orb（着色动画 · Shader Grain Gradient Orb）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 0.6, "intensity": 0.3, "noise": 0.15, "colorBack": "#0a0a12"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Orb」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-orb/examples/editable.json`

### remocn-shader-grain-gradient-sunrise（着色动画 · Shader Grain Gradient Sunrise）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 0.8, "intensity": 0.2, "noise": 0.2, "colorBack": "#1b0b2e"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Sunrise」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-sunrise/examples/editable.json`

### remocn-shader-grain-gradient-tide（着色动画 · Shader Grain Gradient Tide）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 0.6, "intensity": 0.3, "noise": 0.2, "colorBack": "#021a1f"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Tide」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-tide/examples/editable.json`

### remocn-shader-grain-gradient-ultraviolet（着色动画 · Shader Grain Gradient Ultraviolet）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "softness": 0.5, "intensity": 0.45, "noise": 0.25, "colorBack": "#0d0221"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Grain Gradient Ultraviolet」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-grain-gradient-ultraviolet/examples/editable.json`

### remocn-shader-liquid-metal（着色动画 · Shader Liquid Metal）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.1, "repetition": 1.5, "contour": 0.4, "colorBack": "#2a2a30", "colorTint": "#8a8a95"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Liquid Metal」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-liquid-metal/examples/editable.json`

### remocn-shader-mesh-gradient（着色动画 · Shader Mesh Gradient）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.6, "swirl": 0.1}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient/examples/editable.json`

### remocn-shader-mesh-gradient-aurora（着色动画 · Shader Mesh Gradient Aurora）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 1, "swirl": 0.8}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Aurora」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-aurora/examples/editable.json`

### remocn-shader-mesh-gradient-dusk（着色动画 · Shader Mesh Gradient Dusk）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.9, "swirl": 0.3}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Dusk」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-dusk/examples/editable.json`

### remocn-shader-mesh-gradient-ember（着色动画 · Shader Mesh Gradient Ember）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.8, "swirl": 0.5}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Ember」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-ember/examples/editable.json`

### remocn-shader-mesh-gradient-ink（着色动画 · Shader Mesh Gradient Ink）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 1, "swirl": 0.25}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Ink」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-ink/examples/editable.json`

### remocn-shader-mesh-gradient-lagoon（着色动画 · Shader Mesh Gradient Lagoon）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.7, "swirl": 0.35}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Lagoon」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-lagoon/examples/editable.json`

### remocn-shader-mesh-gradient-lavender（着色动画 · Shader Mesh Gradient Lavender）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.9, "swirl": 0.1}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Lavender」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-lavender/examples/editable.json`

### remocn-shader-mesh-gradient-mint（着色动画 · Shader Mesh Gradient Mint）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.8, "swirl": 0.2}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Mint」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-mint/examples/editable.json`

### remocn-shader-mesh-gradient-peach（着色动画 · Shader Mesh Gradient Peach）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.6, "swirl": 0.15}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Peach」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-peach/examples/editable.json`

### remocn-shader-mesh-gradient-synthwave（着色动画 · Shader Mesh Gradient Synthwave）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.9, "swirl": 0.3}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Mesh Gradient Synthwave」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-mesh-gradient-synthwave/examples/editable.json`

### remocn-shader-metaballs（着色动画 · Shader Metaballs）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "count": 10, "size": 0.83, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Metaballs」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-metaballs/examples/editable.json`

### remocn-shader-neuro-noise（着色动画 · Shader Neuro Noise）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "brightness": 0.05, "contrast": 0.3, "colorBack": "#12121a", "colorMid": "#4a4a68"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Neuro Noise」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-neuro-noise/examples/editable.json`

### remocn-shader-perlin-noise（着色动画 · Shader Perlin Noise）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "proportion": 0.35, "softness": 0.1, "colorBack": "#12121a", "colorFront": "#6a6a85"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Perlin Noise」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-perlin-noise/examples/editable.json`

### remocn-shader-pulsing-border（着色动画 · Shader Pulsing Border）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "thickness": 0.1, "roundness": 0.25, "intensity": 0.2, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Pulsing Border」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-pulsing-border/examples/editable.json`

### remocn-shader-simplex-noise（着色动画 · Shader Simplex Noise）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "stepsPerColor": 2, "softness": 0.1}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Simplex Noise」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-simplex-noise/examples/editable.json`

### remocn-shader-smoke-ring（着色动画 · Shader Smoke Ring）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "radius": 0.25, "thickness": 0.65, "scale": 0.8, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Smoke Ring」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-smoke-ring/examples/editable.json`

### remocn-shader-spiral（着色动画 · Shader Spiral）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "density": 1, "strokeWidth": 0.5, "softness": 0.2, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Spiral」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-spiral/examples/editable.json`

### remocn-shader-swirl（着色动画 · Shader Swirl）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 4, "twist": 0.1, "softness": 0.2, "colorBack": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl/examples/editable.json`

### remocn-shader-swirl-candy（着色动画 · Shader Swirl Candy）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 3, "twist": 0.15, "softness": 1, "colorBack": "#ffe3f1"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Candy」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-candy/examples/editable.json`

### remocn-shader-swirl-citrus（着色动画 · Shader Swirl Citrus）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 3, "twist": 0.25, "softness": 0.4, "colorBack": "#fff8e1"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Citrus」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-citrus/examples/editable.json`

### remocn-shader-swirl-ember（着色动画 · Shader Swirl Ember）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 4, "twist": 0.3, "softness": 0.8, "colorBack": "#1a0000"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Ember」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-ember/examples/editable.json`

### remocn-shader-swirl-hypno（着色动画 · Shader Swirl Hypno）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 6, "twist": 0.25, "softness": 0, "colorBack": "#0b0b0b"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Hypno」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-hypno/examples/editable.json`

### remocn-shader-swirl-lilac（着色动画 · Shader Swirl Lilac）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 2, "twist": 0.1, "softness": 1, "colorBack": "#2e1a47"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Lilac」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-lilac/examples/editable.json`

### remocn-shader-swirl-neon（着色动画 · Shader Swirl Neon）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 4, "twist": 0.25, "softness": 0.6, "colorBack": "#07001a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Neon」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-neon/examples/editable.json`

### remocn-shader-swirl-retro（着色动画 · Shader Swirl Retro）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 4, "twist": 0.2, "softness": 0, "colorBack": "#f4e9d8"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Retro」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-retro/examples/editable.json`

### remocn-shader-swirl-sunburst（着色动画 · Shader Swirl Sunburst）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 2, "twist": 0.3, "softness": 0.2, "colorBack": "#ff7a3d"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Sunburst」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-sunburst/examples/editable.json`

### remocn-shader-swirl-tide（着色动画 · Shader Swirl Tide）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "bandCount": 5, "twist": 0.2, "softness": 1, "colorBack": "#012a4a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Swirl Tide」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-swirl-tide/examples/editable.json`

### remocn-shader-voronoi（着色动画 · Shader Voronoi）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.4, "gap": 0.04, "glow": 0, "colorGap": "#12121a"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Voronoi」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-voronoi/examples/editable.json`

### remocn-shader-warp（着色动画 · Shader Warp）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.2, "swirl": 0.4, "softness": 1, "proportion": 0.5}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp/examples/editable.json`

### remocn-shader-warp-acid（着色动画 · Shader Warp Acid）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.2, "swirl": 0.7, "softness": 0.3, "proportion": 0.5}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Acid」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-acid/examples/editable.json`

### remocn-shader-warp-cream（着色动画 · Shader Warp Cream）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.1, "swirl": 0.4, "softness": 1.5, "proportion": 0.55}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Cream」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-cream/examples/editable.json`

### remocn-shader-warp-deep-sea（着色动画 · Shader Warp Deep Sea）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.15, "swirl": 0.3, "softness": 1, "proportion": 0.6}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Deep Sea」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-deep-sea/examples/editable.json`

### remocn-shader-warp-marble（着色动画 · Shader Warp Marble）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.25, "swirl": 0.9, "softness": 0.4, "proportion": 0.3}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Marble」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-marble/examples/editable.json`

### remocn-shader-warp-ocean（着色动画 · Shader Warp Ocean）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.3, "swirl": 0.5, "softness": 0.8, "proportion": 0.5}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Ocean」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-ocean/examples/editable.json`

### remocn-shader-warp-rose-gold（着色动画 · Shader Warp Rose Gold）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.1, "swirl": 0.9, "softness": 1, "proportion": 0.5}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Rose Gold」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-rose-gold/examples/editable.json`

### remocn-shader-warp-silk（着色动画 · Shader Warp Silk）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.15, "swirl": 0.6, "softness": 1, "proportion": 0.45}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Silk」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-silk/examples/editable.json`

### remocn-shader-warp-storm（着色动画 · Shader Warp Storm）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.3, "swirl": 1, "softness": 1, "proportion": 0.5}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Storm」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-storm/examples/editable.json`

### remocn-shader-warp-sunset（着色动画 · Shader Warp Sunset）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "distortion": 0.2, "swirl": 0.8, "softness": 1, "proportion": 0.5}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Warp Sunset」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-warp-sunset/examples/editable.json`

### remocn-shader-water（着色动画 · Shader Water）
- `props`：可编辑数据（JSON）　默认：`{"speed": 1, "waves": 0.3, "caustic": 0.08, "highlights": 0.06, "colorBack": "#16202b"}`
- 用途：程序化背景动画，通过 props 调整色彩和运动参数　例句：「Shader Water」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/remocn-shader-water/examples/editable.json`

### remocn-shadow-sweep-text（Shadow Sweep Text）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 96, "rise": 96, "driftLeft": 16, "shadowSoftness": 130, "color": "#aaa6b5", "backgroundColor": "#030012", "shadowColor": "#030012", "text": "Wor…`
- 用途：Shadow Sweep Text，通过 props 调整可编辑的字段　例句：「Shadow Sweep Text」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-shadow-sweep-text/examples/editable.json`

### remocn-shared-axis-z（Shared Axis Z）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 72, "color": "#171717"}`
- 用途：Shared Axis Z，可改 props 中列出的文案或数据　例句：「Shared Axis Z」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-shared-axis-z/examples/editable.json`

### remocn-sheen-slide-in（Sheen Slide In）
- `props`：可编辑的动效参数（JSON）　默认：`{"exitAt": 60, "fontSize": 72, "baseColor": "#18181b", "sheenColor": "#4f8ef7"}`
- 用途：Sheen Slide In，可改 props 中列出的文案或数据　例句：「Sheen Slide In」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-sheen-slide-in/examples/editable.json`

### remocn-shimmer-sweep（Shimmer Sweep）
- `props`：可编辑的动效参数（JSON）　默认：`{"baseColor": "#3f3f46", "shineColor": "#fafafa", "fontSize": 96}`
- 用途：Shimmer Sweep，可改 props 中列出的文案或数据　例句：「Shimmer Sweep」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-shimmer-sweep/examples/editable.json`

### remocn-short-slide-down（Short Slide Down）
- `props`：可编辑的动效参数（JSON）　默认：`{"entryOffset": 28, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Short Slide Down，可改 props 中列出的文案或数据　例句：「Short Slide Down」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-short-slide-down/examples/editable.json`

### remocn-short-slide-right（Short Slide Right）
- `props`：可编辑的动效参数（JSON）　默认：`{"distance": 24, "staggerDelay": 3, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Short Slide Right，可改 props 中列出的文案或数据　例句：「Short Slide Right」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-short-slide-right/examples/editable.json`

### remocn-shot-clock（Shot Clock）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "Shipped", "subtitle": "at the buzzer", "label": "Shot clock", "period": "Q4 · 00:24", "from": 24, "tenthsBelow": 5, "tick": 2.6, "hold": 6, "accen…`
- 用途：Shot Clock，可改 props 中列出的文案或数据　例句：「Shot Clock」（意图：一个关键数字）
- 示例：`motion/templates/remocn-shot-clock/examples/editable.json`

### remocn-simulated-cursor（Simulated Cursor）
- `props`：可编辑的动效参数（JSON）　默认：`{"color": "#ffffff", "size": 32}`
- 用途：Simulated Cursor，可改 props 中列出的文案或数据　例句：「Simulated Cursor」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-simulated-cursor/examples/editable.json`

### remocn-slash-wipe（Slash Wipe）
- `props`：可编辑的动效参数（JSON）　默认：`{"every": 56, "accent": "#3B5BFD"}`
- 用途：Slash Wipe，可改 props 中列出的文案或数据　例句：「Slash Wipe」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-slash-wipe/examples/editable.json`

### remocn-slit-scan（Slit Scan）
- `props`：可编辑的动效参数（JSON）　默认：`{"word": "Faster.", "caption": "First render in 1.8s, down from 4.7s", "slices": 120, "trail": 34, "accent": "#3B5BFD"}`
- 用途：Slit Scan，可改 props 中列出的文案或数据　例句：「Slit Scan」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-slit-scan/examples/editable.json`

### remocn-slope-chart（Slope Chart）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "6.8×", "label": "more launch videos shipped", "beforeLabel": "Before", "afterLabel": "After", "stagger": 4, "accent": "#3B5BFD"}`
- 用途：Slope Chart，可改 props 中列出的文案或数据　例句：「Slope Chart」（意图：一个关键数字）
- 示例：`motion/templates/remocn-slope-chart/examples/editable.json`

### remocn-slot-machine-roll（Slot Machine Roll）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 120, "color": "#171717"}`
- 用途：Slot Machine Roll，可改 props 中列出的文案或数据　例句：「Slot Machine Roll」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-slot-machine-roll/examples/editable.json`

### remocn-soft-blur-in（Soft Blur In）
- `props`：可编辑的动效参数（JSON）　默认：`{"blur": 12, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Soft Blur In，可改 props 中列出的文案或数据　例句：「Soft Blur In」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-soft-blur-in/examples/editable.json`

### remocn-sold-out（Sold Out）
- `props`：可编辑的动效参数（JSON）　默认：`{"unit": "LEFT", "warning": "LOW STOCK", "stamp": "SOLD OUT", "lead": "Restocking:", "tail": "every launch.", "stock": 128, "hold": 6, "angle": -11}`
- 用途：Sold Out，可改 props 中列出的文案或数据　例句：「Sold Out」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-sold-out/examples/editable.json`

### remocn-sparkline-thread（Sparkline Thread）
- `props`：可编辑的动效参数（JSON）　默认：`{"metric": "+212%", "label": "weekly renders", "stagger": 2, "drawDuration": 42, "accent": "#3B5BFD"}`
- 用途：Sparkline Thread，可改 props 中列出的文案或数据　例句：「Sparkline Thread」（意图：一个关键数字）
- 示例：`motion/templates/remocn-sparkline-thread/examples/editable.json`

### remocn-speed-lines（Speed Lines）
- `props`：可编辑的动效参数（JSON）　默认：`{"mode": "trail", "count": 12, "weight": 2, "spread": 96, "duration": 14, "bounce": 0.5, "squash": 0.5, "x": 0.5, "y": 0.5, "color": "#ffffff", "seed": 1}`
- 用途：Speed Lines，可改 props 中列出的文案或数据　例句：「Speed Lines」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-speed-lines/examples/editable.json`

### remocn-speed-ramp-word（Speed Ramp Word）
- `props`：可编辑的动效参数（JSON）　默认：`{"text": "Everything changes in an instant.", "keyWord": "instant", "accent": "#3B5BFD"}`
- 用途：Speed Ramp Word，可改 props 中列出的文案或数据　例句：「Speed Ramp Word」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-speed-ramp-word/examples/editable.json`

### remocn-split-flash（Split Flash）
- `props`：可编辑的动效参数（JSON）　默认：`{"time": "1:12.408", "delta": "−0.412", "label": "Lap time", "flashLabel": "Fastest lap", "freezeAt": 42, "accent": "#3B5BFD"}`
- 用途：Split Flash，可改 props 中列出的文案或数据　例句：「Split Flash」（意图：一个关键数字）
- 示例：`motion/templates/remocn-split-flash/examples/editable.json`

### remocn-split-word（Split Word）
- `props`：可编辑的动效参数（JSON）　默认：`{"insert": "Available", "stagger": 3, "hold": 14, "accent": "#3B5BFD"}`
- 用途：Split Word，可改 props 中列出的文案或数据　例句：「Split Word」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-split-word/examples/editable.json`

### remocn-spotlight（Spotlight）
- `props`：可编辑的动效参数（JSON）　默认：`{"dim": 0.16, "beamColor": "#FFFFFF", "stageColor": "#111111"}`
- 用途：Spotlight，通过 props 调整可编辑的字段　例句：「Spotlight」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-spotlight/examples/editable.json`

### remocn-spring-bars（Spring Bars）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "3.4×", "caption": "Least sag under the same load", "accentIndex": 4, "stagger": 3, "coils": 11, "accent": "#3B5BFD"}`
- 用途：Spring Bars，可通过 props 调整文字或数据　例句：「Spring Bars」（意图：一个关键数字）
- 示例：`motion/templates/remocn-spring-bars/examples/editable.json`

### remocn-spring-scale-in（Spring Scale In）
- `props`：可编辑的动效参数（JSON）　默认：`{"staggerDelay": 3, "scaleFrom": 0.7, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Spring Scale In，可改 props 中列出的文案或数据　例句：「Spring Scale In」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-spring-scale-in/examples/editable.json`

### remocn-squeeze-in（Squeeze In）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 72, "stagger": 3, "squeeze": 0.03, "color": "#171717", "text": "Words in motion"}`
- 用途：Squeeze In，可改 props 中列出的文案或数据　例句：「Squeeze In」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-squeeze-in/examples/editable.json`

### remocn-squiggle（Squiggle）
- `props`：可编辑的动效参数（JSON）　默认：`{"shape": "wave", "color": "#ffffff", "weight": 3, "amplitude": 14, "wavelength": 48, "length": 320, "angle": 0, "x": 0.375, "y": 0.5, "settle": 0.5, "hold":…`
- 用途：Squiggle，可改 props 中列出的文案或数据　例句：「Squiggle」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-squiggle/examples/editable.json`

### remocn-squircle-wave（Squircle Wave）
- `props`：可编辑的动效参数（JSON）　默认：`{"sweep": 70, "angle": 16, "accent": "#3B5BFD"}`
- 用途：Squircle Wave，可改 props 中列出的文案或数据　例句：「Squircle Wave」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-squircle-wave/examples/editable.json`

### remocn-stack-letters（Stack Letters）
- `props`：可编辑的动效参数（JSON）　默认：`{"stagger": 8, "hold": 9, "accent": "#3B5BFD"}`
- 用途：Stack Letters，可改 props 中列出的文案或数据　例句：「Stack Letters」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-stack-letters/examples/editable.json`

### remocn-staggered-fade-up（Staggered Fade Up）
- `props`：可编辑的动效参数（JSON）　默认：`{"distance": 20, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Staggered Fade Up，可改 props 中列出的文案或数据　例句：「Staggered Fade Up」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-staggered-fade-up/examples/editable.json`

### remocn-strikethrough-replace（Strikethrough Replace）
- `props`：可编辑的动效参数（JSON）　默认：`{"lineColor": "#ff5e3a", "color": "#171717"}`
- 用途：Strikethrough Replace，可改 props 中列出的文案或数据　例句：「Strikethrough Replace」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-strikethrough-replace/examples/editable.json`

### remocn-string-art（String Art）
- `props`：可编辑的动效参数（JSON）　默认：`{"pins": 200, "from": 2, "to": 4, "morphFrames": 240, "sweep": 0.08, "threadOpacity": 0.42, "background": "#111111", "color": "#FFFFFF", "accent": "#E5322D"}`
- 用途：String Art，可改 props 中列出的文案或数据　例句：「String Art」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-string-art/examples/editable.json`

### remocn-stripe-mask（Stripe Mask）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "Faster. Every frame.", "slant": 18, "stagger": 5, "hold": 10, "accent": "#3B5BFD"}`
- 用途：Stripe Mask，可改 props 中列出的文案或数据　例句：「Stripe Mask」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-stripe-mask/examples/editable.json`

### remocn-studio-reflection（Studio Reflection）
- `props`：可编辑的动效参数（JSON）　默认：`{"value": "250+", "label": "launch-ready scenes, one command away", "eyebrow": "In the library", "captionAt": 50, "accent": "#3B5BFD"}`
- 用途：Studio Reflection，可改 props 中列出的文案或数据　例句：「Studio Reflection」（意图：一个关键数字）
- 示例：`motion/templates/remocn-studio-reflection/examples/editable.json`

### remocn-synthwave（Synthwave）
- `props`：可编辑的动效参数（JSON）　默认：`{"gridSpeed": 2, "horizon": 0.6, "grid": "#E5322D", "sunTop": "#FFC46B", "sunBottom": "#E5322D", "skyHorizon": "#3B0C10"}`
- 用途：Synthwave，通过 props 调整可编辑的字段　例句：「Synthwave」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-synthwave/examples/editable.json`

### remocn-t-minus（T Minus）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "Liftoff", "stage": "Stage 1", "status": "Go", "from": 10, "beat": 8, "bloom": 1, "accent": "#3B5BFD"}`
- 用途：T Minus，可改 props 中列出的文案或数据　例句：「T Minus」（意图：一个关键数字）
- 示例：`motion/templates/remocn-t-minus/examples/editable.json`

### remocn-tally-marks（Tally Marks）
- `props`：可编辑的动效参数（JSON）　默认：`{"label": "videos rendered on launch day", "value": 1240, "rows": 4, "groupsPerRow": 9, "strokeWidth": 9, "stagger": 2, "accent": "#3B5BFD"}`
- 用途：Tally Marks，可改 props 中列出的文案或数据　例句：「Tally Marks」（意图：一个关键数字）
- 示例：`motion/templates/remocn-tally-marks/examples/editable.json`

### remocn-thin-slab（Thin Slab）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "title": "Time to your first launch video", "radius": 14, "squeezeDuration": 36}`
- 用途：Thin Slab，可改 props 中列出的文案或数据　例句：「Thin Slab」（意图：一个关键数字）
- 示例：`motion/templates/remocn-thin-slab/examples/editable.json`

### remocn-three-steps（Three Steps）
- `props`：可编辑的动效参数（JSON）　默认：`{"eyebrow": "How it works", "outcome": "Your launch video, shipped", "travel": 18, "pause": 10, "accent": "#3B5BFD"}`
- 用途：Three Steps，可通过 props 调整文字或数据　例句：「Three Steps」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-three-steps/examples/editable.json`

### remocn-tile-wave（Tile Wave）
- `props`：可编辑的动效参数（JSON）　默认：`{"from": "Idea.", "to": "Shipped.", "rows": 8, "spread": 26, "swap": 22, "accent": "#3B5BFD"}`
- 用途：Tile Wave，可改 props 中列出的文案或数据　例句：「Tile Wave」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-tile-wave/examples/editable.json`

### remocn-timer-duel（Timer Duel）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "beforeLabel": "Before", "before": 2718.4, "after": 70.9, "chase": 50}`
- 用途：Timer Duel，可改 props 中列出的文案或数据　例句：「Timer Duel」（意图：一个关键数字）
- 示例：`motion/templates/remocn-timer-duel/examples/editable.json`

### remocn-tiny-planet（Tiny Planet）
- `props`：可编辑的动效参数（JSON）　默认：`{"buildings": 26, "spin": 0.7, "seed": 4, "skyColor": "#111111", "sunColor": "#E5322D", "buildingColor": "#FFFFFF", "groundColor": "#262626"}`
- 用途：Tiny Planet，通过 props 调整可编辑的字段　例句：「Tiny Planet」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-tiny-planet/examples/editable.json`

### remocn-top-down-letters（Top-Down Letters）
- `props`：可编辑的动效参数（JSON）　默认：`{"staggerDelay": 3, "distance": 46, "fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Top-Down Letters，可改 props 中列出的文案或数据　例句：「Top-Down Letters」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-top-down-letters/examples/editable.json`

### remocn-topo-lines（Topo Lines）
- `props`：可编辑的动效参数（JSON）　默认：`{"levels": 16, "peaks": 3, "highlight": 9, "indexEvery": 4, "loopFrames": 300, "seed": 2, "background": "#111111", "color": "#FFFFFF", "accent": "#E5322D"}`
- 用途：Topo Lines，可改 props 中列出的文案或数据　例句：「Topo Lines」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-topo-lines/examples/editable.json`

### remocn-torn-edge（Torn Edge）
- `props`：可编辑的动效参数（JSON）　默认：`{"title": "Make it yours.", "tear": 34, "spread": 0.205, "accent": "#3B5BFD"}`
- 用途：Torn Edge，可改 props 中列出的文案或数据　例句：「Torn Edge」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-torn-edge/examples/editable.json`

### remocn-tracking-in（Tracking In）
- `props`：可编辑的动效参数（JSON）　默认：`{"startTracking": 0.5, "startBlur": 12, "fontSize": 96, "color": "#171717"}`
- 用途：Tracking In，可改 props 中列出的文案或数据　例句：「Tracking In」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-tracking-in/examples/editable.json`

### remocn-treemap-split（Treemap Split）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "split": 22, "radius": 6}`
- 用途：Treemap Split，可改 props 中列出的文案或数据　例句：「Treemap Split」（意图：一个关键数字）
- 示例：`motion/templates/remocn-treemap-split/examples/editable.json`

### remocn-trim-burst（Trim Burst）
- `props`：可编辑的动效参数（JSON）　默认：`{"count": 8, "innerRadius": 16, "reach": 64, "strokeLength": 56, "weight": 2, "rotation": 0, "spread": 360, "jitter": 0.5, "cap": "round", "color": "#ffffff"…`
- 用途：Trim Burst，可改 props 中列出的文案或数据　例句：「Trim Burst」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-trim-burst/examples/editable.json`

### remocn-truchet-flip（Truchet Flip）
- `props`：可编辑的动效参数（JSON）　默认：`{"tiles": 10, "weight": 0.2, "passes": 2, "waveMode": "radial", "resolve": "rings", "variant": "stroke", "color": "#ffffff", "secondaryColor": "#ffffff", "se…`
- 用途：Truchet Flip，可改 props 中列出的文案或数据　例句：「Truchet Flip」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-truchet-flip/examples/editable.json`

### remocn-turntable（Turntable）
- `props`：可编辑的动效参数（JSON）　默认：`{"turns": 1, "thickness": 22, "tilt": 8, "frontColor": "#E5322D", "edgeColor": "#A3201C", "backColor": "#F2F2F2", "backgroundColor": "#111111"}`
- 用途：Turntable，通过 props 调整可编辑的字段　例句：「Turntable」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-turntable/examples/editable.json`

### remocn-type-fossil（Type Fossil）
- `props`：可编辑的动效参数（JSON）　默认：`{"layers": 16, "depth": 100, "fontSize": 220, "color": "#302b26", "accentColor": "#a800b7", "backgroundColor": "#eeeae2"}`
- 用途：Type Fossil，可改 props 中列出的文案或数据　例句：「Type Fossil」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-type-fossil/examples/editable.json`

### remocn-type-repeater（Type Repeater）
- `props`：可编辑的动效参数（JSON）　默认：`{"text": "Repeat", "mode": "tunnel", "accent": "#fafafa", "copies": 12, "fontSize": 110}`
- 用途：Type Repeater，可改 props 中列出的文案或数据　例句：「Type Repeater」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-type-repeater/examples/editable.json`

### remocn-type-wall（Type Wall）
- `props`：可编辑的动效参数（JSON）　默认：`{"text": "MOTION", "separator": "·", "color": "#fafafa", "fontSize": 64, "seed": 7}`
- 用途：Type Wall，可改 props 中列出的文案或数据　例句：「Type Wall」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-type-wall/examples/editable.json`

### remocn-typed-split-wipe（Typed Split Wipe）
- `props`：可编辑的动效参数（JSON）　默认：`{"exitAt": 50, "wordStagger": 4, "anchorShift": -72, "fontSize": 42, "color": "#e8e8e8", "prefix": "Meet the", "anchor": "next", "suffix": "reading session"}`
- 用途：Typed Split Wipe，可改 props 中列出的文案或数据　例句：「Typed Split Wipe」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-typed-split-wipe/examples/editable.json`

### remocn-typo-fix（Typo Fix）
- `props`：可编辑的动效参数（JSON）　默认：`{"before": "", "fixAt": 44, "accent": "#3B5BFD"}`
- 用途：Typo Fix，可改 props 中列出的文案或数据　例句：「Typo Fix」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-typo-fix/examples/editable.json`

### remocn-unit-grid（Unit Grid）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "caption": "1 in 3 teams ship weekly", "total": 100, "highlighted": 33, "flip": 10, "dotSize": 0.34}`
- 用途：Unit Grid，可改 props 中列出的文案或数据　例句：「Unit Grid」（意图：一个关键数字）
- 示例：`motion/templates/remocn-unit-grid/examples/editable.json`

### remocn-uptime-strip（Uptime Strip）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "value": "99.99%", "label": "uptime", "days": 90, "agoLabel": "days ago", "todayLabel": "Today", "stagger": 2}`
- 用途：Uptime Strip，可通过 props 调整文字或数据　例句：「Uptime Strip」（意图：一个关键数字）
- 示例：`motion/templates/remocn-uptime-strip/examples/editable.json`

### remocn-waterfall-chart（Waterfall Chart）
- `props`：可编辑的动效参数（JSON）　默认：`{"accent": "#3B5BFD", "totalLabel": "MRR", "title": "Net revenue, Q3", "grow": 15, "radius": 2}`
- 用途：Waterfall Chart，可通过 props 调整文字或数据　例句：「Waterfall Chart」（意图：一个关键数字）
- 示例：`motion/templates/remocn-waterfall-chart/examples/editable.json`

### remocn-waveform-title（Waveform Title）
- `props`：可编辑的动效参数（JSON）　默认：`{"accentWords": 1, "stagger": 4, "accent": "#3B5BFD"}`
- 用途：Waveform Title，可改 props 中列出的文案或数据　例句：「Waveform Title」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-waveform-title/examples/editable.json`

### remocn-weight-wave（Weight Wave）
- `props`：可编辑的动效参数（JSON）　默认：`{"from": 100, "peak": 500, "settle": 460, "waves": 2, "waveLength": 46, "accent": "#3B5BFD"}`
- 用途：Weight Wave，可改 props 中列出的文案或数据　例句：「Weight Wave」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-weight-wave/examples/editable.json`

### remocn-word-acts（Word Acts）
- `props`：可编辑的动效参数（JSON）　默认：`{"hold": 32, "accent": "#3B5BFD"}`
- 用途：Word Acts，可改 props 中列出的文案或数据　例句：「Word Acts」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-word-acts/examples/editable.json`

### remocn-word-insert（Word Insert）
- `props`：可编辑的动效参数（JSON）　默认：`{"beat": 50, "stagger": 3, "accent": "#3B5BFD"}`
- 用途：Word Insert，可改 props 中列出的文案或数据　例句：「Word Insert」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-word-insert/examples/editable.json`

### remocn-word-ladder（Word Ladder）
- `props`：可编辑的动效参数（JSON）　默认：`{"rung": 24, "stagger": 3, "accent": "#3B5BFD"}`
- 用途：Word Ladder，可改 props 中列出的文案或数据　例句：「Word Ladder」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-word-ladder/examples/editable.json`

### remocn-word-push（Word Push）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 72, "color": "#171717", "text": "Words in motion"}`
- 用途：Word Push，可改 props 中列出的文案或数据　例句：「Word Push」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-word-push/examples/editable.json`

### remocn-word-stack（Word Stack）
- `props`：可编辑的动效参数（JSON）　默认：`{"beat": 17, "accent": "#3B5BFD"}`
- 用途：Word Stack，可改 props 中列出的文案或数据　例句：「Word Stack」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-word-stack/examples/editable.json`

### remocn-word-stream（Word Stream）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 72, "drift": 2, "color": "#171717", "text": "Words in motion"}`
- 用途：Word Stream，可改 props 中列出的文案或数据　例句：「Word Stream」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-word-stream/examples/editable.json`

### remocn-wrapped-squash（Wrapped Squash）
- `props`：可编辑的动效参数（JSON）　默认：`{"beat": 26, "accent": "#3B5BFD"}`
- 用途：Wrapped Squash，可改 props 中列出的文案或数据　例句：「Wrapped Squash」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-wrapped-squash/examples/editable.json`

### remocn-x-ray-scan（X-Ray Scan）
- `props`：可编辑的动效参数（JSON）　默认：`{"direction": "horizontal", "shell": "#E5322D", "accent": "#E5322D", "line": "#FFFFFF", "background": "#111111"}`
- 用途：X-Ray Scan，通过 props 调整可编辑的字段　例句：「X-Ray Scan」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-x-ray-scan/examples/editable.json`

### remocn-zoom-words（Zoom Words）
- `props`：可编辑的动效参数（JSON）　默认：`{"fontSize": 64, "wordGap": 12, "zoom": 2.2, "anchor": 0.5, "blur": 0.04, "color": "#cfc2ff", "text": "Words in motion"}`
- 用途：Zoom Words，可通过 props 调整文字或数据　例句：「Zoom Words」（意图：开场钩子 / 片名）
- 示例：`motion/templates/remocn-zoom-words/examples/editable.json`

### retro-lesson（老科普小课堂）
- `kicker`：片头小字　默认：`知识小课堂`
- `title`：这节讲什么　默认：`为什么 AI 会一本正经地胡说`
- `points`：要点 JSON：["…"] 2–4 条　默认：`["它在猜下一个字", "猜得像，不等于对", "给它资料，它就少猜"]`
- 用途：老科普片口吻讲一个知识点，轻松有梗　例句：「小朋友们，今天我们来认识一下什么叫 API。」（意图：定义 / 讲一个概念）
- 示例：`motion/templates/retro-lesson/examples/hallu.json`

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

### shotcraft-autolayout-gap-dial（Autolayout Gap Dial）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Auto layout · Gap"}`
- 用途：Autolayout Gap Dial，文字与数据可在 props 中编辑　例句：「Autolayout Gap Dial」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-autolayout-gap-dial/examples/editable.json`

### shotcraft-avatar-bracket-carousel（Avatar Bracket Carousel）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Your"}`
- 用途：Avatar Bracket Carousel，文字与数据可在 props 中编辑　例句：「Avatar Bracket Carousel」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-avatar-bracket-carousel/examples/editable.json`

### shotcraft-avatar-grid-radial-build-colorize（Avatar Grid Radial Build Colorize）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Let's bring them back in"}`
- 用途：Avatar Grid Radial Build Colorize，文字与数据可在 props 中编辑　例句：「Avatar Grid Radial Build Colorize」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-avatar-grid-radial-build-colorize/examples/editable.json`

### shotcraft-basic-3d-scene（Basic 3D Scene）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Chapter ·"}`
- 用途：演示Basic 3D Scene，可改镜头内文字　例句：「Basic 3D Scene」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-basic-3d-scene/examples/editable.json`

### shotcraft-beat-step-list-theme-cycle（Beat Step List Theme Cycle）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "THEME"}`
- 用途：演示Beat Step List Theme Cycle，可改镜头内文字　例句：「Beat Step List Theme Cycle」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-beat-step-list-theme-cycle/examples/editable.json`

### shotcraft-blur-slide（Blur Slide）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "N° 07 — OCTOBER 2026"}`
- 用途：演示Blur Slide，可改镜头内文字　例句：「Blur Slide」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-blur-slide/examples/editable.json`

### shotcraft-bottom-push-stack-wipe（Bottom Push Stack Wipe）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "# launch-film"}`
- 用途：演示Bottom Push Stack Wipe，可改镜头内文字　例句：「Bottom Push Stack Wipe」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-bottom-push-stack-wipe/examples/editable.json`

### shotcraft-brace-expand（Brace Expand）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "// shot recipes for your agent"}`
- 用途：Brace Expand，文字与数据可在 props 中编辑　例句：「Brace Expand」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-brace-expand/examples/editable.json`

### shotcraft-brand-frame-snap（Brand Frame Snap）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Landing"}`
- 用途：演示Brand Frame Snap，可改镜头内文字　例句：「Brand Frame Snap」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-brand-frame-snap/examples/editable.json`

### shotcraft-canvas-materialize-moves（Canvas Materialize Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "7 tables · 6 links"}`
- 用途：Canvas Materialize Moves，文字与数据可在 props 中编辑　例句：「Canvas Materialize Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-canvas-materialize-moves/examples/editable.json`

### shotcraft-card-flip-reveal（Card Flip Reveal）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Make a 30s launch film,"}`
- 用途：Card Flip Reveal，文字与数据可在 props 中编辑　例句：「Card Flip Reveal」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-card-flip-reveal/examples/editable.json`

### shotcraft-card-flock-tumble（Card Flock Tumble）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "CRAFT THE SHOT  ·  CRAFT THE SHOT  ·  CRAFT THE SHOT  ·  "}`
- 用途：演示Card Flock Tumble，可改镜头内文字　例句：「Card Flock Tumble」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-card-flock-tumble/examples/editable.json`

### shotcraft-card-stack（Card Stack）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Nine shot recipes. Every one ready to render."}`
- 用途：演示Card Stack，可改镜头内文字　例句：「Card Stack」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-card-stack/examples/editable.json`

### shotcraft-carousel-3d（Carousel 3D）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "1080P · 30 FPS"}`
- 用途：演示Carousel 3D，可改镜头内文字　例句：「Carousel 3D」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-carousel-3d/examples/editable.json`

### shotcraft-chart-live-moves（Chart Live Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Chart Live Moves，可改镜头内文字　例句：「Chart Live Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-chart-live-moves/examples/editable.json`

### shotcraft-chip-grid-single-select-blackout（Chip Grid Single Select Blackout）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Chip Grid Single Select Blackout，可改镜头内文字　例句：「Chip Grid Single Select Blackout」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-chip-grid-single-select-blackout/examples/editable.json`

### shotcraft-circle-match-iris（Circle Match Iris）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Circle Match Iris，可改镜头内文字　例句：「Circle Match Iris」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-circle-match-iris/examples/editable.json`

### shotcraft-cloner-depth-echo（Cloner Depth Echo）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "launch-film"}`
- 用途：演示Cloner Depth Echo，可改镜头内文字　例句：「Cloner Depth Echo」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-cloner-depth-echo/examples/editable.json`

### shotcraft-collab-cursor-moves（Collab Cursor Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Project brief"}`
- 用途：演示Collab Cursor Moves，可改镜头内文字　例句：「Collab Cursor Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-collab-cursor-moves/examples/editable.json`

### shotcraft-counter-confetti（Counter Confetti）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "METRIC THIS WEEK"}`
- 用途：Counter Confetti，文字与数据可在 props 中编辑　例句：「Counter Confetti」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-counter-confetti/examples/editable.json`

### shotcraft-cursor-flyover（Cursor Flyover）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "48.2k"}`
- 用途：演示Cursor Flyover，可改镜头内文字　例句：「Cursor Flyover」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-cursor-flyover/examples/editable.json`

### shotcraft-dashboard-glow-highlight-pill（Dashboard Glow Highlight Pill）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Ready."}`
- 用途：Dashboard Glow Highlight Pill，文字与数据可在 props 中编辑　例句：「Dashboard Glow Highlight Pill」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-dashboard-glow-highlight-pill/examples/editable.json`

### shotcraft-dataviz-landscape-open（Dataviz Landscape Open）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "· shot recipes"}`
- 用途：Dataviz Landscape Open，文字与数据可在 props 中编辑　例句：「Dataviz Landscape Open」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-dataviz-landscape-open/examples/editable.json`

### shotcraft-draw-svg-trace（Draw Svg Trace）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "LAUNCH FILM · RENDER"}`
- 用途：演示Draw Svg Trace，可改镜头内文字　例句：「Draw Svg Trace」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-draw-svg-trace/examples/editable.json`

### shotcraft-edit-hook-moves（Edit Hook Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "ACME"}`
- 用途：Edit Hook Moves，文字与数据可在 props 中编辑　例句：「Edit Hook Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-edit-hook-moves/examples/editable.json`

### shotcraft-fui-hud-moves（Fui Hud Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "LINE UNFOLD PANEL"}`
- 用途：Fui Hud Moves，文字与数据可在 props 中编辑　例句：「Fui Hud Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-fui-hud-moves/examples/editable.json`

### shotcraft-gauge-readout-moves（Gauge Readout Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Render node health"}`
- 用途：演示Gauge Readout Moves，可改镜头内文字　例句：「Gauge Readout Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-gauge-readout-moves/examples/editable.json`

### shotcraft-glass-pill-dictation-typing（Glass Pill Dictation Typing）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Glass Pill Dictation Typing，可改镜头内文字　例句：「Glass Pill Dictation Typing」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-glass-pill-dictation-typing/examples/editable.json`

### shotcraft-glitch-cycle（Glitch Cycle）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "STEP"}`
- 用途：演示Glitch Cycle，可改镜头内文字　例句：「Glitch Cycle」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-glitch-cycle/examples/editable.json`

### shotcraft-gradient-transition（Gradient Transition）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Introducing"}`
- 用途：演示Gradient Transition，可改镜头内文字　例句：「Gradient Transition」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-gradient-transition/examples/editable.json`

### shotcraft-gradient-word-sweep（Gradient Word Sweep）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Supercharged"}`
- 用途：Gradient Word Sweep，可通过 props 调整文字或数据　例句：「Gradient Word Sweep」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-gradient-word-sweep/examples/editable.json`

### shotcraft-grain-dissolve（Grain Dissolve）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Grain Dissolve，可改镜头内文字　例句：「Grain Dissolve」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-grain-dissolve/examples/editable.json`

### shotcraft-graze-face-tour（Graze Face Tour）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "List"}`
- 用途：演示Graze Face Tour，可改镜头内文字　例句：「Graze Face Tour」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-graze-face-tour/examples/editable.json`

### shotcraft-hashtag-to-pill-materialize（Hashtag To Pill Materialize）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "shots"}`
- 用途：Hashtag To Pill Materialize，文字与数据可在 props 中编辑　例句：「Hashtag To Pill Materialize」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-hashtag-to-pill-materialize/examples/editable.json`

### shotcraft-hatch-depth（Hatch Depth）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "METRICS"}`
- 用途：Hatch Depth，文字与数据可在 props 中编辑　例句：「Hatch Depth」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-hatch-depth/examples/editable.json`

### shotcraft-icon-performance-moves（Icon Performance Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "New in"}`
- 用途：演示Icon Performance Moves，可改镜头内文字　例句：「Icon Performance Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-icon-performance-moves/examples/editable.json`

### shotcraft-input-trigger-moves（Input Trigger Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Deploy"}`
- 用途：Input Trigger Moves，文字与数据可在 props 中编辑　例句：「Input Trigger Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-input-trigger-moves/examples/editable.json`

### shotcraft-light-play-moves（Light Play Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "10x"}`
- 用途：Light Play Moves，文字与数据可在 props 中编辑　例句：「Light Play Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-light-play-moves/examples/editable.json`

### shotcraft-line-boil（Line Boil）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "ALIVE"}`
- 用途：Line Boil，文字与数据可在 props 中编辑　例句：「Line Boil」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-line-boil/examples/editable.json`

### shotcraft-line-carry-transition（Line Carry Transition）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "FRAME"}`
- 用途：Line Carry Transition，文字与数据可在 props 中编辑　例句：「Line Carry Transition」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-line-carry-transition/examples/editable.json`

### shotcraft-list-reveal（List Reveal）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Every shot,\nwithin reach."}`
- 用途：演示List Reveal，可改镜头内文字　例句：「List Reveal」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-list-reveal/examples/editable.json`

### shotcraft-marker-underline-title（Marker Underline Title）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Meet the"}`
- 用途：演示Marker Underline Title，可改镜头内文字　例句：「Marker Underline Title」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-marker-underline-title/examples/editable.json`

### shotcraft-mosaic-reframe（Mosaic Reframe）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Mosaic Reframe，可改镜头内文字　例句：「Mosaic Reframe」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-mosaic-reframe/examples/editable.json`

### shotcraft-neon-frame-forerun（Neon Frame Forerun）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Neon Frame Forerun，可改镜头内文字　例句：「Neon Frame Forerun」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-neon-frame-forerun/examples/editable.json`

### shotcraft-neon-frame-orbit-drop（Neon Frame Orbit Drop）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Neon Frame Orbit Drop，可改镜头内文字　例句：「Neon Frame Orbit Drop」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-neon-frame-orbit-drop/examples/editable.json`

### shotcraft-orbit-ring-title-open（Orbit Ring Title Open）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "RELEASE NOTES · 4.2"}`
- 用途：演示Orbit Ring Title Open，可改镜头内文字　例句：「Orbit Ring Title Open」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-orbit-ring-title-open/examples/editable.json`

### shotcraft-outline-word-fill（Outline Word Fill）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "BEFORE"}`
- 用途：演示Outline Word Fill，可改镜头内文字　例句：「Outline Word Fill」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-outline-word-fill/examples/editable.json`

### shotcraft-overhead-camera-moves（Overhead Camera Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Overhead Camera Moves，可改镜头内文字　例句：「Overhead Camera Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-overhead-camera-moves/examples/editable.json`

### shotcraft-page-turn-transitions（Page Turn Transitions）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Current release"}`
- 用途：演示Page Turn Transitions，可改镜头内文字　例句：「Page Turn Transitions」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-page-turn-transitions/examples/editable.json`

### shotcraft-panel-grid-moves（Panel Grid Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Craft\nthe shot."}`
- 用途：演示Panel Grid Moves，可改镜头内文字　例句：「Panel Grid Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-panel-grid-moves/examples/editable.json`

### shotcraft-paper-plane-messenger（Paper Plane Messenger）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Send ➤"}`
- 用途：Paper Plane Messenger，文字与数据可在 props 中编辑　例句：「Paper Plane Messenger」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-paper-plane-messenger/examples/editable.json`

### shotcraft-pill-chip-slot-cycle-handled（Pill Chip Slot Cycle Handled）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Your"}`
- 用途：Pill Chip Slot Cycle Handled，文字与数据可在 props 中编辑　例句：「Pill Chip Slot Cycle Handled」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-pill-chip-slot-cycle-handled/examples/editable.json`

### shotcraft-pill-slot-cycle（Pill Slot Cycle）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "do it all."}`
- 用途：Pill Slot Cycle，文字与数据可在 props 中编辑　例句：「Pill Slot Cycle」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-pill-slot-cycle/examples/editable.json`

### shotcraft-print-texture-transitions（Print Texture Transitions）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "CHAPTER 02"}`
- 用途：Print Texture Transitions，文字与数据可在 props 中编辑　例句：「Print Texture Transitions」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-print-texture-transitions/examples/editable.json`

### shotcraft-product-card-progressive-assemble（Product Card Progressive Assemble）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Free"}`
- 用途：演示Product Card Progressive Assemble，可改镜头内文字　例句：「Product Card Progressive Assemble」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-product-card-progressive-assemble/examples/editable.json`

### shotcraft-quad-split-parallel-scenes（Quad Split Parallel Scenes）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Quad Split Parallel Scenes，可改镜头内文字　例句：「Quad Split Parallel Scenes」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-quad-split-parallel-scenes/examples/editable.json`

### shotcraft-radial-ripple-phone-chips（Radial Ripple Phone Chips）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Today · 3 new shots"}`
- 用途：演示Radial Ripple Phone Chips，可改镜头内文字　例句：「Radial Ripple Phone Chips」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-radial-ripple-phone-chips/examples/editable.json`

### shotcraft-runway-ground-skim（Runway Ground Skim）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "ClickUp"}`
- 用途：Runway Ground Skim，文字与数据可在 props 中编辑　例句：「Runway Ground Skim」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-runway-ground-skim/examples/editable.json`

### shotcraft-sakuga-timing-shift（Sakuga Timing Shift）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Sakuga Timing Shift，可改镜头内文字　例句：「Sakuga Timing Shift」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-sakuga-timing-shift/examples/editable.json`

### shotcraft-scan-bracket-sweep（Scan Bracket Sweep）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Launch Film — Shot List"}`
- 用途：Scan Bracket Sweep，文字与数据可在 props 中编辑　例句：「Scan Bracket Sweep」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-scan-bracket-sweep/examples/editable.json`

### shotcraft-scanline-annotate-focus（Scanline Annotate Focus）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Scanline Annotate Focus，可改镜头内文字　例句：「Scanline Annotate Focus」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-scanline-annotate-focus/examples/editable.json`

### shotcraft-segmented-thumb-hero（Segmented Thumb Hero）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Prompt"}`
- 用途：Segmented Thumb Hero，文字与数据可在 props 中编辑　例句：「Segmented Thumb Hero」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-segmented-thumb-hero/examples/editable.json`

### shotcraft-slam-entrance-moves（Slam Entrance Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Slam Entrance Moves，可改镜头内文字　例句：「Slam Entrance Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-slam-entrance-moves/examples/editable.json`

### shotcraft-spectrum-morph-ui（Spectrum Morph Ui）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "LAUNCH WEEK"}`
- 用途：Spectrum Morph Ui，文字与数据可在 props 中编辑　例句：「Spectrum Morph Ui」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-spectrum-morph-ui/examples/editable.json`

### shotcraft-spotlight-sweep-moves（Spotlight Sweep Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Shots"}`
- 用途：Spotlight Sweep Moves，文字与数据可在 props 中编辑　例句：「Spotlight Sweep Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-spotlight-sweep-moves/examples/editable.json`

### shotcraft-steep-tilt-glide（Steep Tilt Glide）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Shot recipes"}`
- 用途：演示Steep Tilt Glide，可改镜头内文字　例句：「Steep Tilt Glide」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-steep-tilt-glide/examples/editable.json`

### shotcraft-stroke-segment-build（Stroke Segment Build）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "ONE PROMPT, ONE FILM"}`
- 用途：Stroke Segment Build，文字与数据可在 props 中编辑　例句：「Stroke Segment Build」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-stroke-segment-build/examples/editable.json`

### shotcraft-tear-streak-transitions（Tear Streak Transitions）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Tear Streak Transitions，可改镜头内文字　例句：「Tear Streak Transitions」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-tear-streak-transitions/examples/editable.json`

### shotcraft-tension-camera-moves（Tension Camera Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Render farm · promo"}`
- 用途：演示Tension Camera Moves，可改镜头内文字　例句：「Tension Camera Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-tension-camera-moves/examples/editable.json`

### shotcraft-terminal-3d（Terminal 3D）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "— zsh"}`
- 用途：Terminal 3D，文字与数据可在 props 中编辑　例句：「Terminal 3D」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-terminal-3d/examples/editable.json`

### shotcraft-text-as-mask（Text As Mask）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Text As Mask，可改镜头内文字　例句：「Text As Mask」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-text-as-mask/examples/editable.json`

### shotcraft-text-column-converge（Text Column Converge）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "NEW"}`
- 用途：Text Column Converge，文字与数据可在 props 中编辑　例句：「Text Column Converge」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-text-column-converge/examples/editable.json`

### shotcraft-theme-switch-moves（Theme Switch Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Theme Switch Moves，可改镜头内文字　例句：「Theme Switch Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-theme-switch-moves/examples/editable.json`

### shotcraft-timeline-travel（Timeline Travel）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Release history"}`
- 用途：演示Timeline Travel，可改镜头内文字　例句：「Timeline Travel」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-timeline-travel/examples/editable.json`

### shotcraft-title-demote-to-label（Title Demote To Label）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Pick a shot."}`
- 用途：演示Title Demote To Label，可改镜头内文字　例句：「Title Demote To Label」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-title-demote-to-label/examples/editable.json`

### shotcraft-transition-hidden-cut（Transition Hidden Cut）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Shot 03"}`
- 用途：演示Transition Hidden Cut，可改镜头内文字　例句：「Transition Hidden Cut」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-transition-hidden-cut/examples/editable.json`

### shotcraft-transition-travel（Transition Travel）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Transition Travel，可改镜头内文字　例句：「Transition Travel」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-transition-travel/examples/editable.json`

### shotcraft-type-entrance-moves（Type Entrance Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Every shot lands on the beat."}`
- 用途：Type Entrance Moves，文字与数据可在 props 中编辑　例句：「Type Entrance Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-type-entrance-moves/examples/editable.json`

### shotcraft-type-rhythm-sync（Type Rhythm Sync）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Type Rhythm Sync，可改镜头内文字　例句：「Type Rhythm Sync」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-type-rhythm-sync/examples/editable.json`

### shotcraft-typewriter-moves（Typewriter Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "~/acme-app (main)"}`
- 用途：Typewriter Moves，文字与数据可在 props 中编辑　例句：「Typewriter Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-typewriter-moves/examples/editable.json`

### shotcraft-ui-strip-away-outro（Ui Strip Away Outro）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "LAYERS"}`
- 用途：演示Ui Strip Away Outro，可改镜头内文字　例句：「Ui Strip Away Outro」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-ui-strip-away-outro/examples/editable.json`

### shotcraft-vertical-word-roll-blur-cycle（Vertical Word Roll Blur Cycle）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Crafted for"}`
- 用途：Vertical Word Roll Blur Cycle，可通过 props 调整文字或数据　例句：「Vertical Word Roll Blur Cycle」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-vertical-word-roll-blur-cycle/examples/editable.json`

### shotcraft-voice-waveform-live（Voice Waveform Live）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Describe your next shot…"}`
- 用途：Voice Waveform Live，可通过 props 调整文字或数据　例句：「Voice Waveform Live」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-voice-waveform-live/examples/editable.json`

### shotcraft-wall-reveal-moves（Wall Reveal Moves）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Wall Reveal Moves，可改镜头内文字　例句：「Wall Reveal Moves」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-wall-reveal-moves/examples/editable.json`

### shotcraft-white-flash-logo-simplify-cut（White Flash Logo Simplify Cut）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示White Flash Logo Simplify Cut，可改镜头内文字　例句：「White Flash Logo Simplify Cut」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-white-flash-logo-simplify-cut/examples/editable.json`

### shotcraft-wipe-transitions（Wipe Transitions）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Shot Recipe Journal"}`
- 用途：演示Wipe Transitions，可改镜头内文字　例句：「Wipe Transitions」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-wipe-transitions/examples/editable.json`

### shotcraft-word-relay-geometry（Word Relay Geometry）
- `props`：可编辑数据（JSON）　默认：`{"shotCaption": "Field Notes"}`
- 用途：演示Word Relay Geometry，可改镜头内文字　例句：「Word Relay Geometry」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shotcraft-word-relay-geometry/examples/editable.json`

### shots-before-after-wipe（前后对比滑杆）
- `props`：可编辑数据（JSON）　默认：`{"beforeLabel": "优化前", "afterLabel": "优化后", "accent": "#c9f36a"}`
- 用途：前后对比滑杆，文字与数据可在 props 中编辑　例句：「前后对比滑杆」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-before-after-wipe/examples/editable.json`

### shots-brand-hold-end-card（品牌定格落版）
- `props`：可编辑数据（JSON）　默认：`{"brand": "阅读手记", "slogan": "Turn every production into a reusable system", "accent": "#c9f36a"}`
- 用途：品牌定格落版，文字与数据可在 props 中编辑　例句：「品牌定格落版」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-brand-hold-end-card/examples/editable.json`

### shots-karaoke-caption（逐词高亮字幕）
- `props`：可编辑数据（JSON）　默认：`{"words": ["不是", "每个爆款", "都能变成", "长期IP"], "activeColor": "#c9f36a", "context": "逐词高亮字幕"}`
- 用途：逐词高亮字幕，文字与数据可在 props 中编辑　例句：「逐词高亮字幕」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-karaoke-caption/examples/editable.json`

### shots-lower-third（真人口播身份条）
- `props`：可编辑数据（JSON）　默认：`{"name": "Creator", "role": "Motion Designer", "accent": "#c9f36a"}`
- 用途：真人口播身份条，文字与数据可在 props 中编辑　例句：「真人口播身份条」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-lower-third/examples/editable.json`

### shots-masked-media-reveal（圆形蒙版媒体揭示）
- `props`：可编辑数据（JSON）　默认：`{"eyebrow": "MASK REVEAL", "title": "素材与文字\n各自运动", "accent": "#c9f36a"}`
- 用途：圆形蒙版媒体揭示，文字与数据可在 props 中编辑　例句：「圆形蒙版媒体揭示」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-masked-media-reveal/examples/editable.json`

### shots-metric-recap（商业指标回顾）
- `props`：可编辑数据（JSON）　默认：`{"title": "本周内容增长", "metrics": [{"label": "有效播放", "value": 128400, "suffix": ""}, {"label": "新增咨询", "value": 36, "suffix": "人"}, {"label": "成交转化", "value": 1…`
- 用途：商业指标回顾，文字与数据可在 props 中编辑　例句：「商业指标回顾」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-metric-recap/examples/editable.json`

### shots-notification-stack（任务通知堆叠）
- `props`：可编辑数据（JSON）　默认：`{"title": "任务不是回答\n而是完成", "notifications": ["机票价格已更新", "投递记录已生成", "内容定时发布成功", "本周数据报告已完成"]}`
- 用途：任务通知堆叠，文字与数据可在 props 中编辑　例句：「任务通知堆叠」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-notification-stack/examples/editable.json`

### shots-official-caption-focus（官方模板·大字逐词字幕）
- `props`：可编辑数据（JSON）　默认：`{"words": ["播放量", "不等于", "客户"], "accent": "#c9f36a"}`
- 用途：官方模板·大字逐词字幕，文字与数据可在 props 中编辑　例句：「官方模板·大字逐词字幕」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-official-caption-focus/examples/editable.json`

### shots-official-code-walkthrough（官方模板·代码逐行讲解）
- `props`：可编辑数据（JSON）　默认：`{"title": "把逻辑讲清楚", "accent": "#c9f36a"}`
- 用途：官方模板·代码逐行讲解，文字与数据可在 props 中编辑　例句：「官方模板·代码逐行讲解」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-official-code-walkthrough/examples/editable.json`

### shots-official-device-showcase（官方模板·3D设备展示）
- `props`：可编辑数据（JSON）　默认：`{"title": "产品界面\n立体亮相", "accent": "#8bb7ff"}`
- 用途：官方模板·3D设备展示，文字与数据可在 props 中编辑　例句：「官方模板·3D设备展示」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-official-device-showcase/examples/editable.json`

### shots-official-milestone-stream（官方模板·里程碑名单流）
- `props`：可编辑数据（JSON）　默认：`{"title": "第 100 个客户", "target": 100, "accent": "#ff7658"}`
- 用途：官方模板·里程碑名单流，文字与数据可在 props 中编辑　例句：「官方模板·里程碑名单流」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-official-milestone-stream/examples/editable.json`

### shots-official-overlay-sticker（官方模板·透明重点贴纸）
- `props`：可编辑数据（JSON）　默认：`{"title": "这里是重点", "note": "作为透明包装层独立出现，不和底层视频绑定", "accent": "#c9f36a"}`
- 用途：官方模板·透明重点贴纸，文字与数据可在 props 中编辑　例句：「官方模板·透明重点贴纸」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-official-overlay-sticker/examples/editable.json`

### shots-official-prompt-story（官方模板·提示词故事分镜）
- `props`：可编辑数据（JSON）　默认：`{"title": "一句提示词\n变成完整故事", "scenes": ["先提出一个有冲突的问题", "再用具体案例建立证据", "最后给出可以行动的结论"], "accent": "#c9f36a"}`
- 用途：官方模板·提示词故事分镜，文字与数据可在 props 中编辑　例句：「官方模板·提示词故事分镜」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-official-prompt-story/examples/editable.json`

### shots-official-word-cascade（官方模板·关键词级联）
- `props`：可编辑数据（JSON）　默认：`{"words": ["让", "每一个", "关键词", "按节奏出现"], "accent": "#c9f36a"}`
- 用途：官方模板·关键词级联，文字与数据可在 props 中编辑　例句：「官方模板·关键词级联」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-official-word-cascade/examples/editable.json`

### shots-whip-pan-transition（甩镜模糊转场）
- `props`：可编辑数据（JSON）　默认：`{"fromTitle": "提出问题", "toTitle": "给出答案", "accent": "#c9f36a"}`
- 用途：甩镜模糊转场，文字与数据可在 props 中编辑　例句：「甩镜模糊转场」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-whip-pan-transition/examples/editable.json`

### shots-wide-elastic-key-point（Vibe Motion·弹性重点卡）
- `props`：可编辑数据（JSON）　默认：`{"eyebrow": "KEY POINT", "title": "先拿客资 再做人设", "detail": "重点卡先蓄力、再弹出、最后稳定停住；文字按语义错峰进入", "accent": "#c9f36a"}`
- 用途：Vibe Motion·弹性重点卡，文字与数据可在 props 中编辑　例句：「Vibe Motion·弹性重点卡」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-wide-elastic-key-point/examples/editable.json`

### shots-wide-evidence-ticker（Vibe Motion·证据素材滚动墙）
- `props`：可编辑数据（JSON）　默认：`{"title": "让素材成为持续流动的证据", "labels": ["客户现场", "公开数据", "包装样品", "用户反馈", "项目结果"], "accent": "#8bb7ff"}`
- 用途：Vibe Motion·证据素材滚动墙，文字与数据可在 props 中编辑　例句：「Vibe Motion·证据素材滚动墙」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-wide-evidence-ticker/examples/editable.json`

### shots-wide-ruler-chapter-progress（Vibe Motion·章节尺进度）
- `props`：可编辑数据（JSON）　默认：`{"title": "这一段讲到哪里了", "chapters": ["提出问题", "拆解原因", "给出方法", "案例验证"], "activeIndex": 2, "accent": "#c9f36a"}`
- 用途：Vibe Motion·章节尺进度，文字与数据可在 props 中编辑　例句：「Vibe Motion·章节尺进度」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-wide-ruler-chapter-progress/examples/editable.json`

### shots-wide-spotlight-reveal（Vibe Motion·聚光巨字揭示）
- `props`：可编辑数据（JSON）　默认：`{"eyebrow": "OPENING STATEMENT", "title": "真正有价值的内容 必须带来结果", "accent": "#c9f36a"}`
- 用途：Vibe Motion·聚光巨字揭示，文字与数据可在 props 中编辑　例句：「Vibe Motion·聚光巨字揭示」（意图：演示操作（没有录屏时））
- 示例：`motion/templates/shots-wide-spotlight-reveal/examples/editable.json`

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

### sticker-slap（贴纸拍上来）
- `title`：标题（可空）　默认：`一个好开头的 3 个零件`
- `stickers`：贴纸 JSON：[{icon, text}] 2–6 张　默认：`[{"icon": "❓", "text": "抛问题"}, {"icon": "🔥", "text": "给反差"}, {"icon": "🎁", "text": "许好处"}]`
- `center`：中间大字（可空）　默认：`前 3 秒`
- 隐藏开关：`burst`, `hold`, `mode`, `tone`（模板里支持但没列说明，比如 `reveal: "skeleton"` = 先占位再填）
- 用途：贴纸啪啪拍上来，一个个关键词 / 标签　例句：「拖延、焦虑、完美主义，你中了几个？」（意图：列清单 / 盘点几个、开场钩子 / 片名）
- 示例：`motion/templates/sticker-slap/examples/brush-yellow.json`, `motion/templates/sticker-slap/examples/brush.json`, `motion/templates/sticker-slap/examples/hook.json`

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
