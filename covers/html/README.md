# HTML 封面模板（BotOffice 风格，12-09）

每期视频出 3 张：小红书 3:4（1080×1440）、B站 16:9（1920×1080）、B站 4:3（1440×1080）。
人像用 `covers/assets/person/` 里的 3 个文件——`person_cut.png`（只抠图）、`person_white.png`（白边 + 细黑线）、`person_black.png`（黑边）。默认是通用剪影占位图，换成自己照片的做法见 `covers/README.md`。

## 出图
```
python3 covers/html/make_cover.py covers/samples/A-大字块贴纸.json      # 出三张
python3 covers/html/make_cover.py <任务.json> --sizes xhs,b169
```
任务 json 写法看 `covers/samples/*.json`。`out` 写草稿文件夹（如 `scripts/<文件夹>/cover`，相对数据目录），草稿页会自动认 `cover*.png`。

## 4 个模板
| template | 样子 | 主要字段 |
|---|---|---|
| sticker | 大字 + 一行樱桃红斜块 + 白边人像贴纸 | chip（系列 / 期数）, lines[], key_line（哪行做色块，默认最后一行）, key_bg, hl, sub |
| window | 窗口卡里写标题（关键词黄色荧光笔）+ 黑边人像压在窗口上 + 黄便签 | window（标题栏文字）, lines[], hl, note（可用 \n 换行）, sub |
| badge | 工牌：人像装进照片框 + 挂绳 | lines[], hl, sub, dept, name, role, id, photo_bg |
| number | 红色大圆数字 + 标题 + 要点胶囊 + 白边人像 | number, unit, lines[], hl, points[]（≤3） |

公共字段：`bg`（pink / yellow / mint / sky / lilac / paper / night 或 #色值）、`pattern`（dot / grid / none）。
标题每行建议 ≤8 个字、总共 ≤12 字；放不下会自动缩字号。
