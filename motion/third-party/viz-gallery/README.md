# Viz Gallery 图解

86 个默认场景来自 MIT 许可的 [Remotion Effects Library 固定版本](https://github.com/vivmagarwal/remotion-effects-library/tree/f2781731e10e5c764498704bbbac7ca9466f5866/src/effects/diagrams/viz-gallery)。`variants.json` 的 86 份示例数据与该版本的 `variants.generated.ts` 一致。目录中的通用 Viz Gallery 条目默认指向 Clouds，与其中一个变体共用实现。

OneDraft 在离线浏览器中用 edododraw 0.16.2 将 EDD 文本编译并绘制到 SVG。移植版使用原生 GSAP 时间线按笔划推进，运行时使用系统字体。示例和编辑数据只需要图解文本。画面无上游片段、音频、品牌素材或 Remotion 运行时。

[许可证目录](licenses/) 保留了上游动画、edododraw 以及所打包的 dagre、graphlib、roughjs、hachure-fill、path-data-parser、points-on-curve、points-on-path 的 MIT 许可。esbuild 用于构建，不随运行时代码打包。

## 编辑及验证

在版式详情或导演稿的 `data.source` 中替换 EDD。每个版式接受一个对应类型的 `viz` 块。数据格式可从该版式的默认示例复制。示例和运行时支持在无网络的本地预览中使用。

重新构建共用运行时可在本目录运行 `npm ci --ignore-scripts` 和 `node build-runtime.mjs`。再从仓库根目录运行 `~/.opencut/venv/bin/python -B tests/test_native_viz_gallery.py`，检查所有默认示例以及竖屏自定义数据。
