# 工作台的提示词（12-10）

工作台直接调模型时用的规则都在这里，改规则只改这一处。
- 文件里 `{{变量}}` 由 workbench/writer.py、analyst.py 填进去。
- 这些规则是从 Claude 对话里的三个 Skill（文案、对标拆解、对标检测）提炼出来的；Skill 那边改了大规则，这里同步改。
- `editing.md`（12-17）是第四个来源：剪辑规则，提炼自 onedraft-cut 技能（`~/.agents/skills/onedraft-cut/`）。每条后面〔〕里是原规则的编号；那边改了通用规则，这里同步改。逐片的判断（哪句是重点、哪几句留素）不写在这里，由导演稿的 `edit_design` 承担，检查在 `motion/tools/check_script.py` 的 `edit_check`。
- 标题规则（12-17）写在 `voice.md` 的「标题规则」一节里，提炼自 Claude 对话里文案 Skill（onedraft-copywriting）的「标题怎么取」；每节后面〔〕里是那边的小节号，那边改了这里同步改。`publish.md` 里的标题几行是它的摘要（分平台、红线），改那边时一并改。`writer.py` 在写口播稿、写发布文案时把最近几篇的标题追加在提示词末尾，供去重；「按要求改稿」只在作者的要求提到标题或封面时才带上这一节和 `voice.md` 文末的「出 JSON 之前先过一遍」自查清单。那边还带一个只读的自检脚本（红线词、照抄示例句、撞最近几篇、超字数），工作台这边接在 `titlecheck.py`（同一套规则）：`writer.py` 的 `gen_voice` 写完口播稿就跑一遍，有必须改的（✗）带着问题清单让模型只重起标题和封面大字（任务名 `titles`，最多两轮），口播句子不动；结果摘要存在 `voice.json` 的 `title_check` 里，稿纸左栏「标题自检」显示。稿纸上换了首选标题（`voice-save`）、「按要求改稿」提到标题或封面时会重新查；手动再查用 `/api/drafts/<cid>/ai/title-check`。
- 作者的个人偏好不写在这里：定位和口味在「常用设置 → 创作者」（common.md 里的 {{user}} / {{persona}}），改稿攒下的偏好在 `scripts/修改记录.md`（每次生成都会读）。
