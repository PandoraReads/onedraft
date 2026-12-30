# OneDraft Agent 接入说明（给 Codex / Claude / 其他 CLI agent）

OneDraft 是本地视频创作工作台：**文案写作 → 对标拆解 → 剪辑 → 推送剪映**。本文档只讲「剪辑台（项目模块）」怎么被外部 agent 操作。

## 先搞清三个目录

程序分「只读的程序文件」和「可写的用户数据」，解析逻辑都在 `workbench/od_paths.py`：

| 目录 | 放什么 | 源码运行 | macOS 应用版 |
|---|---|---|---|
| 数据目录 | `projects/` `scripts/` `breakdown/` `_work/` `_inbox/`（agent 主要读写这里） | 仓库根目录 | `~/Documents/OneDraft` |
| 配置目录 | API Key、登录态、你改过的预设 | `~/.onedraft` | `~/Library/Application Support/OneDraft` |
| 程序目录 | `engine/` `motion/` `workbench/`（只读，不要改） | 仓库根目录 | `OneDraft.app/Contents/Resources` |

拿不准当前机器上这三个目录在哪：工作台「常用设置 → 创作者与目录」，或 `GET /api/config`。也可以用环境变量 `ONEDRAFT_DATA_DIR` / `ONEDRAFT_HOME` 改位置。

## 原理：剪辑没有模型

剪辑是**确定性引擎**：ffmpeg 粗剪拼装 + Playwright 逐帧渲染版式动画（GSAP）+ pyJianYingDraft 写剪映草稿。它不看素材内容做判断，只执行「导演稿」这份契约。所以外部 agent 做剪辑 = **读懂契约 → 改契约 → 跑流水线**。模型（DeepSeek/GLM 等，用户在设置页填自己的 Key）只在写契约的环节用（写导演稿、找录屏起点、动效选版式、成片重剪方案），由工作台自己调，agent 不需要管 Key。

## 目录速查

下面的 `projects/`、`scripts/` 在**数据目录**；`motion/` 在**程序目录**。

```
projects/<pid>/
  project.json     项目设置（字段见下）
  script.json      导演稿（契约本体；agent 主要改这个）
  raw/             素材原文件：口播、录屏、原片。★ 只读，不要改名/删除/覆盖
  work/            流水线中间产物（agent 不要手改，改完跑阶段会重新生成）
    transcript.json / transcript_cut.json   本机转写（原素材时间轴 / 剪辑后时间轴，segments[].tokens[] 逐字带时间；每句第一个字的时间是实际出声，识别给的原时间留在 asr_start）
    roughcut.json  剪切方案 {cuts:[{src_start,src_end,speed?}], transcript(重映射), report}；重点句留拍成功时 report.key_pause = {src, at, kept, natural?}（natural=1：重点句紧跟上一句、没有剪点，留的是它前面的自然停顿）
    captions.json  字幕条；align.json  每句在成片里的时间 {id,start,end,span_end}
    broll.json     每句的素材状态 {query,cands,pick,local,motion,m_why,err,stale}（stale 为真：改过选择、还没重新剪）；用 AI 视频生成的句子另记 ai_prompt（提示词）/ ai_model（当时的模型名），文件是 raw/ai_<句id>_<时间戳>.mp4
    broll/<句id>.mp4   配好的素材片段（素材站/本地/动效都落在这里）
    layouts/<句id>.mp4 版式动画；timeline.json  最终时间线；preview.mp4  预览成片
    edit_report.json  剪辑自检的结果（只查数据；要点同时写进 status 的「剪辑自检：」各条）
    plan.json      成片重剪的方案（保留/删除区间和理由）
    screen_transcripts/  每条录屏的转写缓存
  captions_fix.json  可选。这一条视频的识别纠错 {"识别成的": "实际说的"}，跑字幕阶段时比词表优先；修正值里的标点会成为断句点
scripts/<draft_id>/script.json   草稿箱的导演稿（项目的 script.json 通常从这里复制来，project.json 的 script_src 记着来源）
motion/catalog/layouts.json      版式目录：name + vars（可填变量）+ hidden_vars
motion/catalog/layout_guide.md   什么内容配什么版式的指南
```

## 数据契约

### project.json 关键字段
| 字段 | 说明 |
|---|---|
| mode | talking（口播+录屏）/ screencast（录屏即口播）/ tts（配音+素材）/ rework（成片重剪） |
| aroll | raw/ 里的口播（或原片/讲解录屏）文件名，单文件 |
| screens | `{录屏位: 值}`。值两种形态：`"file.mp4"`（老格式，起点0）或 `{"file":"file.mp4","start":12.5,"why":"理由"}`。**多个位填同一条文件时自动接续播放；某位设了 start 就从那秒看** |
| rework_note | 成片重剪的自然语言要求 |
| script | 一般是 "script.json"（相对 projects/<pid>/） |
| key_pause | 可选。剪辑设计的重点句前留多少秒静音，默认 0.45（口播 + 录屏、配音 + 素材两种模式生效） |

