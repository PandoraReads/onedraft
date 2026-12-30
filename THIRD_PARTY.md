# 第三方来源与署名 / Third-party notices

OneDraft 自己的代码由潘多拉开发（微信 `PandoraReads` · [B 站](https://space.bilibili.com/386246701) · [X](https://x.com/Rae_Pam1984)），以 MIT 许可发布（见 [LICENSE](LICENSE)）。下面列出它依赖、打包或据以重新实现的第三方项目，以及它们的许可。发布应用版时，这份文件和各库的许可全文一起放在应用包里（macOS：`OneDraft.app/Contents/Resources/licenses/`；Windows：安装目录下的 `_internal\licenses\`）。

## 运行库（源码运行由 pip 安装；应用版打包在内）

| 项目 | 用途 | 许可 |
|---|---|---|
| [pyJianYingDraft](https://github.com/GuanYixuan/pyJianYingDraft) | 生成剪映草稿（时间线 → `draft_content.json`） | Apache-2.0 |
| [Beat This! small0](https://github.com/CPJKU/beat_this) | 离线节拍与小节起点检测，[转换说明和许可](engine/beat_this_small/README.md) | MIT |
| [ONNX Runtime](https://github.com/microsoft/onnxruntime) | 本机运行节拍模型 | MIT |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | 本机离线语音识别运行时 | Apache-2.0 |
| [Playwright](https://playwright.dev/) + Chromium | 无头浏览器：逐帧渲染版式动画、生成封面 | Apache-2.0（Chromium 为 BSD 及其依赖的各项许可） |
| [FFmpeg](https://ffmpeg.org/) | 粗剪、合成、转码、烧字幕 | 应用版打包的是带 libx264 的 GPL 构建（GPL-3.0-or-later）：macOS 用 [conda-forge 的构建](https://github.com/conda-forge/ffmpeg-feedstock)，Windows 用 [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds) 的 win64 构建（conda-forge 给 Windows 编的没有字幕滤镜）；源码运行时用你自己装的版本。FFmpeg 是独立进程，与 OneDraft 代码聚合分发 |
| [NumPy](https://numpy.org/) | 音频 / 图像数据处理 | BSD-3-Clause |
| [Pillow](https://python-pillow.org/) | 图像处理 | MIT-CMU |
| [jieba](https://github.com/fxsjy/jieba) | 中文分词（字幕断句） | MIT |
| [pymediainfo](https://github.com/MediaArea/pymediainfo) / MediaInfoLibrary | 读素材时长、分辨率 | MIT（pymediainfo）/ BSD-2-Clause（MediaInfo Lib） |
| [pywebview](https://pywebview.org/) + pyobjc | macOS 应用版的原生窗口（Windows 应用版的窗口直接用包里 Chromium 的应用窗口，不带这两个库） | BSD-3-Clause（pywebview）/ MIT（pyobjc） |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | 应用版内置（`bin/yt-dlp.py`，下载 B 站等公开视频）；源码运行要用的话自己 `pip install yt-dlp` | Unlicense（公有领域奉献） |
| [certifi](https://github.com/certifi/python-certifi) | 应用版自带的根证书包 `cert.pem`（来自 Mozilla 维护的 NSS 根证书库），包里的 OpenSSL 靠它校验 HTTPS | MPL-2.0 |
| Python | 应用版打包的是 [python.org](https://www.python.org/) 官方 3.12 发行版的运行时 | PSF-2.0 |

各库的完整许可文本见其发行包（macOS 应用版在 `Resources/licenses/` 里，Windows 应用版在 `_internal\licenses\` 里）。
FFmpeg 两个平台带的不一样：

- macOS 应用版的 `conda-ffmpeg/`：FFmpeg 和它依赖的库自带的许可全文，`conda-ffmpeg/packages.txt` 列着每个包的许可类型。
- Windows 应用版的 `ffmpeg/`：GPLv3 全文（`COPYING.GPLv3`）和这份构建的来源（`BUILD.txt`：下载地址、sha256、FFmpeg 源码的提交、`ffmpeg -version` 报的编译配置）。
  BtbN 的发行包不带它链接的各个第三方库的许可全文——其中有 GPL-2.0 的 x264、x265、Xvid，ISC 的 libass，FTL / GPL-2.0 双许可的 FreeType，
  LGPL-2.1 的 FriBidi、libbluray，以及 MIT / BSD 类宽松许可的 fontconfig、HarfBuzz、libxml2、Opus、libvorbis、libwebp、dav1d、libaom、SVT-AV1、libvpx、OpenH264 等。
  全文请见它们各自的上游仓库；具体编进了哪些库见 `BUILD.txt` 里 configuration 的 `--enable-lib…`。

## 模型

| 模型 | 用途 | 许可 |
|---|---|---|
| [SenseVoiceSmall](https://github.com/FunAudioLLM/SenseVoice)（经 sherpa-onnx 导出的 int8 ONNX 版） | 中英日韩粤语音识别 | 源码 MIT；**模型权重适用 FunASR Model Open Source License Agreement v1.1**（全文见 SenseVoice 仓库的许可文件；允许免费商用，需保留归属说明并遵守协议中的使用条件） |
| [Silero VAD](https://github.com/snakers4/silero-vad) | 语音活动检测（切句） | MIT |
| CT-Transformer 标点恢复模型（sherpa-onnx 发布的 int8 版） | 给识别结果加标点 | Apache-2.0 |

模型文件通过 `tools/fetch_models.py`（Windows 的安装脚本和打包脚本用）或 `tools/fetch_models.sh`（macOS / Linux 的安装脚本、macOS 打包脚本用）从 [sherpa-onnx releases](https://github.com/k2-fsa/sherpa-onnx/releases) 下载；应用版把它们打包在内，全部在本机运行。

## 前端资源（随代码分发）

| 资源 | 用途 | 许可 |
|---|---|---|
| [Remotion Effects Library 与 edododraw](motion/third-party/viz-gallery/README.md) | 原生图解版式的动画、示例与离线渲染器 | MIT，含传递依赖的许可证见 [全文目录](motion/third-party/viz-gallery/licenses/) |
| [Remocn 与 Effects 原生版式](motion/THIRD_PARTY.md) · [Preact](https://preactjs.com/) | 原始动效组件与本地渲染 | MIT，许可全文随对应源文件分发 |
| [图表、讲解镜头和程序化背景](motion/third-party/ported-scenes/README.md) | Effects、Motion Explainer、Shotcraft、Remocn 及原生运行时 | MIT、Apache-2.0、ISC 和 Unlicense，见随附许可与 NOTICE |
| [GSAP](https://gsap.com/) 3.15.1（`motion/vendor/gsap.min.js`） | 版式与封面动画的时间线引擎 | GreenSock **Standard License**（https://gsap.com/standard-license）：可免费使用（含商用），但不得用于与其竞争的动画 / 交互编辑器类产品，详见条款 |
| [霞鹜文楷 LXGW WenKai](https://github.com/lxgw/LxgwWenKai) | 版式里的中文字体 | SIL OFL 1.1 |
| [Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC) | 封面字体（子集） | SIL OFL 1.1 |
| [Space Grotesk](https://fonts.google.com/specimen/Space+Grotesk) · [JetBrains Mono](https://www.jetbrains.com/lp/mono/) · [Archivo](https://fonts.google.com/specimen/Archivo) | 工作台界面字体 | SIL OFL 1.1 |

## 数据与元数据

| 来源 | 用途 | 许可 |
|---|---|---|
| [capcut-mate](https://github.com/Hommy-master/capcut-mate) | `engine/figure.py` 里的美颜 / 美体效果元数据；`motion/catalog/capcut-mate_huazi.json`、`capcut-mate_text_template.json` 花字 / 文字模板资产目录 | Apache-2.0 |
| 剪映专业版本机资源库（`motion/catalog/jianying_*.json`） | 剪映素材的编号、名称、是否会员等事实性元数据，用来按名字引用素材 | 元数据来自用户本机安装的剪映；剪映 / CapCut 是深圳市脸萌科技有限公司（字节跳动）的产品，相关素材归其权利人所有，使用请遵守剪映的用户协议 |

## 版式与风格包的来源

OneDraft 的版式和风格包都是本项目自己写的 HTML / CSS / GSAP 代码。下面这些项目只提供了**风格描述**（配色、画面特征、适用场景），我们据此重新实现，没有使用对方的代码或素材：

| 来源 | 许可 | 署名 |
|---|---|---|
| [code-animation-prompts](https://github.com/XiaoyeCodes/code-animation-prompts) 合集里的 code-video、Lemo-Opuscar、mg-styles-15 | MIT | Copyright (c) 2026 Bae-ChangHyun · LemoLab · Vincentwei1021 |
| [motion-prompt](https://github.com/showheyohtaki/motion-prompt) | MIT | Copyright (c) 2026 Shohei Ohtaki |
| [awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | MIT | © 2026 yihui-dev（只借鉴题材方向） |

逐项对应关系（哪个版式参考了哪一条）见 [motion/THIRD_PARTY.md](motion/THIRD_PARTY.md)。

## 应用版的安装程序（Windows）

| 项目 | 用途 | 许可 |
|---|---|---|
| [Inno Setup](https://jrsoftware.org/isinfo.php) | 生成 Windows 安装程序 `OneDraft-<版本>-win64.exe`（只在打包时用，不进程序目录） | [Inno Setup License](https://jrsoftware.org/files/is/license.txt)：可免费使用（含商用）；6.5 起官方请商业用户购买商业许可 |
| [Inno Setup 简体中文翻译](https://github.com/kira-96/Inno-Setup-Chinese-Simplified-Translation)（`desktop/ChineseSimplified.isl`，原样取自 Inno Setup 官方仓库的 `Files/Languages/ChineseSimplified.isl`，标签 `is-7_0_2`） | 安装向导的简体中文界面 | MIT |

## 商标

剪映、CapCut、JianyingPro 是字节跳动及其关联公司的商标；macOS、Apple Silicon 是 Apple Inc. 的商标，Windows 是 Microsoft Corporation 的商标；文中提到的其他产品名称归各自所有者。OneDraft 与上述公司没有关联。
