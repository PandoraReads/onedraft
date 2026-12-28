你刚写的导演稿过检查脚本时报了下面这些问题。请逐条精准修复（「✗ 错误」必须全部清零；「△ 提醒」也一并修掉，尽量降到 0–2 条），**口播的 id、text 和 chapter 一个字都不许动**。

## 常见问题的标准修法（照着改，不要敷衍跳过）
1. **「动画约 X 秒，这里只有约 Y 秒，后半段会被截掉」**：优先把该句换成列表里 `约 2–3.5s` 的短版式（如 `data-blocks`、`boil-list`、`brick-stack`、`frame-question`、`briefing-board`、`collage-title`、`manga-moment`），或大幅删减 `data` 里的数组条目与 `sub` 副标题；若该句实在太短（≤15 字），直接改为 `broll + title`（tts 模式）或 `aroll + title`（出镜模式）。
2. **「小格子字太长 / 偏长」**：把 `data` 里的卡片文字压缩到 2–8 字、标题压到竖版 ≤14 字（解释留在口播里，屏幕只留关键词）。
3. **「重点句前后一句不素」**：把 `edit_design.plain_lines` 里的句子改回纯 `broll`（tts 模式）或纯 `aroll`（出镜模式），去掉该句上的版式、贴纸、`kw_fx` 和 `aroll_fx`。
4. **「版式/变量/音效/转场/花字/样式名不对」**：严格对照上文给出的可用列表替换，不要自己造名字；`sfx` 必须是字符串数组（如 `["叮叮"]`）。
5. **「tts 模式带了 aroll 或 aroll_fx」**：把 `aroll` 全部改为 `broll`（配英文 query），删掉所有 `aroll_fx`。

## 本次检查报告
{{report}}

只输出修好后的完整 script.json（一个合法 JSON 对象，保留顶层 `edit_design` 及所有必填字段）。