### 导演稿 script.json 的行（agent 改画面就改这里的 visual）
```json
{"id": "L3", "role": "hook", "text": "逐字口播不许改",
 "keywords": ["字幕高亮词"], "marks": ["你划的重点词"], "chapter": 2,
 "kw_fx": {"重点词": {"huazi": "花字名", "anim_in": "入场动画", "anim_loop": "循环动画", "anim_out": "出场动画"}},   // 可选：说到这个词时弹出的花字 / 文字动画
 "aroll_fx": "人物特效名", "sfx": ["音效名"], "sticker": "贴纸名", "transition": "转场名",               // 可选：这一句的逐句特效
 "visual": {"type": "aroll"}                                    // 出镜
 "visual": {"type": "screen", "need": "录屏 A：演示什么"}        // 录屏（need 冒号前缀=录屏位名）
 "visual": {"type": "layout", "layout": "版式名", "data": {按该版式 vars 填}}   // 动态图文
 "visual": {"type": "broll", "query": "英文搜索词", "alt": ["备选"], "zh": "画面意思"}  // 素材站空镜
```
版式名和 data 变量必须来自 `motion/catalog/layouts.json`；选版式前读 `motion/catalog/layout_guide.md`。

### 剪辑设计（script.json 顶层的 edit_design，12-17）
```json
"edit_design": {"key_line": "L15", "why": "一句话说明为什么是它", "arc": "好奇 → 紧张 → 释然", "plain_lines": ["L14", "L16"]}
```
- 全片只选**一句**重点句（结论 / 金句 / 最大的数字揭晓处），`key_line` 写它的 id；它拿全片最强的一个画面。
- `plain_lines`（一般是它紧邻的前后各一句）保持素：只出镜（至多一句大字），不叠版式、贴纸、人物特效、转场、音效；重点句自己不写转场，强调只选一种（人物特效 或 音效）。
- 工作台照它执行：口播 + 录屏、配音 + 素材模式下重点句前留半拍静音（按实际出声算，长短改 project.json 的 `key_pause`），预览和推送时音乐先收；重点句紧跟上一句、中间没有剪点时不另外加静音，它前面的自然停顿有多长留多长（status 里写的是「自然停顿」）。留素句上的自动贴纸 / 人物特效 / 章节转场 / 自动音效会被去掉，导演稿自己写的元素不动。
- 改了 `edit_design` 或 `key_pause` 要从「粗剪」起重跑才有留拍；拼完时间线看 status 里的「剪辑自检：」各条（带 △ 的要处理，或说明为什么不改）。
- 字幕的文字取自转写（不是导演稿）：个别字被识别错，往项目里放 `captions_fix.json` 改，不改导演稿。
- 片尾卡：最后一句 `text` 写「—」、`visual` 配一个版式，就是片尾卡——口播结束后放它（时长按版式自己的规则算），放完整条视频就结束；这一句上不叠章节条、不放口播小窗。
- 另外两条一致性规则：`materials_needed` 里的录屏和句子的 `need` 一一对应（不多列）；口播和录屏分开录时，单独录的录屏 ≤90 秒最多 6 段、更长的最多 8 段。通用剪辑规则见 `workbench/prompts/editing.md`。

### 逐句特效与关键词动画（就是上面每句的那些字段）
- 时间线画布上人物特效、音效、关键词、贴纸、转场这几条轨道的块，读写的就是 `aroll_fx` / `sfx` / `kw_fx` / `sticker` / `transition`。关键词轨列出的是这句的 `marks`（你在写作面板里划的重点）+ `keywords`（AI 找的字幕高亮词）+ 配了动画的词；`kw_fx` 只记动画，四项（花字 / 入场 / 循环 / 出场）都是可选。
- 名字得是这台机器的剪映里有的。候选从 `GET /api/library` 拿：`effects` 是人物特效（常用项带 `fav`），`kw_opts` 是关键词动画（`huazi` / `anim_in` / `anim_loop` / `anim_out`，带 `vip`），都来自这台机器扫出来的剪映素材目录——没扫过时人物特效只剩内置的常用项，关键词动画候选是空的。
- 页面上的删 / 改选 / 拖到别的句子，对应 `POST /api/projects/<pid>/line-fx`：`{"id": "L7", "kind": "aroll_fx|sfx|kw_fx|sticker|transition", "act": "delete|set|move", "name", "old", "word", "to_id", "value"}`。`set` 是改选或添加（音效按 `old` 换成 `name`；关键词动画写在 `value`），`move` 挪到 `to_id` 那句，`delete` 删掉（删关键词动画时这个词也从 `marks` / `keywords` 里去掉）。项目的导演稿来自草稿箱（`project.json` 的 `script_src`）时，改动同步回草稿；否则只改项目里的 `script.json`。
- 改完 `run <pid> timeline preview` 才进成片。留素句（`edit_design.plain_lines`）上导演稿自己写的元素照用，被去掉的只是包装自动加的那些。

