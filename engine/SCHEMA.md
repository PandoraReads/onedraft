# timeline.json 格式（v0，2026-12-03）

一份 timeline.json 描述一条视频；`python3 engine/compile.py <timeline.json> [--name 草稿名]` 生成剪映草稿。
路径都相对 OneDraft 根目录。草稿重名时自动加 _v2、_v3。

| 字段 | 作用 | 说明 |
|---|---|---|
| name | 草稿名 | |
| canvas | 画幅 | 9x16 / 16x9 / 3x4 / 1x1 |
| duration | 时长（秒） | 省略时取录屏、讲解中较长者 |
| background | 背景 / 竖版装饰框 | `intro` 开场动画视频 + `still` 静态图 |
| recording | 录屏 | `src`；`aligned` 声画对齐结果（分段变速）；`window` {x,y,w,h} 放进装饰框窗口；`volume` 默认 0；`fill` 黑边处理（默认 blur 模糊背景，可写 #RRGGBB 或 false）；`camera` 放大聚焦（调试中）；`cuts` 手动剪辑点；`look` 画面处理（默认不加滤镜） |
| overlays[] | 叠加层 | `src`；`blend` normal / multiply（正片叠底，线稿）/ screen / chroma（绿幕）；`fit: "recording"` 跟录屏对齐；`start` `end` `track` |
| pip | 口播小窗 | `src` `corner`(tl/tr/bl/br) `shape`(circle/roundrect) `size_px` `margin_px` `face_dy` |
| titles[] | 标题 | `text` `preset`（titles.py 的预设，默认 撞色描边）`y`（中心像素）`start` `end` `huazi`（花字 ID）；导演稿给重点词配了关键词动画（这一句的 `kw_fx`）时，每个词一条 `{text: 词, kw: true, preset: 重点词 / 重点词·无动画, huazi, anim_in, anim_loop, anim_out}`，落在说到这个词的时刻 |
| captions | 字幕 | `src`（captions.py 输出）`y` `size` `color` `border`；`karaoke: true` 逐字点亮（剪映「卡拉OK」动画，扫过整条字幕；`karaoke_ratio` 扫完占字幕时长的比例，默认 0.95；`color` 建议设成浅灰，点亮色在剪映动画面板里改） |
| narration | 讲解 / 配音 | `src` 音频；`transcript` 逐字时间戳（自动音效、背景音乐闪避都用它）；`tts` {provider, voice, text} 配音平台（`engine/tts.py`：minimax / openai / fish / volc / elevenlabs / edge，不传 provider 用设置里的默认平台） |
| bgm | 背景音乐 | `music`：剪映音乐库名称或 ID；`volume` 说话时音量；`gap_volume` 停顿 ≥ `gap_min` 秒时抬起；自动循环、淡入淡出 |
| sfx[] | 手动音效 | `sound`（剪映音效名称或 ID）`at` 秒 `volume`；`why` 是谁加的（文案 / 导演稿 = 导演稿手写，其余是包装自动加的） |
| effects[] | 人物特效 | `{name, start, end, why}`；`why`「文案 L7」是导演稿这一句自己写的 `aroll_fx`（可写 `{name, dur}`），「自动 L7」是包装按规则加的；留素句上的自动项会被去掉 |
| stickers[] | 贴纸 | `{name, at, pos, dur, why}`；`why`「文案 L7」是这一句手写的 `sticker`，其余（如「hook L1」）是包装按句子角色自动贴的；留素句上的自动项会被去掉 |
| transitions[] | 转场 | `{at, name, dur, why?}`；没有 `why` 的是包装的章节转场，`why`「导演稿 L7」的是这一句自己写的 `transition` |
| sfx_auto | 自动音效 | `annotations` 圈注数据（画面事件）；`rules` 默认 engine/presets/sfx_rules.json；`titles` 标题弹入是否配音效；`skip` `[[起, 止], …]` 这些区间里不自动响（12-17） |
| edit | 剪辑设计（12-17） | 工作台按导演稿 `edit_design` 生成：`key_line` 重点句 id、`key_at` 它在成片里的秒数、`quiet` `[起, 止]` 它前面留的静音（成片里有背景音乐时才有，否则 null；`pause` 是粗剪实际留下的秒数，`natural` 为 1 表示重点句紧跟上一句、中间没有剪点，留的是它前面的自然停顿，有多长留多长；没有留拍为 null）——预览和推送时背景音乐在这段收到说话音量的 `quiet_volume` 倍（默认 0.35），第一个字落定时回来；`plain` `[[起, 止, 句id], …]` 留素句 + 重点句的区间，自动贴纸、自动音效都避开（也写进了 `sticker_auto.skip` 和 `sfx_auto.skip`） |
| sticker_auto | 自动贴纸 | `density` / `flavor`；`skip` `[[起, 止], …]` 这些区间里不自动贴（版式全屏时、留素句上） |

## 模块
- `compile.py` 编译器　`paths.py` 云端挂载路径 ↔ Mac 路径　`audio_lib.py` 剪映音乐 / 音效按 ID 引用
- `titles.py` 标题预设与常用　`pip.py` 口播小窗　`tts.py` 配音接口（预留，未接入）
- `presets/sfx_rules.json` 关键词 → 音效、画面事件 → 音效、防吵间隔

## 待接入
滤镜 / 美颜 / 调节、竖版放大跟随（camera.py）、motion B-roll 自动渲染、降噪与响度、口播粗剪。
