# Remotion Effects Library 移植记录

上游代码为 MIT 许可，版权归 Vivek Agarwal。固定版本为 [f2781731e10e5c764498704bbbac7ca9466f5866](https://github.com/vivmagarwal/remotion-effects-library/tree/f2781731e10e5c764498704bbbac7ca9466f5866)，随代码保留 [上游许可](LICENSE)。

| OneDraft 版式 | 上游原件 | 原生改动 |
| --- | --- | --- |
| `effects-donut-progress` | [DonutProgress.tsx](https://github.com/vivmagarwal/remotion-effects-library/blob/f2781731e10e5c764498704bbbac7ca9466f5866/src/effects/charts/donut-progress/DonutProgress.tsx) | 环形扫入与数字同步，按画幅排列指标 |
| `effects-sunburst-rings` | [SunburstRings.tsx](https://github.com/vivmagarwal/remotion-effects-library/blob/f2781731e10e5c764498704bbbac7ca9466f5866/src/effects/charts/sunburst-rings/SunburstRings.tsx) | 用两级加权扇区展现构成，外圈分批出现 |
| `effects-sankey-flow` | [SankeyFlow.tsx](https://github.com/vivmagarwal/remotion-effects-library/blob/f2781731e10e5c764498704bbbac7ca9466f5866/src/effects/charts/sankey-flow/SankeyFlow.tsx) | 用两列和矩阵表示单阶段分流，按数值分配带宽 |

运行时绘制使用 Canvas、系统字体和 OneDraft 已有 GSAP。示例使用自建数据。上游 Remotion、D3、字体和演示媒体均未随这一批分发。

## 下一批如何接入

固定上游版本，核对组件代码、依赖及媒体许可。把可用动画移植为原生模板，提供默认值以及至少一份不同数据的示例。为导演选型补充 `motion/catalog/layout_usage.json`，重新生成目录。

移植到两个工作区后分别跑以下命令。

```sh
~/.opencut/venv/bin/python -B motion/tools/layout_catalog.py
~/.opencut/venv/bin/python -B tests/test_native_effects.py
```

测试覆盖目录注册、默认和自定义数据、横竖屏离线绘制与反复跳帧。新增版式时可扩充测试批次。交付前用 `motion/tools/render_motion.py` 实际导出，并用 ffprobe 核对输出画幅、帧率和帧数。