写完或改完导演稿先跑检查，按提醒改到没有错误（只读稿子，不改任何东西）：
```
python3 motion/tools/check_script.py projects/<pid>/script.json     # 用装了依赖的 Python（源码运行是仓库里的 .venv）
```

## 安全规则

1. `raw/` 只读。上传/替换素材请让用户操作，或放新文件进去（不覆盖同名）。工作台自己也会往这里放生成的文件（上传的素材、配音 `配音.mp3` / `配音口播.mp4`、AI 视频 `ai_` 开头），agent 同样不要动。
2. 不手改 `work/` 下任何产物——先改契约（script.json / 时间线画布里的逐句素材），再跑对应阶段重新生成。
3. 同一项目不要并发 `run`（引擎会拒绝第二个，但别依赖这个）。
4. `script-set` 前引擎会自动备份旧稿；不要删除这些备份。
5. 改动只落在 `projects/<pid>/` 和 `scripts/<draft>/`；其他目录（对标库 breakdown/、_work/、engine/、motion/）不要动。

## CLI（推荐入口）

用装了依赖的 Python 跑（系统 python 缺依赖；源码运行先 `bash workbench/setup.sh`，之后用仓库里的 `.venv/bin/python`）：

```
OD="python3 onedraft.py"         # 在仓库根目录；下同
# 应用版不用装 Python（包里自带）；脚本路径要写全，相对路径找不到会被当成双击启动、开窗口：
# OD="/Applications/OneDraft.app/Contents/MacOS/OneDraft /Applications/OneDraft.app/Contents/Resources/onedraft.py"
$OD projects                    # 列表（含每个项目缺什么素材）
$OD show <pid> --json           # 项目全貌：设置+每句契约+素材+缺口+重剪方案（agent 主入口）
$OD script <pid>                # 看导演稿；script-set <pid> <file|-> 整份重写（自动备份）
$OD line-set <pid> L7 '{"type":"layout","layout":"definition-card","data":{…}}'   # 只改一句画面
$OD screen-plan <pid>           # AI 给每个录屏位定起点（长录屏分几位用/要从中间看时）
$OD motion-fill <pid>           # AI 给没文件的录屏位配版式动效
$OD rework <pid> 只保留讲方法和演示的部分 目标60秒   # 成片重剪（阻塞到预览出片）
$OD run <pid> [stages…]         # 跑阶段，可选：transcribe plan roughcut captions align layouts broll timeline preview push
$OD status <pid> / transcript <pid> / align <pid> / timeline <pid> / preview <pid> / push <pid>
```

阶段依赖（隐式文件依赖，跑后面的会自动读前面的产物）：
`transcribe → plan(仅rework) → roughcut → captions → align → layouts → broll → timeline → preview → push`
改了画面/文案后：改 visual → `run <pid> layouts timeline preview`；改了口播文字 → 要从 `roughcut` 起跑。
12-17 之前转写、之后没再转写的项目：先重跑一次 `transcribe`（`run <pid> transcribe`），再接着跑后面的阶段。那时转写的时间比原素材早 0.1 秒左右（相机拍的口播，音轨比文件晚开始），句子开头的字也偏晚，字幕、音效、版式的入点都跟着偏；重跑后识别的文字不变，只有时间变。

## Agent 动效试配

打开本机工作台后，可以从命令行检索并试播一条动效。

- `motion-search "中英对照，最后隐藏翻译"` 使用素材库的检索排序。可用 `--intent` 和 `--capability` 添加筛选。
- `motion-inspect phrase-gloss` 查看字段、示例和可用事件。
- `motion-try <pid> L2 phrase-gloss <试配.json|->` 返回预览和浏览器确认页。试配 JSON 写 `data`，可选 `style`、`mode`、`clip` 和 `events`。例如 `events` 可填 `[{"action":"focus","word":"ran into","index":1},{"action":"hide","word":"想一想","index":1}]`。事件依赖当前句的对齐口播，写进已有独立动效轨道。
- 用户可在确认页点击应用。若用户已明确确认该次试配，Agent 也可运行 `motion-apply <receipt> --confirm`。只更新目标句的画面或目标动效片段，保留口播和其他轨道，写前备份导演稿。项目、时间码或版式在确认前有变化时，需要重新试配。
- `motion-adoptions --project <pid>` 查看确认应用记录。可用 `--layout` 按版式筛选。确认应用成功才记入，试播、收藏和导出均不计入。
- `motion-export phrase-gloss ./phrase-gloss.zip --style neo-brutal --aspect 16x9` 导出内置版式源码和离线示例，应用记录中的 `source.version` 可用于指定 `--version`。导出使用模板示例，不包含项目口播和素材。
- 应用后运行 `run <pid> layouts broll timeline preview` 验证实际成片。确认页播放动效层。跨句分镜和接续关系在项目时间线里编辑。

