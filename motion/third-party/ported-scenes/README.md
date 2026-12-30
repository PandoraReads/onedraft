# 数据图表和讲解镜头

| 来源 | 固定源码版本 | 许可 |
| --- | --- | --- |
| Remotion Effects Library | [f2781731](https://github.com/vivmagarwal/remotion-effects-library/tree/f2781731e10e5c764498704bbbac7ca9466f5866) | [MIT](licenses/effects.txt) |
| Vibe Motion Code Motion Explainer | [d93c6439](https://github.com/vibe-motion/remotion-code-motion-explainer/tree/d93c64393ae4c2a5485a3f8ddf4413c1e6fbe994) | [MIT](licenses/motion-explainer.txt) |
| Video Shotcraft | [7c8f06b6](https://github.com/Vincentwei1021/video-shotcraft/tree/7c8f06b6720833a48809f2201d8085b78fa4a486) | [Apache-2.0](licenses/shotcraft.txt) |

`scenes.json` 提供入口、设计画幅和可编辑字段。原生运行时采用 Preact 和 GSAP，部分图表使用 D3。运行依赖的版本见锁文件，许可文本随 [licenses](licenses/) 分发。版式无须访问外部媒体、背景音乐或远程字体。

保留上游的动画实现。移植对分镜和冻结帧提供独立时钟，用原生画布适配画幅。Shotcraft 的配置使用中性示例字标和自绘标记。其中需要编辑文字的组件已增加 `shotCaption`，不改变上游节拍。个别数据图表采用示例数据，文字和数据可通过 `props` 编辑。

重建时在此目录运行 `npm ci --ignore-scripts`，然后运行 `node build-runtime.mjs`。也可在该命令后传一个或多个版式 ID。两个仓库的源码与生成文件同步。

程序化背景的上游组件来自 [Remocn 固定版本](https://github.com/Remocn/remocn/tree/f207d45b46d410ee626d5faf808827fd8de6eb11)。运行时使用 Paper Shaders 0.0.84 的 WebGL 2 画布，按 OneDraft 的时间线输入固定帧值。Apache 2.0 许可、NOTICE 以及附带 React 运行时代码的 MIT 许可随 [许可证目录](licenses/) 分发。该版式需要本机浏览器支持 WebGL 2。
