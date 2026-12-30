# Remocn 原生版式

模板源文件取自 MIT 许可的 [Remocn 固定版本](https://github.com/Remocn/remocn/tree/f207d45b46d410ee626d5faf808827fd8de6eb11/registry/remocn)。每个版式的精确入口与默认可编辑字段见 `scenes.json`。已随源码附上 [Remocn](LICENSE.remocn) 和 [Preact](LICENSE.preact) 的 MIT 许可。

移植层用 OneDraft 的 GSAP 时间线驱动上游逐帧组件。动画采用 Preact 绘制，字体回退到本机字体。保留上游用于表达动画节奏的 frame-rate 和 timeline 工具。像素微调由浏览器自己的布局处理。示例中的第三方音视频、图片和字体文件没有纳入这些版式。

在版式详情或导演稿里用 `data.props` 修改示例列出的文字或数值。运行时仅加载固定的本机代码。

重新构建时，在当前目录运行 `npm ci --ignore-scripts` 和 `node build-runtime.mjs`。从仓库根目录运行 `~/.opencut/venv/bin/python -B tests/test_remocn_native.py` 核对两个画幅的默认渲染与跳帧。

图标使用上游的几何路径，由浏览器计算描边长度。字幕使用词条的起止毫秒，兼容本机时间线。图标沿用 [Lucide 和 Feather 的许可声明](LICENSE.lucide)。用户下架的条目及已知同源别名维护在 [迁移排除表](../../catalog/retired_imports.json)，重建工具会拒绝这些条目。
