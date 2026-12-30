<div align="center">

![OneDraft](docs/assets/logo.svg)

# OneDraft

<h3>一站式 AI 视频剪辑工作台，从选题、对标拆解、导演稿，到剪辑成片、一键推送剪映。</h3>

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/macOS%20%C2%B7%20Windows-black)](../../releases)
[![Download](https://img.shields.io/badge/Download-v0.6.1-004AEF)](../../releases)

[🍎 下载 macOS 版](../../releases) · [🪟 下载 Windows 版](../../releases) · [📖 使用教程](https://onedraft.app/tutorial/) · [🛠️ 从源码运行](#-从源码运行) · [🤖 给 Agent 用](#-给-agent-用cli--http)

**[播放 OneDraft 宣传片 · 48 秒](https://onedraft.app/assets/video/OneDraft-web.mp4)**

[![OneDraft 宣传片，从一句话到剪映草稿](docs/assets/img/OneDraft-cover.webp)](https://onedraft.app/assets/video/OneDraft-web.mp4)

</div>

OneDraft 是一个一站式 AI视频剪辑工作台：从选题、写草稿、对标拆解，到逐句的「导演稿」，再到一条确定性剪辑流水线，最后一键推送剪映草稿精修，全部由AI、脚本和技能来跑，而你负责去优化它们。

---

## 🎯 它解决什么问题

有口播稿，可以从稿子规划镜头。手上只有自由录屏、实拍片段或环境声，也可以在首页点 **从素材开始**，先看素材，再决定剪什么。

- **从稿子开始**。导演稿把连续几句话组织成一个镜头。素材、口播、录屏和动效可以跨句编排。同一张讲解页能逐步突出内容，在切回录屏时保留讲到哪一步。
- **从素材开始**。在素材池里选片段，做本地粗剪或让 AI 提出剪辑方案。可以配对录屏与旁白，也可以只重剪选中的部分。
- **检查和交付**。在时间线上调整范围、查看预览，满意后推送到剪映继续精修。

首次打开时，建议从 [四个内置示例](examples/README.md) 中选一个试剪。想看配音配合素材和动效，打开 **01 AI 实习生三步法**。想看口播配合录屏，打开 **04 读懂一句话**。

![OneDraft 项目编辑页，展示素材池、竖屏成片预览、包装与多轨时间线](docs/assets/img/ui-edit-timeline.png)

## ✨ 功能一览

- ⚙️ **一条流水线**：转写（本机 SenseVoice，离线）→ 粗剪 → 字幕 → 对齐文案 → 渲染版式 → 配素材 → 生成时间线 → 合成预览 → 推送剪映。
- 🎬 **5 种项目模式**：口播 + 录屏（出镜讲解配操作演示）、录屏即口播（边操作边讲）、配音 + 素材（TTS + 空镜）、成片重剪（给一条成片，按自然语言要求重剪）、从素材开始（自由录屏、现场片段与无口播 Vlog）。
- **20 套整片包装**。在「素材库 → 整片包装」点击卡片预览，统一字幕、标题、章节与转场。单个镜头的动态内容可以在动效轨道里调整。
- 🎨 **816 个动态版式、33 套风格包**：数据卡、对比卡、编号清单、四象限、终端打字、聊天对话、章节条、品牌片尾……手绘笔记、瑞士排版、霓虹灯牌、BotOffice 纸感等风格一键切换。全部是 HTML + GSAP 写的，可以自己加。
- ✂️ **剪辑设计**：全片选一句重点句，工作台在它前面留半拍静音、前后句保持素；成片自检（节奏、转场密度、字幕长度、音效密度）。
- 🔍 **对标拆解库**：贴链接入库 → Agent 拆解 → 结构模板 / 标题公式 / 封面模板 / 开头模式入库，写新稿时直接套用。只拆结构、重做画面。
- 🎵 **多种素材来源与 AI 动效**：
  - **免费视频与图库**：内置 **Pexels / Pixabay** 空镜视频检索（支持合并检索、AI 看预览帧挑片与一键批量去重配素材），以及 **Pexafy** 免费高清图片检索。
  - **本地与剪映资源**：支持本地视频/图片直接导入，内置音乐音效目录与剪映文字模板 / 花字 / 转场 / 贴纸。
  - **AI 画面与动效**：支持 AI 封面与配图、**AI 视频生成**（OpenAI / Sora、火山方舟 Seedance、MiniMax 海螺及自定义接口）、**默认动效**与**AI 自由 HTML 动效**（支持单句或批量生成、实时进度浮窗与收藏复用；付费接口均可选、自带 Key）。
- 🌐 **时间线双语字幕**：时间线一键开启双语字幕轨，支持 AI 自动翻译主字幕（按项目术语保持一致）、自定义目标语言与逐条编辑同步，预览成片与推送剪映均自动生效。
- 🧠 **模型任选**：大模型 API（DeepSeek、智谱 GLM、Kimi、通义、OpenAI 等任何 OpenAI 兼容接口）+ 本地 Agent CLI 订阅（Claude Code、Codex、Gemini CLI 等 20 多家，走你自己的订阅免 API Key）+ 包月 Coding/Token 套餐通道；可在设置页按场景（写稿、拆解、字幕翻译、默认动效、AI HTML 动效等）独立指定模型。
- 🎙️ **全页面 Agent 浮窗**：首页、草稿箱/写稿器、项目页底部常驻上下文感知 Agent，自动锚定当前项目、草稿及时间线上多选的块；支持把**对标库、素材库、草稿卡片直接拖进浮窗**作为参考或编辑对象。用自然语言下指令（改口播、换版式/AI 动效、调运镜/音效/转场、精修或翻译双语字幕、一键重剪与推送剪映），先出结构化变更提案，确认后执行、支持撤销。
- 🤖 **Agent 原生**：完整的 CLI 和本地 HTTP API，外部 agent（Codex、Claude 等）可以读项目、改导演稿、跑流水线；仓库里的 `AGENTS.md` 就是给 agent 看的接入说明。
- 🔒 **本地优先**：素材、转写、版式渲染全在本机；API Key 只存在你用户目录的配置文件里，不进项目文件夹、不上传。

## 🖼️ 界面

**项目 · 素材与包装**

![素材库中的整片包装预览与参数设置](docs/assets/img/ui-packaging.png)

**草稿 · 选题到导演稿**

![草稿](docs/assets/img/ui-drafts.webp)

**对标库**

![对标库的链接导入、筛选和卡片视图](docs/assets/img/ui-references.png)

**Motion 版式库**

![素材库](docs/assets/img/ui-library.webp)

**设置 · 创作者与 AI**

![设置](docs/assets/img/ui-settings.webp)

更多截图和演示视频见[在线介绍页](https://PandoraReads.github.io/onedraft/)。

## 📦 下载安装（应用版）

**🍎 macOS**

1. 到 [Releases](../../releases) 下载 `OneDraft-<版本>-arm64.dmg`（Apple Silicon；约 650 MB，Python、FFmpeg、Chromium、转写模型全部内置，装完即用、不需要联网）。
2. 打开 DMG，把 **OneDraft** 拖进「应用程序」。
3. 第一次打开：Release 里的安装包带 Apple 公证的话（v0.2.0 是，Release 说明里有写），直接双击就能打开；没有公证的版本，需要在 **OneDraft 上右键 → 打开**（或「系统设置 → 隐私与安全性 → 仍要打开」）。
4. 打开后在「常用设置 → AI 模型」填一个大模型的 API Key（写稿和 AI 拆解要用；转写、版式、剪辑不需要）。支持任何 OpenAI 兼容接口，内置 DeepSeek、智谱 GLM 的预设。
5. 想用「推送剪映」：安装 [剪映专业版](https://www.capcut.cn/)（macOS 版），工作台会自动找到草稿目录；没装也能剪辑和看预览。

**要求**：macOS 14 或更新，Apple Silicon（M1 及以后）。应用版的数据在 `~/Documents/OneDraft`，配置在 `~/Library/Application Support/OneDraft`。

**🪟 Windows**

1. 到 [Releases](../../releases) 下载 `OneDraft-<版本>-win64.exe`（约 540 MB，Python、FFmpeg、Chromium、转写模型全部内置，装完即用、不需要联网）。
2. 双击安装。装到当前用户的 `%LOCALAPPDATA%\Programs\OneDraft`，不需要管理员权限；想给所有用户装，在命令行里加 `/ALLUSERS` 运行安装程序。
3. 安装包没有代码签名证书，第一次运行时 Windows 的 SmartScreen 会拦一下：点「更多信息 → 仍要运行」。
4. 打开后一样先在「常用设置 → AI 模型」填 API Key；「推送剪映」要装 [剪映专业版](https://www.capcut.cn/) 的 Windows 版。

**要求**：64 位的 Windows 10（1903 起）或 Windows 11。应用窗口是包里自带的 Chromium 开的应用窗口（任务栏上是 Chromium 的图标，标题栏带「- Chromium」）。应用版的数据在 `文档\OneDraft`，配置在 `%LOCALAPPDATA%\OneDraft`。

## 🛠️ 从源码运行

macOS / Windows / Linux 都可以从源码运行（浏览器打开工作台，功能一样；「推送剪映」要装对应平台的剪映专业版）。需要 Python 3.10+、ffmpeg（预览里烧字幕要带 libass）。

**💻 Windows（PowerShell）**：

```powershell
git clone https://github.com/PandoraReads/onedraft.git && cd onedraft
powershell -ExecutionPolicy Bypass -File workbench/setup.ps1   # 没有 Python / ffmpeg 会用 winget 引导安装
.venv\Scripts\python onedraft.py serve      # 浏览器打开 http://127.0.0.1:8766
```

**💻 macOS / Linux（终端）**：

```bash
git clone https://github.com/PandoraReads/onedraft.git
cd onedraft
bash workbench/setup.sh                 # 建 .venv、装依赖、下载转写模型（约 310 MB）、补装带字幕滤镜的 ffmpeg
.venv/bin/python onedraft.py serve      # 启动并打开 http://127.0.0.1:8766
```

源码运行时数据目录就是仓库目录（`projects/`、`scripts/`、`breakdown/`、`_work/`，都已在 `.gitignore` 里），配置在 `~/.onedraft`。

常用命令：

```bash
.venv/bin/python onedraft.py doctor                        # 检查环境
.venv/bin/python onedraft.py serve --port 8800             # 换端口
OC_NO_BROWSER=1 .venv/bin/python onedraft.py serve         # 只起服务，不打开浏览器
```

## 🤖 给 Agent 用（CLI / HTTP）

外部 agent 不需要看素材，只需要读懂契约、改契约、跑流水线：

```bash
OD="python3 onedraft.py"                 # 源码运行用 .venv/bin/python
# 应用版不用装 Python，包里自带；脚本路径要写全（相对路径找不到的话，它会当成双击启动、开窗口）：
# OD="/Applications/OneDraft.app/Contents/MacOS/OneDraft /Applications/OneDraft.app/Contents/Resources/onedraft.py"
# Windows 应用版（PowerShell）：$OD = "$env:LOCALAPPDATA\Programs\OneDraft\OneDraft.exe"；每次带上 "$env:LOCALAPPDATA\Programs\OneDraft\_internal\onedraft.py" 和子命令
$OD projects                             # 项目列表
$OD show <pid> --json                    # 项目全貌：设置 + 每句契约 + 素材 + 缺口
$OD line-set <pid> L9 '{"type":"layout","layout":"definition-card","data":{…}}'
$OD run <pid> layouts timeline preview   # 改了画面：从渲染版式起重跑
$OD preview <pid>
```

**发给 Agent 一键安装**（Codex / Claude 等都能照做）：

```text
请在本机部署 OneDraft：git clone https://github.com/PandoraReads/onedraft.git 并进入目录。
Windows 执行 powershell -ExecutionPolicy Bypass -File workbench/setup.ps1；macOS / Linux 执行 bash workbench/setup.sh。
缺 Python（3.10+）或 ffmpeg 就自行安装（Windows 可用 winget）。装完启动：.venv 的 python onedraft.py serve（Windows 是 .venv\Scripts\python），
浏览器打开 http://127.0.0.1:8766，先用示例项目 04 跑一遍「一键剪辑」确认能用。报错了自己排查处理。
```

服务运行时还有同构的本地 HTTP API（`GET /api/projects/<pid>`、`POST .../update`、`/run`、`/push` 等，只监听 127.0.0.1）。完整的字段、规则和现成 runbook 见 [AGENTS.md](AGENTS.md)。

## 📁 目录结构

```
onedraft.py          命令行入口（serve / doctor / 剪辑网关）
workbench/           工作台：本地 HTTP 服务 + 前端（原生 JS）+ 写稿 / 拆解 / 流水线
engine/              剪辑引擎：时间线编译成剪映草稿（pyJianYingDraft）、美颜、包装、标题
motion/              版式与动效：816 个 HTML/GSAP 模板、风格包、目录、逐帧渲染器
covers/              封面生成（HTML 模板 + 无头浏览器出图）
wbpipe/              WorkBuddy 链接解析与报告（可选）
examples/            首次启动载入的示例项目、草稿、对标条目
desktop/             应用版（macOS / Windows）：启动器 + 打包脚本
docs/                介绍页（GitHub Pages）
tools/               转写模型下载、示例项目导出
AGENTS.md            给 agent 看的接入说明
```

## 🗂️ 文件在哪（应用版）

| 目录 | 放什么 |
|---|---|
| `~/Documents/OneDraft/`（Windows：`文档\OneDraft`） | `projects/`（项目素材与成片）、`scripts/`（草稿）、`breakdown/`（对标库）、`_work/`（缓存） |
| `~/Library/Application Support/OneDraft/`（Windows：`%LOCALAPPDATA%\OneDraft`） | API Key、登录态、你改过的预设、`config.json`、`catalog/`（这台机器扫出来的剪映素材目录） |

两个目录都能在「常用设置 → 创作者与目录」里一键打开。

## 🍎 自己打包 macOS 应用

`desktop/build_macos.sh` 一条命令走完：取一份 python.org 的 Python（已装 framework 版的话用 `PYTHON=` 指定）→ 建构建环境 → 收集 ffmpeg / Chromium / 转写模型 → PyInstaller → 签名 → **在纯净环境里自检** → 出 DMG。自检（`desktop/selfcheck.py`）会把 OneDraft 用到的模块逐个 import、起一次 Chromium、加载转写模型、确认 ffmpeg 滤镜和根证书都在包里；接着跑一遍体检，再把示例项目整条流水线跑完、推一份剪映草稿，然后重新验签名（`desktop/smoke.py`：运行中只要有代码往应用包里写过文件，签名就会坏）。任何一项不过就终止，不会留下一个「在这台机器上能跑」的坏包。

```bash
bash desktop/build_macos.sh              # 产物：dist/OneDraft.app、dist/OneDraft-<版本>-arm64.dmg
SKIP_DMG=1 bash desktop/build_macos.sh   # 只出 .app
```

python.org 下载慢可以换镜像：`PYTHON_MIRROR=https://mirrors.huaweicloud.com/python bash desktop/build_macos.sh`。打 `v*` 标签后 GitHub Actions 会做同样的事并把 DMG 挂到 Release 上。

默认出的是 ad-hoc 签名包（没公证，第一次打开要右键 → 打开）。要用开发者证书签名并送 Apple 公证，设 `CODESIGN_IDENTITY="Developer ID Application: …"` 和 `NOTARY_PROFILE=<用 xcrun notarytool store-credentials 存的凭证名>` 再跑，脚本会公证 `.app`、staple、出 DMG 后再公证 DMG。GitHub Actions 上没有证书，挂到 Release 的是未公证包；Release 上已经有同名的公证包时它不会覆盖——发公证版就在本机打好后传上去（`gh release upload <标签> dist/*.dmg --clobber`）。

## 🪟 自己打包 Windows 应用

在 Windows 上跑 `desktop/build_windows.ps1`，步骤和 macOS 版一样：建构建环境（机器上没有 Python 3.12 就往构建目录里装一份）→ 下载带字幕滤镜的 ffmpeg（BtbN 的 Windows 构建）→ 收集 Chromium / 转写模型 → PyInstaller → **在清空的环境里自检** → 把示例项目整条流水线跑完 → Inno Setup 出安装程序。没装 [Inno Setup](https://jrsoftware.org/isinfo.php) 就装（`choco install innosetup` 或 `winget install JRSoftware.InnoSetup`），或者加 `-SkipInstaller` 只出程序目录。

```powershell
powershell -ExecutionPolicy Bypass -File desktop\build_windows.ps1                 # 产物：dist\OneDraft-<版本>-win64.exe
powershell -ExecutionPolicy Bypass -File desktop\build_windows.ps1 -Version 0.3.0 -BuildDir C:\od
powershell -ExecutionPolicy Bypass -File desktop\build_windows.ps1 -SkipInstaller    # 只出程序目录 dist\OneDraft，不做安装程序
```

版本号取 `-Version`，没给取环境变量 `ONEDRAFT_VERSION`，再没有就用当天日期。构建目录默认 `desktop\.build`；路径太长（碰上 Windows 的 260 字符限制）时用 `-BuildDir C:\od` 这样的短路径。打 `v*` 标签后 GitHub Actions 会做同样的事（`.github/workflows/build-windows.yml`）并把安装程序挂到 Release 上；在 Actions 页手动运行的话不出 Release，安装程序放进一个草稿 Release 当下载中转，还会把装好的应用起起来看一眼窗口（`desktop/check_window.ps1`）。

## ❓ 常见问题

**💰 费用？** 软件本身开源免费（MIT）。AI 写稿和 AI 拆解调用你自己的大模型 Key（按量计费，一般一条视频几分到几毛钱）；转写、版式渲染、剪辑全在本机，不产生费用。配音和空镜（Pexels / Pixabay）是可选功能，不填 Key 不影响主流程。配音支持 MiniMax、OpenAI 兼容接口（OpenAI、硅基流动等）、Fish Audio、火山引擎、ElevenLabs，以及免费的 Edge TTS（微软语音，不用 Key；要多装一个第三方包 `edge-tts`：源码运行时在环境里 `pip install edge-tts`，它不随 OneDraft 分发），在「常用设置 → 素材与配音」里选平台、试听音色。AI 封面生图和 AI 视频生成同样是可选的付费接口：视频生成支持 OpenAI 兼容接口（如 Sora）、火山方舟 Seedance、MiniMax 海螺和自定义接口，按你选的平台计费；在「常用设置 → 素材与配音 → AI 视频生成」里填 Key、选协议和时长，之后在项目页素材句的详情栏里点「✦ 生成 AI 视频」才会调用，生成的视频存进项目素材池。

**🎬 没有剪映能用吗？** 能。粗剪、字幕、版式、预览成片都不依赖剪映；只有最后一步「推送剪映」需要剪映专业版。

**⬇️ 对标视频下载都支持吗？** B 站开箱即用（应用内置 yt-dlp，公开视频直接下）。小红书、抖音的反爬和登录态各家不同，默认**依赖本机的下载脚本**：装了 WorkBuddy 会自动用它的技能（`~/.workbuddy/skills/…`），也可以在 `config.json` 的 `integrations` 里指定自己的脚本路径（`xhs_fetch` / `douyin_fetch`）。没配脚本时点下载会明确提示。

**🪟 支持 Windows 吗？** 支持。有 Windows 安装包（64 位，`OneDraft-<版本>-win64.exe`，要求和取舍见上面的[下载安装](#-下载安装应用版)）。不想装应用、或者用 Linux，可以从源码运行，功能一样（浏览器打开工作台）：PowerShell 里跑 `workbench/setup.ps1`（Python / ffmpeg 缺什么它引导装什么），然后 `.venv\Scripts\python onedraft.py serve`。「推送剪映」需要装 Windows 版剪映专业版，工作台会自动找它的默认草稿目录。

**🔒 我的素材会上传吗？** 不会。转写用本机 SenseVoice 模型，版式在本机无头浏览器里渲染，成片在本机用 ffmpeg 合成。只有你在工作台里主动点「AI 写稿 / AI 拆解」时，稿子的文字才会发给你配置的大模型接口；配音、AI 封面、AI 视频也一样，只在你点了对应按钮时，把要读的文字或你填的提示词发给你配置的接口。

**🙌 没写完 / 想参与？** 见 [CONTRIBUTING](#-贡献) 和 [SECURITY.md](SECURITY.md)。

## 🤝 贡献

- 提 Issue 请带上：系统版本（macOS / Windows）、应用版还是源码运行、复现步骤、`workbench` 终端里的报错。
- 新版式：在 `motion/templates/` 里加一个目录（`template.html` + `examples/*.json`），工作台启动时会自动收进版式目录；参考 `motion/catalog/layout_guide.md` 和现有的 `_gen_batch*.py`。
- 提 PR 前跑一遍示例项目：`python3 onedraft.py run demo-04-lesson transcribe roughcut captions align layouts broll timeline preview`。

## ✍️ 作者

OneDraft 由 **潘多拉** 独立开发、开源并持续维护。

| 联系方式 | |
|---|---|
| 微信 | `PandoraReads`（备注「OneDraft」） |
| B 站 | [潘多拉的数字花园](https://space.bilibili.com/386246701) |
| X（推特） | [@Rae_Pam1984](https://x.com/Rae_Pam1984) |

用的时候卡在哪、想要什么新版式，欢迎提 Issue；想交流视频创作工作流也可以直接找作者。

## 📄 许可

[MIT](LICENSE)，版权所有 © 2026 Rae Pam（潘多拉）。第三方来源与署名见 [THIRD_PARTY.md](THIRD_PARTY.md)；剪映 / CapCut 是字节跳动的产品，本项目与它没有关联。
