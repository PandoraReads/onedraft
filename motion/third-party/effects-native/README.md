# Effects 原生版式

组件代码来源为 [MIT 许可的 Remotion Effects Library 固定版本](https://github.com/vivmagarwal/remotion-effects-library/tree/f2781731e10e5c764498704bbbac7ca9466f5866/src/effects)。原始组件保存在 `upstream/`，`scenes.json` 指向已接入组件和可编辑字段。[上游许可](LICENSE.effects) · [Preact 许可](LICENSE.preact)

由 OneDraft 的 GSAP 时间线提供每帧时钟。使用 Preact 绘制，采用系统字体和自建示例数据。对照卡、标题、图表与清单接受各自的 `data.props`。全部在本地运行。

可在本目录运行 `npm ci --ignore-scripts` 和 `node build-runtime.mjs` 重新生成运行时。从仓库根目录执行 `~/.opencut/venv/bin/python -B tests/test_effects_native_bridge.py` 验证默认样式、编辑字段和反复跳帧。
