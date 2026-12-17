# 示例内容

第一次打开 OneDraft，数据目录是空的，工作台会把这里的示范内容复制进去，让你直接看到一条视频从草稿到成片的完整样子（只自动跑一次；之后可以在「常用设置 → 创作者与目录」里点「载入示例」补齐缺的）。

里面的口播全部是 **macOS 系统语音合成的**，出镜画面是 **占位图**，对标条目拆的就是这条示例成片本身——没有任何真人素材和第三方内容。

| 目录 | 内容 |
|---|---|
| `projects/demo-first-video/` | 一个跑完整条流水线的示例项目：`script.json` 导演稿（12 句、6 种版式、一句重点句、一张片尾卡）、`raw/口播.mp4`、`captions_fix.json`（这一条的识别纠错：合成语音的几个同音字）、`work/` 里是粗剪、字幕、对齐、版式动画、时间线和 **`preview.mp4` 预览成片**。可以直接点「一键剪辑」重跑一遍看每个阶段。 |
| `scripts/demo-first-video/` | 同一份稿子在草稿箱里的样子：选题 → 口播稿（voice.json）→ 导演稿（script.json）→ 提词稿.md，阶段在「创作中」，并关联了上面的项目。 |
| `scripts/demo-topic-only/` | 一张只有选题、还没写稿的草稿：从这里点「AI 写稿」就是真实使用的起点（需要先填一个大模型的 API Key）。 |
| `breakdown/demo-first-video/` | 一条对标拆解：把示例成片当对标视频拆了结构、镜头、包装和可复刻清单。点开能看到完整报告。 |
| `breakdown/SCHEMA.md` | 拆解数据和导演稿的数据格式说明。 |
| `breakdown/对标拆解指南-给其他agent.md` | 把拆解工作交给外部 agent（Codex / Claude 等）时给它的操作说明。 |
| `breakdown/products.md` | 「产品卖点」模板：讲自己产品时先填它，写稿会用到。 |

换上你自己的内容：在示例项目里点「二创」复制一份，或者「＋ 新建项目」从头开始。示例项目可以随时归档，不影响别的。

重新生成示例素材（需要 macOS、带字幕滤镜的 ffmpeg——见 `workbench/setup.sh`，否则预览里没有字幕——和 Pillow）：
```bash
python3 tools/make_demo_assets.py /tmp/demo/projects/demo-first-video     # 合成口播 + 占位画面 + 导演稿
ONEDRAFT_DATA_DIR=/tmp/demo python3 onedraft.py run demo-first-video transcribe roughcut captions align layouts broll timeline preview
```
