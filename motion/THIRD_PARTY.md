# 第三方来源与署名（motion）

OneDraft 的 motion 版式和风格包都是本项目自己写的代码。下面这些只提供了**风格描述**（配色、画面特征、适用场景），我们据此重新实现，没有使用对方的代码或素材。按 MIT 许可要求保留署名。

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
    browser-demo 浏览器演示、sketch-to-real 草图到成品、xray-reveal 透视揭秘、hero-stat 大数字、frame-break 冲出画框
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
