# 动效库（docs/motion/）—— 发布与维护说明

网站 `/motion/` 是 OneDraft 应用里全部 Motion 版式的在线橱窗：实时预览、换风格包、下载模板包（zip），
用户在工作台「素材库 → Motion 版式 → 自定义上传」一键导入。**本页内容全部由脚本从应用端 `motion/` 生成，手改无效。**

## 文件构成

```
docs/motion/
  build.py        生成器：读 motion/ 目录，产出下面所有内容（只读应用端，不写）
  index.html      动效库页面（读 catalog.json 渲染）
  motion.css / motion.js
  catalog.json    [生成] 页面数据：版式元信息、风格包、用途
  assets/         [生成] 预览共享资产：gsap、字体、ink.js/base.css、18 个风格包
  t/<name>/       [生成] 每个版式的预览页（画布占位符已替换，浏览器直接跑 GSAP）
  packs/<name>.zip [生成] 可导入工作台的模板包（template.html + meta.json + 示例数据）
```

## 日常：发布一套新动效

1. **做版式**：在 `motion/templates/<新id>/` 放 `template.html`（规范见工作台「素材库 → 下载标准模板包」），如果版式有自带图片/JSON 一并放这里。
2. **登记用途**：在 `motion/catalog/layout_usage.json` 的 `layouts` 里补一条（`i` 意图 / `w` 什么时候用 / `x` 示范口播 / `t` 调性 / `s` 位置）。
3. **生成目录**：仓库根目录跑 `python3 motion/tools/layout_catalog.py`（重新生成 layouts.json / layout_guide.md）。
4. **发布网站**：`python3 docs/motion/build.py`，然后提交 `docs/motion/`、`motion/` 的改动并推 GitHub → Vercel 自动部署上线（首次需先 `vercel git connect` 授权一次）。
5. **进应用**：新版式随应用发版内置；老版本用户从动效库下载 zip 导入即可用上。

## 原理备忘

- 预览 = 卡片里一个 iframe 加载 `t/<name>/index.html`。build.py 把模板里的
  `fonts/…`、`style.css`、`gsap.min.js`、`ink.js`、`base.css` 改写成 `/motion/assets/…` 绝对路径，
  `vars.js` 写进各版式目录（默认值取自 layouts.json 的 vars）。
- 换风格包 = 改 iframe 里 `#od-style` 这个 `<link>` 的 href，再让时间线 `play(0)`，不用重建页面。
- zip 就是应用上传接口吃的标准格式；同名版式会被工作台拒绝导入（防止覆盖内置），这是有意为之——
  页面和包内 README 都向用户解释了「已内置就无需导入」。
- 时长用 `motion/tools/render_motion.py` 的 `duration_for()` 按示例数据算，和工作台渲染一致。
