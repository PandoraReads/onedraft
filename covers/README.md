# covers/ —— 封面

OneDraft 有两种封面：

## 1. AI 封面（工作台里点「生成封面」）
草稿页写完导演稿后点「生成封面」：AI 先写 3 款封面提示词，再调**你自己配置的生图接口**出图。
- 接口：OpenAI 兼容的 `/images/generations`。在「常用设置 → 素材与配音 → AI 封面」里填 Key、接口地址、模型名；没填会提示去哪里填。
- 任务和结果在你的配置目录下：`covers/jobs/<任务名>.json`、`covers/out/<任务名>/*.png`（配置目录的位置见「常用设置 → 创作者与目录」）。
- 生成的图会复制进草稿文件夹的 `cover/`，草稿页自动认。
- 提示词模板在 `workbench/prompts/cover.md`，想改风格直接改它。

## 2. HTML 模板封面（离线，不调模型）
`covers/html/` 里有 4 个版式模板（大字贴纸 / 窗口便签 / 工牌 / 数字承诺），用浏览器渲染成 3 个尺寸，纯本地、不要 Key。适合 fixed 风格的系列封面，也可以给自己或 agent 批量出图。用法见 [covers/html/README.md](html/README.md)，示例任务在 `covers/samples/`。

## 换成自己的照片（HTML 模板用）
模板里的人像默认是 `covers/assets/person/` 下的**通用剪影占位图**（`person_cut.png` / `person_white.png` / `person_black.png`，由 `covers/html/make_silhouette.py` 生成，不含真人照片）。要换成自己：
1. 拍一张正脸、胸口以上、背景干净的照片（竖拍）。
2. 抠成透明 PNG（任意抠图工具）。
3. 运行 `python3 covers/html/person_outline.py <抠好的.png> covers/assets/person/person`，会覆盖生成白边 / 黑边 / 纯抠图三个文件。

只在本地用，别把真人照片提交进仓库。
