#!/usr/bin/env python3
"""BotOffice 风格版式（12-09）：16 个，来自「BotOffice 风格动效样片」（motion/styles/BotOffice风格动效样片.html）。
纸感新粗野主义：墨黑粗描边 + 零模糊硬投影 + 纯色贴纸卡；底色跟风格包走（botoffice / -pink / -yellow / -mint / -sky / -lilac / -night），
所以同一个版式换风格包就换底色，剪辑流程会按章节自动轮换（pipeline.stage_layouts）。
设计稿是 1920×1080 的舞台，按画布等比缩放居中（竖版画布会上下留底色，正文仍可读；竖版专用排版以后再做）。
原创实现。运行：python3 motion/tools/_gen_bo.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
CSS0 = """  #layer > .bo { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; color: var(--ink, #16130F);
    font-family: 'Noto Sans SC', 'Noto Sans CJK SC', 'PingFang SC', var(--font-hand), sans-serif;
    --k: var(--ink, #16130F); --y: #FFD84D; --p: #F6A9DC; --m: #A8E6C4; --s: #A9DCF5; --l: #C9B8F5; --r: #E63946; --g: #2FA884; --w: #FFFFFF; }
  .bo .ab { position: absolute; }
  .bo .box { border: 5px solid var(--k); box-shadow: 12px 12px 0 var(--k); background: var(--w); box-sizing: border-box; }
  .bo .chip { display: inline-block; padding: 8px 22px; font-weight: 700; font-size: 34px; line-height: 1.2; border: 4px solid var(--k); border-radius: 999px;
    box-shadow: 6px 6px 0 var(--k); background: var(--w); white-space: nowrap; }
  .bo .mono { font-family: 'JetBrains Mono', 'SF Mono', Menlo, monospace; }
  .bo .disp { font-family: 'Space Grotesk', 'Noto Sans SC', 'PingFang SC', sans-serif; }
  .bo .h2 { font-weight: 900; font-size: 92px; line-height: 1.1; white-space: nowrap; color: var(--title-ink, var(--k)); }
  .bo .tblock { display: inline-block; padding: 14px 40px; font-weight: 900; font-size: 120px; line-height: 1.1; border: 6px solid var(--k); box-shadow: 16px 16px 0 var(--k); white-space: nowrap; }
  .bo .win { border-radius: 26px; overflow: hidden; }
  .bo .bar { height: 64px; border-bottom: 5px solid var(--k); display: flex; align-items: center; gap: 14px; padding: 0 24px; background: var(--w); font-weight: 700; font-size: 30px; }
  .bo .bar i { width: 22px; height: 22px; border-radius: 50%; border: 4px solid var(--k); display: inline-block; }
  .bo .cube { position: absolute; width: 220px; height: 220px; }
  .bo .cube .f { position: absolute; inset: 0; background: #fff; border: 6px solid var(--k); border-radius: 26px; box-shadow: 14px 14px 0 var(--sh, var(--k)); }
  .bo .cube .t { position: absolute; left: 0; right: 0; top: 0; height: 62px; background: var(--hat, var(--r)); border-bottom: 6px solid var(--k); border-radius: 20px 20px 0 0; }
  .bo .cube .e { position: absolute; top: 100px; width: 22px; height: 34px; background: var(--k); border-radius: 6px; }
  .bo .cube .mo { position: absolute; top: 150px; left: 92px; width: 36px; height: 18px; border: 6px solid var(--k); border-top: 0; border-radius: 0 0 20px 20px; }
  .bo .cube .ck { position: absolute; top: 142px; width: 30px; height: 14px; background: #F7B6BC; border-radius: 8px; }
"""
JS0 = """
    const ST = K.el('bo', null), sc = Math.min(W / 1920, H / 1080);
    ST.style.transform = `translate(${(W - 1920 * sc) / 2}px, ${(H - 1080 * sc) / 2}px) scale(${sc})`;
    const $ = s => ST.querySelector(s), $$ = s => [...ST.querySelectorAll(s)];
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const P = v => { const x = K.parse(v); return x == null ? [] : x; };
    const COL = { yellow: '#FFD84D', pink: '#F6A9DC', mint: '#A8E6C4', sky: '#A9DCF5', lilac: '#C9B8F5', red: '#E63946', green: '#2FA884', white: '#FFFFFF', night: '#221C30' };
    const col = (c, i) => COL[c] || (c && c[0] === '#' ? c : ['#FFD84D', '#F6A9DC', '#A8E6C4', '#A9DCF5', '#C9B8F5'][(i || 0) % 5]);
    const pop = { scale: .6, opacity: 0, ease: 'back.out(2.2)', duration: .55 };
    const slideL = { x: -140, opacity: 0, duration: .45, ease: 'power3.out' };
    const cube = (x, y, s, hat, shadow) => `<div class="cube" style="left:${x}px;top:${y}px;transform:scale(${s || 1});--hat:${hat || '#E63946'};${shadow ? '--sh:' + shadow : ''}"><div class="f"></div><div class="t"></div><div class="e" style="left:70px"></div><div class="e" style="left:128px"></div><div class="ck" style="left:40px"></div><div class="ck" style="left:150px"></div><div class="mo"></div></div>`;
    const H2 = (id, text, x, y, fs) => `<div class="ab h2" id="${id}" style="left:${x || 110}px;top:${y || 70}px;${fs ? 'font-size:' + fs + 'px' : ''}">${esc(text)}</div>`;
    const HOLD = parseFloat(K.V.hold || '1.5');
"""


def _defaults(vars_):
    out = {}
    for v in json.loads(vars_.replace("&#39;", "'")):
        d = v["default"]
        try: out[v["id"]] = json.loads(d) if d.strip()[:1] in "[{" else d
        except Exception: out[v["id"]] = d
    return out


def lay(name, label, ref, vars_, css, js, dur, examples, usage):
    dv = _defaults(vars_)   # 没传的变量按默认值算时长，和画面一致
    L[name] = dict(label=label, ref=ref, vars=vars_, css=CSS0 + css, js=JS0 + js, dur=lambda d, f=dur: f({**dv, **{k: v for k, v in d.items() if v not in (None, "")}}),
                   examples=examples, usage=usage)


H = lambda d, base: round(base + float(d.get("hold") or 1.5), 2)
n = lambda d, k: len(d.get(k) or [])

# ---------------------------------------------------------------- 1 片头
lay("bo-title", "BotOffice 片头", "BotOffice 样片 1：方块头机器人掉下来回弹，樱桃红标题块斜着弹出，下面一个期数胶囊",
    V(("title", "标题（≤10 字）", "我的 AI 同事们"), ("sub", "副标题胶囊（可空）", "一人公司 · 第 12 期"), ("hat", "机器人帽子颜色：red / yellow / pink / mint / sky / lilac", "red"), ("hold", "停几秒", "1.5")),
    "", """
    ST.innerHTML = cube(850, 170, 1, col(K.V.hat)) + `<div class="ab" id="t" style="left:0;right:0;top:500px;text-align:center"><span class="tblock disp" style="background:#E63946;color:#fff;transform:rotate(-2deg)">${esc(K.V.title)}</span></div>`
      + (K.V.sub ? `<div class="ab" id="u" style="left:0;right:0;top:720px;text-align:center"><span class="chip" style="font-size:40px">${esc(K.V.sub)}</span></div>` : '');
    tl.from($('.cube'), { y: -500, opacity: 0, ease: 'bounce.out', duration: .9 }, .1);
    tl.from($('#t'), { ...pop, rotation: -12 }, .7);
    if ($('#u')) tl.from($('#u'), { y: 60, opacity: 0, duration: .4, ease: 'back.out(2)' }, 1.1);
    tl.to($('.cube'), { rotation: -6, yoyo: true, repeat: 3, duration: .18 }, 1.6);""",
    lambda d: H(d, 2.4), {"default": {}, "launch": {"title": "BotOffice 上线了", "sub": "给 AI 员工的 3D 办公室", "hat": "yellow"}},
    {"i": ["hook"], "t": "趣味", "s": "open", "w": "片头亮片名：方块头机器人掉下来 + 樱桃红标题块；BotOffice 风格片的默认片头", "x": "这期聊聊我的 AI 同事们。"})

# ---------------------------------------------------------------- 2 章节页
lay("bo-chapter", "BotOffice 章节页", "BotOffice 样片 2：CHAPTER 标签弹出，大标题从左滑进，说明一行，右下角机器人落下",
    V(("tag", "章节标签", "CHAPTER 01"), ("title", "大标题（可用 \\n 换行）", "一个群，\\n三家 Agent"), ("desc", "说明一行（可空）", "方案、写码、复查，交给同一个群接力完成"),
      ("hat", "机器人帽子颜色", "yellow"), ("hold", "停几秒", "1.5")),
    "", """
    const lines = String(K.V.title || '').split(/\\\\n|\\n/);
    ST.innerHTML = `<div class="ab" style="left:120px;top:110px"><span class="chip mono" id="k" style="background:#FFD84D">${esc(K.V.tag)}</span></div>`
      + `<div class="ab h2" id="t" style="left:120px;top:220px;font-size:${lines.length > 1 ? 150 : 130}px">${lines.map(esc).join('<br>')}</div>`
      + (K.V.desc ? `<div class="ab" id="p" style="left:126px;top:${lines.length > 1 ? 640 : 460}px;font-weight:700;font-size:46px;line-height:1.5;max-width:1200px;color:var(--title-ink,var(--k))">${esc(K.V.desc)}</div>` : '')
      + cube(1460, 560, 1.3, col(K.V.hat));
    tl.from($('#k'), pop, .1); tl.from($('#t'), { x: -140, opacity: 0, duration: .5, ease: 'power3.out' }, .25);
    if ($('#p')) tl.from($('#p'), { y: 40, opacity: 0, duration: .4 }, .7);
    tl.from($('.cube'), { y: -400, opacity: 0, ease: 'bounce.out', duration: .9 }, .9);""",
    lambda d: H(d, 2.0), {"default": {}, "single": {"tag": "CHAPTER 02", "title": "先看成品", "desc": "", "hat": "mint"}},
    {"i": ["chapter"], "t": "趣味", "s": "turn", "w": "进入新章节：整屏章节色 + CHAPTER 标签 + 大标题；配合风格包按章节换底色", "x": "第一部分，一个群里怎么让三家 Agent 接力。"})

# ---------------------------------------------------------------- 3 窗口卡 · 群聊
lay("bo-window", "BotOffice 窗口卡群聊", "BotOffice 样片 3：章节标签，窗口卡升起，左边成员列表逐个弹入，右边消息一条条出现，最后一个按钮被按下",
    V(("tag", "左上章节标签（可空）", "设置 → 群聊"), ("window", "窗口标题", "BotOffice · 群聊"),
      ("members", "成员 JSON：[{name, role, color?}]（2–5 个）", [{"name": "Claude", "role": "策划", "color": "pink"}, {"name": "Codex", "role": "写码", "color": "mint"}, {"name": "Grok", "role": "复查", "color": "sky"}, {"name": "小黑", "role": "剪辑", "color": "yellow"}]),
      ("messages", "消息 JSON：[{name, text, color?}]（1–4 条）", [{"name": "Claude", "text": "先拆成三步：界面、接口、测试。", "color": "pink"}, {"name": "Codex", "text": "界面写好了，接口跑通。", "color": "mint"}, {"name": "Grok", "text": "复查：第 12 行按钮太挤，其余没问题。", "color": "sky"}]),
      ("button", "右下角按钮（可空）", "发给群 →"), ("hold", "停几秒", "1.5")),
    "", """
    const mem = P(K.V.members).slice(0, 5), msg = P(K.V.messages).slice(0, 4);
    ST.innerHTML = (K.V.tag ? `<div class="ab" style="left:90px;top:70px"><span class="chip" id="k" style="background:#A9DCF5">${esc(K.V.tag)}</span></div>` : '')
      + `<div class="ab box win" id="w" style="left:260px;top:170px;width:1400px;height:820px"><div class="bar mono"><i style="background:#E63946"></i><i style="background:#FFD84D"></i><i style="background:#2FA884"></i><span style="margin-left:16px">${esc(K.V.window)}</span></div>
        <div style="display:grid;grid-template-columns:380px 1fr;height:751px"><div style="border-right:5px solid var(--k);padding:28px;background:#FBF8F2;display:flex;flex-direction:column;gap:18px">
        ${mem.map((m, i) => `<div class="mi" style="display:flex;align-items:center;gap:16px;border:4px solid var(--k);border-radius:16px;padding:12px 16px;background:#fff;box-shadow:5px 5px 0 var(--k)"><span class="mono" style="width:56px;height:56px;border:4px solid var(--k);border-radius:12px;background:${col(m.color, i)};display:flex;align-items:center;justify-content:center;font-weight:900;font-size:26px">${esc([...(m.name || '?')][0])}</span><span><b style="font-weight:900;font-size:32px">${esc(m.name)}</b><br><span style="font-size:24px">${esc(m.role)}</span></span></div>`).join('')}</div>
        <div style="padding:44px 48px;display:flex;flex-direction:column;gap:40px">${msg.map((m, i) => `<div class="ms" style="display:flex;gap:22px;align-items:flex-start"><span class="mono" style="flex:none;width:76px;height:76px;border:4px solid var(--k);border-radius:50%;background:${col(m.color, i)};display:flex;align-items:center;justify-content:center;font-weight:900;font-size:28px">${esc([...(m.name || '?')][0])}</span><div style="border:4px solid var(--k);border-radius:20px;padding:16px 24px;background:#fff;box-shadow:6px 6px 0 var(--k);font-weight:700;font-size:42px;line-height:1.45">${esc(m.text)}</div></div>`).join('')}</div></div></div>`
      + (K.V.button ? `<div class="ab" id="b" style="left:1300px;top:880px"><span class="chip" style="background:#E63946;color:#fff;font-size:38px;padding:12px 34px;border-radius:14px">${esc(K.V.button)}</span></div>` : '');
    if ($('#k')) tl.from($('#k'), pop, .05);
    tl.from($('#w'), { y: 120, opacity: 0, duration: .55, ease: 'back.out(1.6)' }, .15);
    tl.from($$('.mi'), { x: -60, opacity: 0, stagger: .12, duration: .35, ease: 'back.out(2)' }, .6);
    const t0 = .9 + mem.length * .12;
    tl.from($$('.ms'), { y: 40, opacity: 0, stagger: .45, duration: .4, ease: 'back.out(2)' }, t0);
    if ($('#b')) { const tb = t0 + msg.length * .45 + .2; tl.from($('#b'), pop, tb); tl.to($('#b .chip'), { x: 6, y: 6, boxShadow: '0 0 0 #16130F', duration: .1, yoyo: true, repeat: 1 }, tb + .6); }""",
    lambda d: H(d, 1.0 + n(d, "members") * 0.12 + n(d, "messages") * 0.45 + 1.0), {"default": {}},
    {"i": ["demo", "concept"], "t": "趣味", "s": "body", "w": "讲多个 Agent / 同事在一个群里接力：窗口卡里左边成员、右边消息逐条出现，最后按下发送", "x": "我把需求丢进群里，三家 Agent 自己分工。"})

# ---------------------------------------------------------------- 4 证据墙
lay("bo-evidence", "BotOffice 证据墙", "BotOffice 样片 4：2–3 张截图卡从上面斜着落下，贴上彩色胶带，下方弹出结论标签",
    V(("title", "标题", "大家怎么用"),
      ("cards", "卡片 JSON：[{name, handle?, quote, tag, color?}]（2–3 张）", [{"name": "示例用户 A", "handle": "@sample_1", "quote": "“排队的任务回家前就跑完了。”", "tag": "出门后用手机看进度", "color": "pink"}, {"name": "示例用户 B", "handle": "@sample_2", "quote": "“三家 Agent 在一个群里接力。”", "tag": "一个群处理三个仓库", "color": "sky"}, {"name": "示例用户 C", "handle": "@sample_3", "quote": "“谁在等我回话，点一下就知道。”", "tag": "工位卡一眼看谁卡住", "color": "mint"}]),
      ("hold", "停几秒", "1.5")),
    "", """
    const cs = P(K.V.cards).slice(0, 3), m = cs.length, gap = m === 2 ? 760 : 580, x0 = (1920 - (m - 1) * gap - 460) / 2, rots = [-5, 2, 6];
    ST.innerHTML = `<div class="ab h2" style="left:110px;top:70px"><span id="t" style="display:inline-block;background:#fff;border:5px solid var(--k);box-shadow:10px 10px 0 var(--k);padding:4px 30px;color:var(--k)">${esc(K.V.title)}</span></div>`
      + cs.map((c, i) => { const cc = col(c.color, i), r = rots[i % 3]; return `<div class="ab cd" style="left:${x0 + i * gap}px;top:${240 + (i % 2) * 20}px;width:460px;transform:rotate(${r}deg)"><div class="tp" style="position:absolute;left:150px;top:-26px;width:170px;height:48px;background:${cc};opacity:.9;border:3px solid var(--k);transform:rotate(${-r * 1.5}deg)"></div><div class="box" style="height:500px;padding:34px;border-radius:12px"><div style="display:flex;gap:16px;align-items:center"><span style="width:70px;height:70px;border-radius:50%;border:4px solid var(--k);background:${cc}"></span><span><b style="font-weight:900;font-size:32px">${esc(c.name)}</b><br><span class="mono" style="font-size:24px">${esc(c.handle || '')}</span></span></div><p style="font-weight:700;font-size:40px;line-height:1.5;margin:34px 0 0">${esc(c.quote)}</p></div><div class="ab tg" style="left:30px;top:540px"><span class="chip" style="background:${cc};border-radius:10px;font-size:34px">${esc(c.tag)}</span></div></div>`; }).join('');
    tl.from($('#t'), { ...pop, rotation: -6 }, .05);
    tl.from($$('.cd'), { y: -500, opacity: 0, stagger: .25, duration: .7, ease: 'back.out(1.4)' }, .3);
    tl.from($$('.tp'), { scaleX: 0, stagger: .25, duration: .25 }, 1);
    tl.from($$('.tg'), { ...pop, stagger: .25 }, 1.6);""",
    lambda d: H(d, 2.3 + n(d, "cards") * 0.25), {"default": {}},
    {"i": ["proof"], "t": "趣味", "s": "body", "w": "摆证据：几条用户反馈 / 推文 / 评论截图斜贴在墙上，胶带 + 一句结论标签（名字用真实来源或标明示例）", "x": "看看大家都怎么用它。"})

# ---------------------------------------------------------------- 5 分支概念图
lay("bo-branch", "BotOffice 分支图", "BotOffice 样片 5：根卡弹出，黑线描出来连到 2–3 张分支卡",
    V(("title", "标题", "一个仓库，两个工作区"), ("root", "根卡 JSON：{title, desc, color?}", {"title": "main", "desc": "同一个仓库", "color": "yellow"}),
      ("branches", "分支 JSON：[{title, desc, color?}]（2–3 个）", [{"title": "notes-ui", "desc": "界面任务 · 独立目录", "color": "mint"}, {"title": "notes-docs", "desc": "文档任务 · 独立目录", "color": "pink"}]),
      ("hold", "停几秒", "1.5")),
    "", """
    const rt = K.parse(K.V.root) || {}, br = P(K.V.branches).slice(0, 3), m = br.length, step = m === 3 ? 250 : 380;
    const ys = br.map((_, i) => 640 + (i - (m - 1) / 2) * step);
    const card = (id, c, x, y, w, i) => `<div class="ab box ${id}" style="left:${x}px;top:${y - 100}px;width:${w}px;height:200px;background:${col(c.color, i)};border-radius:20px;padding:26px 34px"><div class="disp" style="font-weight:900;font-size:58px;white-space:nowrap">${esc(c.title)}</div><div style="font-weight:700;font-size:32px">${esc(c.desc || '')}</div></div>`;
    ST.innerHTML = H2('t', K.V.title) + `<svg class="ab" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">${ys.map(y => `<path class="ln" d="M610 640 C 800 640, 800 ${y}, 1010 ${y}" fill="none" stroke="currentColor" stroke-width="8"/>`).join('')}<circle id="nd" cx="760" cy="640" r="14" fill="currentColor"/></svg>`
      + card('r0', rt, 170, 640, 440, 0) + br.map((b, i) => card('bi', b, 1010, ys[i], 560, i + 1)).join('');
    tl.from($('#t'), slideL, .05); tl.from($('.r0'), pop, .4);
    const ls = $$('.ln'); ls.forEach(p => { const l = p.getTotalLength(); p.style.strokeDasharray = l; p.style.strokeDashoffset = l; });
    tl.to(ls, { strokeDashoffset: 0, duration: .6, ease: 'power2.inOut' }, .9);
    tl.from($('#nd'), { scale: 0, transformOrigin: 'center', duration: .3, ease: 'back.out(3)' }, .9);
    tl.from($$('.bi'), { ...pop, stagger: .2 }, 1.4);""",
    lambda d: H(d, 2.0 + n(d, "branches") * 0.2), {"default": {}, "three": {"title": "一个需求，三条路", "root": {"title": "需求", "desc": "只说一次"}, "branches": [{"title": "Claude", "desc": "写方案"}, {"title": "Codex", "desc": "写代码"}, {"title": "Grok", "desc": "查资料"}]}},
    {"i": ["concept"], "t": "清爽", "s": "body", "w": "一个东西分出几条（仓库 → 工作区、需求 → 分工）：根卡 + 黑线 + 分支卡", "x": "同一个仓库，开两个工作区，互不打架。"})

# ---------------------------------------------------------------- 6 代码 + 便签
lay("bo-sticky", "BotOffice 便签批注", "BotOffice 样片 6：代码窗口升起，黄色便签啪地拍上去，窗口被震一下",
    V(("title", "标题", "把意见写在代码旁边"), ("window", "窗口标题", "diff · style.css"),
      ("code", "代码行 JSON：字符串数组；以 - 开头标红、+ 开头标绿", [".toolbar {", "  display: flex;", "  gap: 4px;", "  padding: 8px 12px;", "}", "- .btn { margin: 0 2px; }", "+ .btn { margin: 0 12px; }"]),
      ("note", "便签大字（≤6 字）", "按钮太挤"), ("note_sub", "便签小字（可空）", "第 12 行，间距改 12px"), ("hold", "停几秒", "1.5")),
    "", """
    const code = P(K.V.code).slice(0, 9);
    ST.innerHTML = H2('t', K.V.title) + `<div class="ab box win" id="w" style="left:180px;top:230px;width:1320px;height:720px;background:#1D1915"><div class="bar mono"><i style="background:#E63946"></i><i style="background:#FFD84D"></i><i style="background:#2FA884"></i><span style="margin-left:16px">${esc(K.V.window)}</span></div>
      <div class="mono" style="padding:30px 40px;color:#E9E4D8;font-weight:500;font-size:34px;line-height:1.75;white-space:pre">${code.map(l => { const s = String(l); const bg = s[0] === '-' ? '#5A1E22' : s[0] === '+' ? '#1E4A36' : ''; return `<div style="${bg ? 'background:' + bg + ';margin:0 -40px;padding:0 40px' : ''}">${esc(s) || ' '}</div>`; }).join('')}</div></div>`
      + `<div class="ab box" id="n" style="left:1300px;top:540px;width:430px;height:330px;background:#FFD84D;padding:34px;transform:rotate(6deg)"><div style="font-weight:900;font-size:64px;line-height:1.2">${esc(K.V.note)}</div>${K.V.note_sub ? `<div style="font-weight:700;font-size:34px;line-height:1.5;margin-top:16px">${esc(K.V.note_sub)}</div>` : ''}</div>`;
    tl.from($('#t'), slideL, .05); tl.from($('#w'), { y: 100, opacity: 0, duration: .5, ease: 'back.out(1.5)' }, .2);
    tl.from($('#n'), { scale: 2.2, rotation: -20, opacity: 0, duration: .35, ease: 'power4.in' }, 1.4);
    tl.to($('#w'), { x: -8, yoyo: true, repeat: 3, duration: .05 }, 1.75);""",
    lambda d: H(d, 2.1), {"default": {}},
    {"i": ["demo", "emphasis"], "t": "清爽", "s": "body", "w": "代码 / 文档上的一处重点：窗口里放代码（-/+ 标红绿），黄便签拍上去写意见", "x": "我直接在这一行写意见，它就改。"})

# ---------------------------------------------------------------- 7 工牌
lay("bo-badge", "BotOffice 员工工牌", "BotOffice 样片 7：BotOffice 工牌顺着挂绳落下来晃动，旁边标题和说明，底部招聘按钮弹出",
    V(("title", "左侧标题（可用 \\n 换行）", "新同事\\n报到"), ("desc", "左侧说明（可空）", "每个 Bot 一张工牌：部门、职责、工时，一眼看清"),
      ("dept", "部门代号（2 字母）", "CR"), ("name", "员工名", "选题编辑"), ("duty", "一句话职责", "每天早上交 3 个选题"), ("id", "工号", "CR-07"),
      ("hours", "工时", "9:00–18:00"), ("level", "等级", "Lv.3"), ("avatar", "头像里的字（1–2 个）", ">_"), ("button", "底部按钮（可空）", "招聘 · 1 金币"), ("hold", "停几秒", "1.5")),
    "", """
    const lines = String(K.V.title || '').split(/\\\\n|\\n/);
    ST.innerHTML = `<div class="ab h2" id="t" style="left:110px;top:120px;font-size:100px">${lines.map(esc).join('<br>')}</div>`
      + (K.V.desc ? `<div class="ab" id="p" style="left:116px;top:${120 + lines.length * 115 + 30}px;font-weight:700;font-size:42px;line-height:1.6;width:640px;color:var(--title-ink,var(--k))">${esc(K.V.desc)}</div>` : '')
      + `<div class="ab" style="left:0;right:0;top:-20px;height:8px;background:var(--k)"></div>
      <div class="ab" id="bd" style="left:1080px;top:-20px;width:560px;transform-origin:280px 0"><div style="margin:0 auto;width:24px;height:200px;background:repeating-linear-gradient(var(--k) 0 18px,#fff 18px 28px);border:4px solid var(--k)"></div>
      <div class="box" style="border-radius:30px;overflow:hidden;box-shadow:14px 14px 0 var(--k)"><div style="background:var(--k);color:#fff;padding:22px 30px;display:flex;justify-content:space-between;align-items:center"><span class="disp" style="font-weight:900;font-size:38px">BotOffice</span><span class="mono" style="font-weight:700;font-size:52px;color:#E63946">${esc(K.V.dept)}</span></div>
      <div style="padding:28px 30px;display:grid;grid-template-columns:150px 1fr;gap:24px;align-items:center"><div class="mono" style="width:150px;height:150px;border:5px solid var(--k);border-radius:18px;background:#FDE3E1;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:64px">${esc(K.V.avatar)}</div>
      <div><div style="font-weight:900;font-size:50px;line-height:1.15">${esc(K.V.name)}</div><div style="font-size:30px;line-height:1.4;color:#4a443b">${esc(K.V.duty)}</div><div class="mono" style="font-size:28px;margin-top:6px">ID · ${esc(K.V.id)}</div></div></div>
      <div class="mono" style="margin:0 30px 30px;border:4px solid var(--k);border-radius:16px;display:grid;grid-template-columns:1fr 1fr;font-size:28px"><div style="padding:14px 20px;border-right:4px solid var(--k)">工时<br><b>${esc(K.V.hours)}</b></div><div style="padding:14px 20px">等级<br><b>${esc(K.V.level)}</b></div></div></div></div>`
      + (K.V.button ? `<div class="ab" id="h" style="left:1180px;top:960px"><span class="chip" style="background:#2FA884;color:#fff;border-radius:14px">${esc(K.V.button)}</span></div>` : '');
    tl.from($('#t'), slideL, .05); if ($('#p')) tl.from($('#p'), { y: 40, opacity: 0, duration: .4 }, .4);
    tl.from($('#bd'), { y: -900, duration: .9, ease: 'back.out(1.1)' }, .5);
    tl.to($('#bd'), { rotation: 3, duration: .6, yoyo: true, repeat: 3, ease: 'sine.inOut' }, 1.4);
    if ($('#h')) tl.from($('#h'), pop, 1.9);""",
    lambda d: H(d, 2.6), {"default": {}},
    {"i": ["concept", "intro"], "t": "趣味", "s": "body", "w": "介绍一个 Bot / 员工 / 角色：BotOffice 工牌落下来（部门、职责、工号、工时、等级）", "x": "这位是我的选题编辑，每天早上交 3 个选题。"})

# ---------------------------------------------------------------- 8 流程图
lay("bo-flow", "BotOffice 流水线", "BotOffice 样片 8：3–5 张步骤卡依次弹出，虚线画出来，红色小球沿线跑过每一步，底部总结标签",
    V(("title", "标题", "一条视频的流水线"),
      ("steps", "步骤 JSON：[{title, desc?, color?}]（3–5 步）", [{"title": "选题", "desc": "对标库挑一条"}, {"title": "文案", "desc": "导演稿 + 口播"}, {"title": "剪辑", "desc": "自动出剪映草稿"}, {"title": "发布", "desc": "标题 / 封面 / 话题"}]),
      ("summary", "底部总结（可空）", "选题 → 文案 → 剪辑 → 发布，一个群接力"), ("hold", "停几秒", "1.5")),
    "", """
    const st = P(K.V.steps).slice(0, 5), m = st.length, cw = m === 5 ? 280 : 300, gap = (1600 - m * cw) / Math.max(1, m - 1) + cw, x0 = 160;
    const cx = i => x0 + i * gap + cw / 2;
    ST.innerHTML = H2('t', K.V.title) + `<svg class="ab" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080"><path id="fl" d="M${cx(0)} 790 H ${cx(m - 1)}" fill="none" stroke="currentColor" stroke-width="8" stroke-dasharray="18 14"/></svg>`
      + st.map((s, i) => `<div class="ab" style="left:${cx(i) - 4}px;top:700px;width:8px;height:90px;background:var(--k)"></div><div class="ab box sp" style="left:${x0 + i * gap}px;top:420px;width:${cw}px;height:280px;border-radius:24px;background:${col(s.color, i)};padding:28px;text-align:center"><div class="mono" style="font-weight:700;font-size:40px">0${i + 1}</div><div style="font-weight:900;font-size:60px;line-height:1.3">${esc(s.title)}</div><div style="font-weight:700;font-size:28px;line-height:1.4">${esc(s.desc || '')}</div></div>`).join('')
      + `<div class="ab" id="tok" style="left:${cx(0) - 32}px;top:758px;width:64px;height:64px;border:5px solid var(--k);border-radius:50%;background:#E63946;box-shadow:5px 5px 0 var(--k)"></div>`
      + (K.V.summary ? `<div class="ab" id="n" style="left:0;right:0;top:900px;text-align:center"><span class="chip" style="font-size:38px;background:#FFD84D">${esc(K.V.summary)}</span></div>` : '');
    tl.from($('#t'), slideL, .05);
    tl.from($$('.sp'), { ...pop, stagger: .3 }, .4);
    const run = .5 + m * .45;
    tl.fromTo($('#fl'), { strokeDashoffset: 1400 }, { strokeDashoffset: 0, duration: run, ease: 'none' }, .3);
    tl.to($('#tok'), { x: cx(m - 1) - cx(0), duration: run, ease: 'power1.inOut' }, .4 + m * .3);
    tl.to($$('.sp'), { y: -16, duration: .15, yoyo: true, repeat: 1, stagger: run / m }, .5 + m * .3);
    if ($('#n')) tl.from($('#n'), pop, .5 + m * .3 + run);""",
    lambda d: H(d, 1.2 + n(d, "steps") * 0.75 + 0.6), {"default": {}},
    {"i": ["steps"], "t": "清爽", "s": "body", "w": "一条流程 / 流水线的几步：步骤卡 + 虚线 + 小球跑过每一步（3–5 步）", "x": "从选题到发布，一共四步。"})

# ---------------------------------------------------------------- 9 前后对比
lay("bo-compare", "BotOffice 前后对比", "BotOffice 样片 9：两张卡从左右滑进，中间 VS 转着弹出，进度条依次长出来",
    V(("title", "标题", "用之前 vs 用之后"), ("left", "左卡标签", "之前"), ("right", "右卡标签", "之后"),
      ("rows", "对比行 JSON：[{label, a, b, pa, pb}]，a/b 显示的值，pa/pb 条长 0–100（2–4 行）", [{"label": "写一条文案", "a": "6h", "b": "1h", "pa": 75, "pb": 12}, {"label": "剪一条视频", "a": "8h", "b": "2h", "pa": 100, "pb": 25}, {"label": "每周更新", "a": "1 条", "b": "4 条", "pa": 15, "pb": 60}]),
      ("hold", "停几秒", "1.5")),
    "", """
    const rows = P(K.V.rows).slice(0, 4);
    const bars = (side) => rows.map(r => `<div><div style="display:flex;justify-content:space-between;font-weight:700;font-size:34px"><span>${esc(r.label)}</span><span class="mono">${esc(side ? r.b : r.a)}</span></div><div style="height:44px;border:5px solid var(--k);border-radius:12px;margin-top:10px;background:#fff;overflow:hidden"><i class="bb" data-w="${Math.max(0, Math.min(100, +(side ? r.pb : r.pa) || 0))}" style="display:block;height:100%;width:0;background:${side ? '#2FA884' : '#E9E4D8'};border-right:5px solid var(--k)"></i></div></div>`).join('');
    ST.innerHTML = H2('t', K.V.title)
      + `<div class="ab box" id="a" style="left:150px;top:240px;width:720px;height:660px;border-radius:26px;padding:40px"><span class="chip" style="background:#E9E4D8">${esc(K.V.left)}</span><div style="margin-top:40px;display:grid;gap:30px">${bars(0)}</div></div>`
      + `<div class="ab box" id="b" style="left:1050px;top:240px;width:720px;height:660px;border-radius:26px;padding:40px"><span class="chip" style="background:#2FA884;color:#fff">${esc(K.V.right)}</span><div style="margin-top:40px;display:grid;gap:30px">${bars(1)}</div></div>`
      + `<div class="ab disp" id="vs" style="left:900px;top:510px;width:120px;height:120px;border:6px solid var(--k);border-radius:50%;background:#E63946;color:#fff;font-weight:900;font-size:52px;line-height:108px;text-align:center;box-shadow:8px 8px 0 var(--k)">VS</div>`;
    tl.from($('#t'), slideL, .05);
    tl.from($('#a'), { x: -200, opacity: 0, duration: .5, ease: 'back.out(1.5)' }, .3); tl.from($('#b'), { x: 200, opacity: 0, duration: .5, ease: 'back.out(1.5)' }, .45);
    tl.from($('#vs'), { scale: 0, rotation: -180, duration: .5, ease: 'back.out(2)' }, .9);
    tl.to($$('.bb'), { width: (i, e) => e.dataset.w + '%', duration: .7, stagger: .12, ease: 'power2.out' }, 1.2);""",
    lambda d: H(d, 2.0 + n(d, "rows") * 0.24), {"default": {}},
    {"i": ["compare", "data"], "t": "数据", "s": "body", "w": "用之前 / 用之后、旧方法 / 新方法的数字对比：两张卡 + VS + 进度条", "x": "以前写一条文案要 6 小时，现在 1 小时。"})

# ---------------------------------------------------------------- 10 清单打勾
lay("bo-checklist", "BotOffice 清单打勾", "BotOffice 样片 10：清单逐条弹入，绿色勾依次打上，最后一枚圆章拍下来",
    V(("title", "标题", "上线前 5 件事"), ("items", "清单 JSON：字符串数组（3–6 条）", ["封面大字不超过 12 个", "开头 3 秒说结果", "字幕全部校对", "置顶评论写好", "发布时间定在晚 8 点"]),
      ("stamp", "最后的圆章（可空，可用 \\n 换行）", "全部\\n搞定"), ("hold", "停几秒", "1.5")),
    "", """
    const it = P(K.V.items).slice(0, 6), m = it.length, rh = m > 5 ? 100 : 118;
    ST.innerHTML = H2('t', K.V.title) + `<div class="ab" style="left:150px;top:230px;width:1100px;display:grid;gap:${m > 5 ? 18 : 26}px">${it.map((s, i) => `<div class="box ci" style="display:flex;align-items:center;gap:30px;height:${rh}px;padding:0 34px;border-radius:20px"><span class="mono" style="font-weight:700;font-size:44px;width:70px">0${i + 1}</span><span style="flex:1;font-weight:900;font-size:50px;white-space:nowrap;overflow:hidden">${esc(s)}</span><span class="cc disp" style="width:70px;height:70px;border:5px solid var(--k);border-radius:14px;background:#2FA884;color:#fff;font-weight:900;font-size:52px;line-height:60px;text-align:center">✓</span></div>`).join('')}</div>`
      + (K.V.stamp ? `<div class="ab box" id="sp" style="left:1380px;top:430px;width:380px;height:380px;border-radius:50%;background:#FFD84D;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:900;font-size:76px;line-height:1.15;transform:rotate(-12deg)">${String(K.V.stamp).split(/\\\\n|\\n/).map(esc).join('<br>')}</div>` : '');
    tl.from($('#t'), slideL, .05);
    tl.from($$('.ci'), { x: -120, opacity: 0, stagger: .18, duration: .4, ease: 'back.out(2)' }, .3);
    tl.from($$('.cc'), { scale: 0, rotation: -90, stagger: .3, duration: .3, ease: 'back.out(3)' }, .5 + m * .18);
    if ($('#sp')) tl.from($('#sp'), { scale: 2.5, opacity: 0, rotation: 20, duration: .35, ease: 'power4.in' }, .7 + m * .48);""",
    lambda d: H(d, 1.4 + n(d, "items") * 0.48), {"default": {}},
    {"i": ["list", "steps"], "t": "清爽", "s": "body", "w": "清单 / 检查项逐条打勾，最后盖一个「全部搞定」圆章（3–6 条）", "x": "上线前检查这 5 件事。"})

# ---------------------------------------------------------------- 11 工具卡扇形
lay("bo-fan", "BotOffice 工具卡扇形", "BotOffice 样片 11：3–5 张工具卡叠成一摞升起，再扇形散开，最后一张跳出来",
    V(("title", "标题", "我常用的 4 个工具"),
      ("tools", "工具 JSON：[{name, desc, letter?, color?}]（3–5 个；最后一个会跳出来）", [{"name": "Claude", "desc": "写稿 · 拆解", "color": "pink"}, {"name": "剪映", "desc": "剪辑 · 字幕", "color": "yellow"}, {"name": "Obsidian", "desc": "笔记 · 素材", "color": "lilac"}, {"name": "BotOffice", "desc": "让它们一起干活", "color": "red"}]),
      ("hold", "停几秒", "1.5")),
    "", """
    const ts = P(K.V.tools).slice(0, 5), m = ts.length, sp = m === 5 ? 290 : m === 3 ? 400 : 330;
    ST.innerHTML = H2('t', K.V.title) + ts.map((t, i) => { const c = col(t.color, i), dk = c === '#E63946' || c === '#221C30'; return `<div class="ab box fn" data-x="${(i - (m - 1) / 2) * sp}" data-r="${(i - (m - 1) / 2) * 9}" style="left:760px;top:300px;width:400px;height:540px;border-radius:30px;padding:40px;transform-origin:50% 120%;z-index:${i}"><div class="disp" style="width:140px;height:140px;border:5px solid var(--k);border-radius:30px;background:${c};${dk ? 'color:#fff;' : ''}font-weight:900;font-size:80px;line-height:130px;text-align:center">${esc(t.letter || [...(t.name || '?')][0])}</div><div class="disp" style="font-weight:900;font-size:60px;margin-top:40px;white-space:nowrap">${esc(t.name)}</div><div style="font-weight:700;font-size:34px;margin-top:8px">${esc(t.desc || '')}</div></div>`; }).join('');
    tl.from($('#t'), slideL, .05);
    const fs = $$('.fn');
    tl.from(fs, { y: 300, opacity: 0, stagger: .1, duration: .45, ease: 'back.out(1.6)' }, .3);
    tl.to(fs, { x: (i, e) => +e.dataset.x, rotation: (i, e) => +e.dataset.r, duration: .7, stagger: .06, ease: 'back.out(1.4)' }, 1.1);
    tl.to(fs[fs.length - 1], { y: -50, duration: .3, ease: 'back.out(3)' }, 2.2);""",
    lambda d: H(d, 2.7), {"default": {}},
    {"i": ["list", "tools"], "t": "趣味", "s": "body", "w": "盘点几个工具 / 产品：卡片叠成一摞再扇形展开，最后一张（主推的）跳出来", "x": "我每天用的就这 4 个工具。"})

# ---------------------------------------------------------------- 12 手机通知
lay("bo-phone", "BotOffice 手机通知", "BotOffice 样片 12：手机升起，消息一条条落进通知栏，左边标题和说明",
    V(("title", "标题", "你不在的时候"), ("desc", "说明（可空，可用 \\n 换行）", "同事们一直在干活，\\n回来看一眼就知道进度"),
      ("items", "通知 JSON：[{name, text, time?, color?}]（2–5 条）", [{"name": "Codex", "text": "接口跑通，等你看一眼", "time": "02:14", "color": "mint"}, {"name": "Claude", "text": "选题写好 3 个", "time": "07:30", "color": "pink"}, {"name": "Grok", "text": "复查完了，2 处要改", "time": "08:05", "color": "sky"}, {"name": "小黑", "text": "草稿已推到剪映", "time": "08:40", "color": "yellow"}]),
      ("hold", "停几秒", "1.5")),
    "", """
    const it = P(K.V.items).slice(0, 5);
    ST.innerHTML = H2('t', K.V.title, 110, 70, 84) + (K.V.desc ? `<div class="ab" id="p" style="left:116px;top:200px;font-weight:700;font-size:42px;line-height:1.5;width:760px;color:var(--title-ink,var(--k))">${String(K.V.desc).split(/\\\\n|\\n/).map(esc).join('<br>')}</div>` : '')
      + `<div class="ab box" id="ph" style="left:1080px;top:110px;width:560px;height:900px;border-radius:64px;padding:40px 28px"><div style="margin:0 auto 30px;width:160px;height:32px;border-radius:20px;background:var(--k)"></div><div style="display:grid;gap:22px">${it.map((x, i) => `<div class="nt" style="border:4px solid var(--k);border-radius:22px;padding:18px 20px;background:#FBF8F2;box-shadow:5px 5px 0 var(--k);display:flex;gap:16px;align-items:center"><span class="mono" style="flex:none;width:64px;height:64px;border:4px solid var(--k);border-radius:16px;background:${col(x.color, i)};font-weight:900;font-size:30px;line-height:56px;text-align:center">${esc([...(x.name || '?')][0])}</span><span style="flex:1;min-width:0"><b style="font-weight:900;font-size:32px">${esc(x.name)}</b><span class="mono" style="float:right;font-size:24px">${esc(x.time || '')}</span><br><span style="font-size:28px">${esc(x.text)}</span></span></div>`).join('')}</div></div>`;
    tl.from($('#t'), slideL, .05); if ($('#p')) tl.from($('#p'), { y: 40, opacity: 0, duration: .4 }, .4);
    tl.from($('#ph'), { y: 300, opacity: 0, duration: .6, ease: 'back.out(1.3)' }, .3);
    tl.from($$('.nt'), { y: -80, opacity: 0, scale: .9, stagger: .45, duration: .4, ease: 'back.out(2)' }, 1);""",
    lambda d: H(d, 1.4 + n(d, "items") * 0.45), {"default": {}},
    {"i": ["demo"], "t": "趣味", "s": "body", "w": "人不在时后台进度 / 手机上收到通知：手机升起，通知一条条落下", "x": "早上醒来，手机上已经是同事们的进度。"})

# ---------------------------------------------------------------- 13 时间线
lay("bo-timeline", "BotOffice 时间线", "BotOffice 样片 13：时间轴从左画到右，节点弹出，卡片上下交错落位",
    V(("title", "标题", "跟着老板过一天"),
      ("events", "节点 JSON：[{time, text, color?}]（3–5 个）", [{"time": "09:00", "text": "大家坐好了", "color": "white"}, {"time": "11:00", "text": "招一位新同事", "color": "pink"}, {"time": "14:00", "text": "群里接力干活", "color": "sky"}, {"time": "17:00", "text": "看白板谁卡住", "color": "mint"}, {"time": "23:00", "text": "下班，办公室还亮", "color": "night"}]),
      ("hold", "停几秒", "1.5")),
    "", """
    const ev = P(K.V.events).slice(0, 5), m = ev.length, gap = 1560 / Math.max(1, m), x0 = 150 + (gap - 290) / 2;
    ST.innerHTML = H2('t', K.V.title) + `<div class="ab" id="ln" style="left:150px;top:520px;width:1560px;height:10px;background:var(--title-ink,var(--k));transform-origin:left center"></div>`
      + ev.map((e, i) => { const c = col(e.color, i), dk = c === '#221C30' || c === '#E63946'; return `<div class="ab tn" style="left:${x0 + i * gap}px;top:${i % 2 ? 580 : 250}px;width:290px"><div class="box" style="border-radius:20px;padding:20px 24px;background:${c};${dk ? 'color:#fff;' : ''}"><div class="mono" style="font-weight:700;font-size:44px">${esc(e.time)}</div><div style="font-weight:900;font-size:36px;line-height:1.3">${esc(e.text)}</div></div></div><div class="ab td" style="left:${x0 + i * gap + 120}px;top:500px;width:50px;height:50px;border:6px solid var(--k);border-radius:50%;background:#E63946;box-sizing:border-box"></div>`; }).join('');
    tl.from($('#t'), slideL, .05);
    tl.from($('#ln'), { scaleX: 0, duration: 1.2, ease: 'power2.inOut' }, .3);
    tl.from($$('.td'), { scale: 0, stagger: .25, duration: .3, ease: 'back.out(3)' }, .5);
    tl.from($$('.tn'), { y: i => i % 2 ? 80 : -80, opacity: 0, stagger: .25, duration: .45, ease: 'back.out(2)' }, .6);""",
    lambda d: H(d, 1.2 + n(d, "events") * 0.25), {"default": {}},
    {"i": ["timeline"], "t": "清爽", "s": "body", "w": "一天 / 一段时间里的几个节点：时间轴画出来，卡片上下交错（3–5 个）", "x": "跟着我过一天：早上九点，大家已经坐好了。"})

# ---------------------------------------------------------------- 14 循环图
lay("bo-cycle", "BotOffice 循环图", "BotOffice 样片 14：虚线环转动，中间红色圆心，四周 3–4 个胶囊依次弹出",
    V(("title", "标题", "越用越顺手"), ("desc", "说明（可空，可用 \\n 换行）", "每次复盘都写进它的记忆，\\n下次少说一遍"), ("center", "圆心文字（≤3 字）", "记忆"),
      ("items", "环上节点：字符串数组（3–4 个，按顺时针）", ["做", "复盘", "写进记忆", "下次更快"]), ("hold", "停几秒", "1.5")),
    "", """
    const it = P(K.V.items).slice(0, 4), m = it.length, R = 300, cx = 1370, cy = 560, bg = ['#FFD84D', '#A8E6C4', '#A9DCF5', '#F6A9DC'];
    ST.innerHTML = H2('t', K.V.title, 110, 70, 84) + (K.V.desc ? `<div class="ab" id="p" style="left:116px;top:200px;font-weight:700;font-size:40px;line-height:1.6;width:700px;color:var(--title-ink,var(--k))">${String(K.V.desc).split(/\\\\n|\\n/).map(esc).join('<br>')}</div>` : '')
      + `<svg class="ab" id="ring" style="left:${cx - 410}px;top:${cy - 410}px;overflow:visible;color:var(--title-ink,var(--k))" width="820" height="820" viewBox="0 0 820 820"><circle cx="410" cy="410" r="${R}" fill="none" stroke="currentColor" stroke-width="8" stroke-dasharray="30 22"/><path d="M700 380 l22 40 l-44 0 z" fill="currentColor"/><path d="M120 440 l-22 -40 l44 0 z" fill="currentColor"/></svg>`
      + it.map((t, i) => { const a = i * 360 / m - 90, x = cx + R * Math.cos(a * Math.PI / 180), y = cy + R * Math.sin(a * Math.PI / 180); return `<div class="ab box cy" style="left:${x - 140}px;top:${y - 60}px;width:280px;height:120px;border-radius:999px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:44px;white-space:nowrap;background:${bg[i % 4]}">${esc(t)}</div>`; }).join('')
      + `<div class="ab" id="c" style="left:${cx - 100}px;top:${cy - 100}px;width:200px;height:200px;border:6px solid var(--k);border-radius:50%;background:#E63946;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:46px;box-shadow:10px 10px 0 var(--k);box-sizing:border-box">${esc(K.V.center)}</div>`;
    tl.from($('#t'), slideL, .05); if ($('#p')) tl.from($('#p'), { y: 40, opacity: 0, duration: .4 }, .4);
    tl.from($('#ring'), { scale: .6, opacity: 0, transformOrigin: '50% 50%', duration: .5, ease: 'back.out(1.6)' }, .3);
    tl.to($('#ring'), { rotation: 90, transformOrigin: '50% 50%', duration: 2.6 + HOLD, ease: 'none' }, .6);
    tl.from($('#c'), pop, .7); tl.from($$('.cy'), { ...pop, stagger: .3 }, 1);""",
    lambda d: H(d, 1.6 + n(d, "items") * 0.3), {"default": {}},
    {"i": ["concept"], "t": "清爽", "s": "body", "w": "一个会循环 / 越转越好的过程：虚线环转动 + 圆心 + 3–4 个节点", "x": "做完复盘，写进记忆，下次就更快。"})

# ---------------------------------------------------------------- 15 金句卡
lay("bo-quote", "BotOffice 金句卡", "BotOffice 样片 15：白色引语卡倾斜落下，关键词被黄色荧光笔划出来，角落标签斜着弹出",
    V(("quote", "金句（≤16 字）", "你不是一个人在创业"), ("mark", "要划荧光笔的词（必须是金句里的一段）", "创业"), ("by", "署名 / 补一句（可空）", "—— 有一盏灯，一直为你亮着"),
      ("tag", "角落标签（可空）", "今日金句"), ("hold", "停几秒", "2.0")),
    "", """
    const q = String(K.V.quote || ''), mk = String(K.V.mark || ''), at = mk ? q.indexOf(mk) : -1;
    const qh = at >= 0 ? esc(q.slice(0, at)) + `<span id="hl" style="background:linear-gradient(#FFD84D,#FFD84D) no-repeat 0 85%/0% 40%">${esc(mk)}</span>` + esc(q.slice(at + mk.length)) : esc(q);
    const fs = q.length > 12 ? 76 : 92;
    ST.innerHTML = `<div class="ab box" id="q" style="left:260px;top:220px;width:1400px;height:600px;border-radius:30px;padding:70px 90px;box-shadow:18px 18px 0 var(--k)"><div class="disp" style="font-weight:900;font-size:180px;line-height:.7;color:#E63946">“</div><div style="font-weight:900;font-size:${fs}px;line-height:1.3;margin-top:20px">${qh}</div>${K.V.by ? `<div style="font-weight:700;font-size:40px;margin-top:40px;color:#4a443b">${esc(K.V.by)}</div>` : ''}</div>`
      + (K.V.tag ? `<div class="ab" id="k" style="left:1500px;top:150px"><span class="chip" style="background:#FFD84D;font-size:38px;transform:rotate(8deg);display:inline-block">${esc(K.V.tag)}</span></div>` : '');
    tl.from($('#q'), { y: 120, rotation: -4, opacity: 0, duration: .55, ease: 'back.out(1.6)' }, .05);
    if ($('#hl')) tl.to($('#hl'), { backgroundSize: '100% 40%', duration: .6, ease: 'power2.out' }, 1);
    if ($('#k')) tl.from($('#k'), { ...pop, rotation: 30 }, 1.5);
    tl.to($('#q'), { rotation: -1.5, duration: .4, yoyo: true, repeat: 1, ease: 'sine.inOut' }, 2.2);""",
    lambda d: H(d, 2.2), {"default": {}},
    {"i": ["quote", "emphasis"], "t": "趣味", "s": "body", "w": "金句 / 观点收束：白色引语卡落下，关键词划荧光笔；配 botoffice-pink 或纸色底", "x": "说到底，你不是一个人在创业。"})

# ---------------------------------------------------------------- 16 片尾
lay("bo-outro", "BotOffice 片尾", "BotOffice 样片 16：机器人落下（樱桃红投影），标语弹出（后半句换色），下期见胶囊，最后眨眼；推荐配 botoffice-night",
    V(("line", "标语前半句", "人下班了，"), ("line2", "标语后半句（换色，可空）", "办公室还亮着"), ("sub", "胶囊（可空）", "下期见 · 你的账号名"), ("hold", "停几秒", "1.5")),
    "", """
    ST.innerHTML = cube(850, 240, 1, '#E63946', '#E63946')
      + `<div class="ab disp" id="t" style="left:0;right:0;top:560px;text-align:center;font-weight:900;font-size:110px;line-height:1.1;color:var(--title-ink,var(--k))">${esc(K.V.line)}${K.V.line2 ? `<span style="color:#F6A9DC;-webkit-text-stroke:0">${esc(K.V.line2)}</span>` : ''}</div>`
      + (K.V.sub ? `<div class="ab" id="u" style="left:0;right:0;top:760px;text-align:center"><span class="chip" style="background:#FFD84D;font-size:40px">${esc(K.V.sub)}</span></div>` : '');
    tl.from($('.cube'), { y: -500, opacity: 0, ease: 'bounce.out', duration: .9 }, .1);
    tl.from($('#t'), { y: 60, opacity: 0, duration: .5, ease: 'back.out(1.6)' }, .8);
    if ($('#u')) tl.from($('#u'), pop, 1.3);
    tl.to($$('.cube .e'), { scaleY: .1, duration: .08, yoyo: true, repeat: 1 }, 2.2);""",
    lambda d: H(d, 2.4), {"default": {}, "paper": {"line": "这期就到这，", "line2": "我们下期见", "sub": "关注 · 你的账号名"}},
    {"i": ["outro"], "t": "趣味", "s": "end", "w": "收尾 / 下期见：方块机器人 + 一句标语 + 账号胶囊；配 botoffice-night 是夜景版", "x": "人下班了，办公室还亮着，我们下期见。"})


def main():
    for name, d in L.items():
        p = T / name; (p / "examples").mkdir(parents=True, exist_ok=True)
        html = HEAD.replace("__VARS__", d["vars"]).replace("__CSS__", d["css"]).replace("__JS__", d["js"])
        (p / "template.html").write_text(html, encoding="utf-8")
        for ex, data in d["examples"].items():
            (p / "examples" / f"{ex}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("写好", len(L), "个版式：", "、".join(f"{k}（{v['label']}）" for k, v in L.items()))


if __name__ == "__main__":
    main()