## HTTP API（备用，工作台运行时 127.0.0.1:8766）

CLI 能做的 HTTP 都能做，路径同构：`GET /api/projects/<pid>`（全貌）、`POST /api/projects/<pid>/update`（改字段）、`/run`、`/rework`、`/screen-plan`、`/motion-fill`、`/broll`（逐句素材动作 search / pick / local / motion / repick / off / on / add / remove / ai_pick / ai_video；项目页时间线画布的素材块用的就是它）、`/line-fx`（逐句特效与关键词动画：删 / 改选 / 挪句）、`/push`、`/upload?name=`。

项目页第一模块是「素材池 + 包装 + 时间线」，12-21 起四种模式（口播 + 录屏 / 录屏即口播 / 配音 + 素材 / 成片重剪）都画时间线：有导演稿并对齐过的按成片时间排；有导演稿还没对齐的按字数估算位置（虚线框，只是看个大概）；没有导演稿的按主素材自己的时间画（`GET /api/projects/<pid>` 里的 `src`：主素材时长、转写的每一句、粗剪的保留 / 加速 / 剪掉区间）。主素材、录屏位、摄像头、配音都在时间线的块上指派：素材卡拖到块上，或点块在下方详情栏里选。旧的「素材」下拉和「文案 · 录屏要什么」卡已经撤掉。

时间线顶上有三个下拉：屏幕比例（`aspect`，9x16 / 16x9）、项目模式（`mode`）、版式风格（`style`）。版式风格默认「跟随包装」——用包装预设自带的风格；在时间线上手动选过才记 `style_custom: true`，版式渲染按它出。所以换了比例或风格要重跑「渲染版式」（`run <pid> layouts timeline preview`），页面上切的时候也有提示。

## 三个现成 Runbook

### 1. 换某几句的画面版式
```
$OD show <pid> --json            # 找到目标句 id 和现在的 visual
$OD line-set <pid> L9 '{"type":"layout","layout":"marker-words","data":{"words":[…]}}'
$OD run <pid> layouts timeline preview
$OD preview <pid>                # 让用户看预览
```

### 2. 一条录屏用在多个录屏位（一起录的 A/B）
project.json 里把这些位都指到同一条文件（或用户在页面上选同一条）：
```
$OD show <pid> --json            # 看 needs（位名）和 raw_files
# update screens：多位同文件自动接续；某位要从中间看，给那位加 start
#   POST /api/projects/<pid>/update  {"screens":{"录屏 A":{"file":"rec.mp4"},"录屏 B":{"file":"rec.mp4","start":185}}}
$OD screen-plan <pid>            # 或让 AI 按转写内容自动定每个位的起点
$OD run <pid> timeline preview
```

### 3. 缺录屏 / 缺素材时补画面
```
$OD motion-fill <pid>            # 空录屏位：AI 选版式把句子内容做成动态图文（改 script.json）
$OD run <pid> layouts timeline preview
# B-roll 句没素材可用：POST /api/projects/<pid>/broll {"id":"L5","act":"motion"}，再 run broll timeline preview
# 想用 AI 生成的视频当空镜（⚠️ 按量计费的付费接口：先让用户在「常用设置 → 素材与配音 → AI 视频生成」里填好 Key，调用前问过用户）：
#   POST /api/projects/<pid>/broll {"id":"L5","act":"ai_video","prompt":"夜晚的城市车流","duration":5}
#   → 同步等生成完（约 30–120 秒），文件落成 raw/ai_L5_<时间戳>.mp4，再 run broll timeline preview
```

### 4. 成片重剪（用户给了一条完整视频）
```
# 项目要是 rework 模式（建项目时选「成片重剪」），原片在 raw/ 且 project.json 的 aroll 指向它
$OD rework <pid> 只保留讲方法和演示的部分 目标60秒
$OD preview <pid>                # 出预览后让用户确认，再 push 推剪映
# 不满意：调整要求再跑一次 rework；方案明细在 work/plan.json
```

## 已知限制

- 成片重剪的转写靠本机 SenseVoice：原片背景音乐太重时逐字时间戳会漂，方案跟着不准（页面有提示）。
- 动效补位用的版式时长由模板公式决定，工作台会裁到句子长度（短了补末帧）；极短的句子（<1.5s）动效展示会仓促。
- `line-set` 不校验版式变量名（错变量渲染时被忽略，画面可能空）；拿不准就先读 layouts.json 的 vars。
