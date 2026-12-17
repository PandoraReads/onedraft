#!/usr/bin/env python3
"""对标拆解 → 一页完整的拆解报告 report.html（12-09）。

报告结构（有数据的才显示，老档案没有的新字段会自动退回到老字段）：
  导语（一句话结论 + 定性） · 四个关键数字
  1 基础盘（画幅 / 硬切 / 口播量 / 字幕 / 互动结构，每项带解读）
  2 视觉形态（全程复用的视觉元素 + 截图）
  3 开头逐句（时间 / 原话 / 在干什么）+ 钩子公式
  4 结构骨架（时长占比条 + 段落表：讲了什么 / 交付物）+ 结构判断
  5 文案（固定句式 / 口语分寸 / 主动说缺点）
  6 转化设计（封面 / 标题 / 正文 / CTA / 标签 + 缺什么）
  7 短板 · 8 对照 · 9 可复刻清单 · 10 同款脚本模板 · 11 对标检测 · 12 完整逐句稿

数据：breakdown.json（含 SCHEMA.md 第 1b 节的深度字段）、meta.json、stats.json、shots.json、transcript.json、fit.json。
用法：python3 motion/tools/breakdown_report.py            （全部）
      python3 motion/tools/breakdown_report.py <拆解编号>      （一条）
breakdown_readme.py 每次运行也会顺带重新生成全部报告。
"""
import html, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "workbench"))   # 目录解析都在 workbench/od_paths.py
import od_paths as OP
ROOT = OP.DATA_ROOT
BD = OP.BREAKDOWN
ROLE = {"series_open": "系列开场", "recap": "回顾", "hook": "钩子", "pain": "痛点", "point": "要点", "bonus": "加餐", "summary": "总结",
        "cta": "引导", "outro": "片尾", "intro": "开场", "case": "案例", "proof": "证据", "concept": "概念", "demo": "演示", "pitfall": "避坑"}
E = lambda x: html.escape(str(x if x is not None else ""))


# 12-09：报告右上角的导出按钮（HTML 带图打包 / PNG 长图 / PDF 走打印）。iframe 里也能被工作台调用：window.odExport('png')
EXPORT_UI = """<div class="odx"><button onclick="odExport('html')">导出 HTML</button><button onclick="odExport('png')">导出 PNG</button><button onclick="odExport('pdf')">导出 PDF</button></div>
<style>.odx{position:fixed;top:14px;right:14px;z-index:99;display:flex;gap:6px}.odx button{height:32px;padding:0 12px;border:1px solid var(--line);border-radius:8px;background:#fff;font-size:13px;font-weight:600;font-family:inherit;color:var(--ink);cursor:pointer;box-shadow:var(--shadow)}.odx button:hover{border-color:var(--green);color:var(--green)}.odx button:disabled{opacity:.5}@media print{.odx{display:none!important}body{background:#fff}.card,.bcover{box-shadow:none;break-inside:avoid}.bcover{position:static}}</style>
<script>
const odName = () => (document.title.replace(/^拆解报告 · /, '').replace(/[\\\\/:*?"<>|#&'\\s]+/g, '_').slice(0, 60) || 'report') + '-拆解报告';
const odSave = (blob, ext) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = odName() + '.' + ext; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000); };
const odData = async (src) => { const b = await (await fetch(src)).blob(); return await new Promise((r) => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); }); };
async function odExport(kind) {
  const bar = document.querySelector('.odx'); const btns = [...bar.querySelectorAll('button')]; btns.forEach((b) => b.disabled = true);
  try {
    if (kind === 'pdf') { document.querySelectorAll('details').forEach((d) => d.open = true); window.print(); return; }
    if (kind === 'html') {
      const doc = document.documentElement.cloneNode(true); doc.querySelector('.odx')?.remove(); doc.querySelectorAll('script').forEach((s) => s.remove());
      for (const im of doc.querySelectorAll('img')) { try { im.src = await odData(new URL(im.getAttribute('src'), location.href).href); } catch (e) {} }
      doc.querySelectorAll('a[href]').forEach((a) => { if (!/^https?:|^#/.test(a.getAttribute('href'))) a.removeAttribute('href'); });
      odSave(new Blob(['<!DOCTYPE html>' + doc.outerHTML], { type: 'text/html' }), 'html'); return;
    }
    if (kind === 'png') {
      if (!window.html2canvas) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js'; s.onload = ok; s.onerror = () => no(new Error('长图组件加载失败（要联网）')); document.head.appendChild(s); });
      bar.style.display = 'none'; document.querySelectorAll('details').forEach((d) => d.open = true);
      const c = await html2canvas(document.querySelector('.wrap'), { scale: 2, useCORS: true, backgroundColor: getComputedStyle(document.body).backgroundColor || '#fff' });
      bar.style.display = ''; c.toBlob((b) => odSave(b, 'png'), 'image/png');
    }
  } catch (e) { alert('导出失败：' + e.message); }
  finally { btns.forEach((b) => b.disabled = false); bar.style.display = ''; }
}
</script>"""

def load(p, d=None):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d


def rich(x):
    """允许在 breakdown.json 里用 **加粗** 和 ==高亮== 标重点。"""
    s = E(T(x))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"==(.+?)==", r"<em>\1</em>", s)


def T(x):
    """字段可能是字符串、列表或字典，统一成一段文字。"""
    if x is None: return ""
    if isinstance(x, list): return "；".join(T(i) for i in x if i)
    if isinstance(x, dict): return "；".join(f"{k}：{T(v)}" for k, v in x.items() if v)
    return str(x)


def mmss(s):
    s = float(s or 0); return f"{int(s // 60):02d}:{int(s % 60):02d}"


def num(s):
    if s is None: return 0
    if isinstance(s, (int, float)): return int(s)
    m = re.match(r"\s*([\d.,]+)\s*(万|w|W)?", str(s))
    if not m: return 0
    v = float(m.group(1).replace(",", ""))
    return int(v * 10000) if m.group(2) else int(v)


def interactions(b, m):
    st = b.get("stats") or {}
    if isinstance(st.get("likes"), int):
        return {"赞": st.get("likes") or 0, "藏": st.get("saves") or 0, "评": st.get("comments") or 0, "转": st.get("shares") or 0}
    s = str((b.get("source") or {}).get("likes") or m.get("likes") or "")
    out = {}
    for k, w in (("赞", "点赞"), ("藏", "收藏"), ("评", "评论"), ("转", "分享")):
        g = re.search(w + r"\s*([\d.,]+万?)", s)
        if g: out[k] = num(g.group(1))
    return out


def metrics(d, b, m):
    """能自动算的都算：时长、画幅、硬切、口播量、语速、字幕段、互动比。"""
    st = load(d / "stats.json", {}) or {}; shots = load(d / "shots.json", []) or []
    tr = (load(d / "transcript.json", {}) or {}).get("segments") or []
    dur = float(m.get("duration") or (b.get("source") or {}).get("duration") or 0)
    chars = st.get("chars") or sum(len(re.sub(r"\s", "", s.get("text", ""))) for s in tr)
    cuts = [round(float(s["start"]), 1) for s in shots[1:]] if isinstance(shots, list) else []
    ia = interactions(b, m); lk = ia.get("赞") or 0
    w, h = m.get("width"), m.get("height")
    asp = ""
    if w and h: asp = "竖屏" if h > w else "横屏" if w > h else "方形"
    return {"dur": dur, "w": w, "h": h, "fps": m.get("fps"), "asp": asp, "cuts": cuts, "chars": chars,
            "wpm": round(chars / dur * 60) if dur and chars else None, "segs": len(tr),
            "seg_avg": round(sum(s["end"] - s["start"] for s in tr) / len(tr), 1) if tr else None,
            "ia": ia, "ratio": {k: round(v / lk, 2) for k, v in ia.items() if k != "赞" and lk} if lk else {}}


CSS = """
:root{--cream:#FAF7F0;--card:#fff;--ink:#23302A;--ink2:#5F6F66;--green:#3F6B52;--mint:#CFE8D8;--mint2:#EAF5EE;--coral:#DE7B5F;--line:#E8E2D6;
 --shadow:0 2px 0 rgba(35,48,42,.04),0 8px 24px -12px rgba(35,48,42,.14)}
*{box-sizing:border-box}body{margin:0;background:var(--cream);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.75;-webkit-font-smoothing:antialiased}
.wrap{max-width:920px;margin:0 auto;padding:40px 22px 72px}.eyebrow{font-size:12px;letter-spacing:.14em;color:var(--green);font-weight:700}
h1{font-size:30px;line-height:1.35;margin:10px 0 6px}.meta{font-size:13px;color:var(--ink2);margin-bottom:22px}.meta b{color:var(--ink);font-weight:600}
.meta a{color:var(--green)}.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px 26px;box-shadow:var(--shadow);margin:16px 0}
.lead{background:linear-gradient(180deg,#FFFDF8,#F4FAF6);border-color:#DDEBE1}.lead p{font-size:17px;line-height:1.8;margin:6px 0}
em{font-style:normal;background:linear-gradient(180deg,transparent 62%,var(--mint) 62%);padding:0 2px;font-weight:600}
h2{font-size:19px;margin:34px 0 4px;display:flex;align-items:center;gap:9px}h2 .num{display:inline-flex;width:26px;height:26px;border-radius:8px;background:var(--green);color:#fff;font-size:12px;align-items:center;justify-content:center;font-weight:700;flex:none}
h3{font-size:15px;margin:20px 0 6px;color:var(--green)}p{margin:8px 0}.sub{color:var(--ink2);font-size:14px}ul,ol{margin:8px 0;padding-left:22px}li{margin:5px 0}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0 4px}.stat{background:var(--mint2);border-radius:14px;padding:12px 14px}
.stat .n{font-size:22px;font-weight:700;line-height:1.2}.stat .l{font-size:12px;color:var(--ink2);margin-top:2px}.stat.hl{background:#FFF0EA}.stat.hl .n{color:var(--coral)}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:12px 0}th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;color:var(--ink2);font-weight:600;background:#FBF9F4}td.t{white-space:nowrap;color:var(--green);font-weight:600;font-variant-numeric:tabular-nums}
.formula{background:var(--mint2);border-radius:14px;padding:12px 16px;margin:12px 0;font-weight:600}.formula .lab{font-size:12px;color:var(--green);display:block;margin-bottom:2px}
.bar{display:flex;height:30px;border-radius:10px;overflow:hidden;margin:12px 0 6px}.bar span{display:flex;align-items:center;justify-content:center;font-size:11px;color:#fff;white-space:nowrap;overflow:hidden;padding:0 4px}
.legend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px;color:var(--ink2)}.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:4px;vertical-align:-1px}
.hbar{display:grid;grid-template-columns:56px 1fr 120px;gap:10px;align-items:center;font-size:13px;margin:6px 0}.hbar .tr{height:12px;background:var(--mint2);border-radius:6px;overflow:hidden}.hbar .tr i{display:block;height:100%;background:var(--green)}
.imgs{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin:12px 0}.imgs figure{margin:0}.imgs img{width:100%;border-radius:12px;border:1px solid var(--line);display:block}
.imgs figcaption{font-size:12px;color:var(--ink2);margin-top:4px}.cover{float:right;width:150px;margin:0 0 10px 18px;border-radius:12px;border:1px solid var(--line)}
.note{background:#FFF8EE;border:1px solid #F2DFC2;border-radius:14px;padding:12px 16px;margin:12px 0}.note b.h{display:block;margin-bottom:4px}
.warn{background:#FFF0EA;border-color:#F5CDBE}pre{white-space:pre-wrap;background:#F6F3EC;border-radius:14px;padding:14px 16px;font-size:13px;line-height:1.7;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
details summary{cursor:pointer;color:var(--green);font-weight:600}.tag{display:inline-block;font-size:12px;padding:2px 8px;border-radius:6px;background:var(--mint2);color:var(--green);margin:2px 4px 2px 0;font-weight:600}
.v3{background:#E3F4EA;color:#1E6B43}.v2{background:#E6EEFB;color:#244C9A}.v1{background:#FFF3C4;color:#6B5200}.v0{background:#FDE7E3;color:#9A2A1A}
.basegrid{display:grid;grid-template-columns:220px 1fr;gap:18px;align-items:stretch;margin:16px 0}.basegrid>.card{margin:0;min-width:0;min-height:250px}.bcover{margin:0;position:relative;border-radius:20px;overflow:hidden;border:1px solid var(--line);box-shadow:var(--shadow);background:#111;min-height:250px}.bcover a{position:absolute;inset:0}.bcover img{width:100%;height:100%;object-fit:cover;object-position:top;display:block}.bcover figcaption{position:absolute;left:10px;bottom:10px;font-size:12px;font-weight:700;color:#fff;background:rgba(0,0,0,.5);padding:3px 9px;border-radius:999px;pointer-events:none}@media(max-width:700px){.basegrid{grid-template-columns:1fr}.bcover{max-width:260px;aspect-ratio:3/4;min-height:0}}.foot{margin-top:40px;font-size:12px;color:var(--ink2);text-align:center}@media(max-width:700px){.stats{grid-template-columns:repeat(2,1fr)}.imgs{grid-template-columns:1fr}.cover{float:none;width:100%;margin:0 0 10px}}
"""
COLORS = ["#3F6B52", "#5B8A6F", "#DE7B5F", "#C9A227", "#6E8FB5", "#8F6BB5", "#B56B8F", "#7A8F5B", "#B5886B"]


def table(head, rows):
    return "<table><tr>" + "".join(f"<th>{E(h)}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(c if isinstance(c, str) and c.startswith("<td") else f"<td>{rich(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>"


def build(bid):
    d = BD / bid; b = load(d / "breakdown.json")
    if not b: return None
    m = load(d / "meta.json", {}) or {}; fit = load(d / "fit.json"); src = b.get("source") or {}
    M = metrics(d, b, m); imported = b.get("kind") == "imported"
    title = (b.get("title") or {}).get("text") or m.get("title_original") or src.get("title") or m.get("title") or bid
    cover = m.get("cover") or m.get("cover_original") or "cover.jpg"
    sec, n = [], [0]

    def H(t):
        n[0] += 1; return f'<h2><span class="num">{n[0]}</span>{E(t)}</h2>'

    # ---------- 头部 + 导语 + 四个数字
    head = f'<div class="eyebrow">{E(src.get("platform") or m.get("platform") or "")}视频拆解 · {E((b.get("topic_type") or "").split("（")[0])}</div>'
    head += f"<h1>《{E(title)}》</h1>"
    bits = [f'作者 <b>{E(src.get("creator") or m.get("creator") or "")}</b>']
    if m.get("published") or src.get("published"): bits.append(f'发布 {E(m.get("published") or src.get("published"))}')
    if M["dur"]: bits.append(f'时长 {int(M["dur"] // 60)} 分 {int(M["dur"] % 60)} 秒')
    if src.get("url") or m.get("url"): bits.append(f'<a href="{E(src.get("url") or m.get("url"))}" target="_blank">原作品</a>')
    bits.append(f"档案 {E(bid)}")
    head += f'<div class="meta">{" · ".join(bits)}' + (f'<br>标签 {E(b.get("caption"))}' if b.get("caption") else "") + "</div>"
    v = b.get("verdict") or {}
    lead = [x for x in (v.get("headline"), v.get("nature")) if x]
    if not lead:
        tk = [t for t in (b.get("takeaways") or []) if t]
        lead = tk[:1] or ([src.get("note")] if imported and src.get("note") else [])
    if lead: head += '<div class="card lead">' + "".join(f"<p>{rich(x)}</p>" for x in lead) + "</div>"
    ia, ra = M["ia"], M["ratio"]
    st = []
    if M["dur"]: st.append((mmss(M["dur"]), f'时长（{int(M["dur"])} 秒）', False))
    if M["w"]: st.append((f'{M["w"]}×{M["h"]}', f'{M["asp"]}' + (f' · {int(M["fps"])}fps' if M["fps"] else ""), False))
    if M["wpm"]: st.append((str(M["wpm"]), "字 / 分钟", False))
    if "藏" in ra: st.append((f'{ra["藏"]}', "藏赞比", True))
    elif ia.get("赞"): st.append((f'{ia["赞"]:,}', "点赞", True))
    if st: head += '<div class="stats">' + "".join(f'<div class="stat{" hl" if hl else ""}"><div class="n">{E(a)}</div><div class="l">{E(l)}</div></div>' for a, l, hl in st) + "</div>"
    sec.append(head)

    # ---------- 1 基础盘
    mn = b.get("metrics_notes") or {}
    rows = []
    if M["w"]: rows.append(["画幅", f'{M["w"]}×{M["h"]} {M["asp"]}', mn.get("aspect", "")])
    if M["cuts"]:
        avg = round(M["dur"] / (len(M["cuts"]) + 1)) if M["dur"] else ""
        rows.append(["硬切换镜", f'{len(M["cuts"])} 处', " / ".join(str(c) for c in M["cuts"][:16]) + (" …" if len(M["cuts"]) > 16 else "") + (f" —— 平均 {avg} 秒一镜" if avg else "") + (f"。{mn['cuts']}" if mn.get("cuts") else "")])
    if M["chars"]: rows.append(["口播总量", f'{M["chars"]:,} 字', (f'{M["wpm"]} 字/分钟' if M["wpm"] else "") + (f"；{mn['speech']}" if mn.get("speech") else "")])
    if M["segs"]: rows.append(["字幕 / 语句", f'{M["segs"]} 段' + (f' / 平均 {M["seg_avg"]} 秒' if M["seg_avg"] else ""), mn.get("captions", "")])
    if ia: rows.append(["互动", " · ".join(f"{k} {v:,}" for k, v in ia.items()), mn.get("interaction", "") or (src.get("likes") or m.get("likes") or "")])
    has_cov = (d / cover).exists()
    if rows or has_cov:   # 12-09：基础盘左边放封面图
        if not rows: rows = [[k, v, ""] for k, v in (("数据", src.get("likes") or m.get("likes") or ""), ("发布", src.get("published") or m.get("published") or ""), ("平台", src.get("platform") or m.get("platform") or "")) if v]
        s = H("基础盘") + '<div class="basegrid">' + (f'<figure class="bcover"><a href="{E(cover)}" target="_blank"><img src="{E(cover)}" alt="封面"></a><figcaption>原封面</figcaption></figure>' if has_cov else "") + '<div class="card">' + (table(["项目", "数值", "说明"], rows) if rows else "")
        if ra:
            mx = max(list(ra.values()) + [1])
            s += '<h3>互动结构（相对点赞量）</h3>' + "".join(f'<div class="hbar"><span>{"收藏" if k == "藏" else "转发" if k == "转" else "评论"}</span><div class="tr"><i style="width:{min(100, v / mx * 100):.0f}%"></i></div><span>{ia.get(k, 0):,} · {v}×</span></div>' for k, v in ra.items())
            if mn.get("interaction_read"): s += f"<p>{rich(mn['interaction_read'])}</p>"
        sec.append(s + "</div></div>")

    # ---------- 2 视觉形态
    vs = b.get("visual_system") or []
    imgs = [(f, "开头逐帧") for f in ["opening_sheet.png"] if (d / f).exists()] + [(p.name, p.stem.replace("motion_", "动效：")) for p in sorted(d.glob("motion_*.png"))]
    ps = b.get("packaging_style") or {}
    if vs or imgs or ps:
        s = H("视觉形态" + (f"：{b['visual_title']}" if b.get("visual_title") else "")) + '<div class="card">'
        if vs: s += "<p><b>全程复用的视觉元素：</b></p><ul>" + "".join(f"<li><b>{E(x.get('name'))}</b>：{rich(x.get('desc', ''))}</li>" for x in vs) + "</ul>"
        elif ps: s += "<ul>" + "".join(f"<li><b>{E(k)}</b>：{rich(v)}</li>" for k, v in ps.items() if v) + "</ul>"
        for nt in b.get("visual_notes") or []: s += f'<div class="note"><b class="h">{E(nt.get("title", ""))}</b>{rich(nt.get("text", ""))}</div>'
        if imgs: s += '<div class="imgs" style="clear:both">' + "".join(f'<figure><img src="{E(f)}" loading="lazy"><figcaption>{E(c)}</figcaption></figure>' for f, c in imgs) + "</div>"
        mo = b.get("motion") or []
        if mo: s += "<h3>代表动效</h3>" + table(["动效", "位置", "怎么做", "用在"], [[x.get("name", ""), x.get("where", ""), x.get("how", ""), x.get("apply_to", "")] for x in mo])
        sec.append(s + "</div>")

    # ---------- 3 开头
    o = b.get("opening") or {}
    if o:
        lab = o.get("title") or ("开头（正文前几句）" if imported else "开头")
        s = H(lab) + '<div class="card">'
        if o.get("lines"):
            s += table(["时间", "原话", "在干什么"], [[f'<td class="t">{E(x.get("t", ""))}</td>', f'「{x.get("text", "")}」', x.get("does", "")] for x in o["lines"]])
        else:
            if o.get("first_3s"): s += f'<p><b>前 3 秒</b>：「{rich(o["first_3s"])}」</p>'
            if o.get("first_8s") and o.get("first_8s") != o.get("first_3s"): s += f'<p><b>前 8 秒</b>：「{rich(o["first_8s"])}」</p>'
            for k, l in (("technique", "手法"), ("visual", "画面"), ("retention_device", "留人钩子"), ("why", "为什么有效")):
                if o.get(k): s += f"<p><b>{l}</b>：{rich(o[k])}</p>"
        if o.get("formula"): s += f'<div class="formula"><span class="lab">钩子公式</span>{rich(o["formula"])}</div>'
        if o.get("corrections"): s += f'<p class="sub">{rich(o["corrections"])}</p>'
        for nt in o.get("notes") or []: s += f"<p>{rich(nt)}</p>"
        sec.append(s + "</div>")

    # ---------- 4 结构骨架
    stc = b.get("structure") or []
    if stc:
        tot = max(float(stc[-1].get("end") or 0), 1)
        s = H("结构骨架" + (f"：{b['structure_title']}" if b.get("structure_title") else "")) + '<div class="card"><div class="bar">'
        for i, x in enumerate(stc):
            dd = max(float(x.get("end", 0)) - float(x.get("start", 0)), 0.01)
            s += f'<span style="flex:{dd};background:{COLORS[i % len(COLORS)]}" title="{E(x.get("summary", ""))}">{E(x.get("label") or ROLE.get(x.get("role"), x.get("role", "")))}</span>'
        s += '</div><div class="legend">' + "".join(f'<span><i style="background:{COLORS[i % len(COLORS)]}"></i>{E(x.get("label") or ROLE.get(x.get("role"), x.get("role", "")))} {round(float(x.get("end", 0)) - float(x.get("start", 0)))}s · {(float(x.get("end", 0)) - float(x.get("start", 0))) / tot * 100:.1f}%</span>' for i, x in enumerate(stc)) + "</div>"
        has_d = any(x.get("deliverable") for x in stc)
        s += table(["段落", "时间码", "讲了什么"] + (["交付物"] if has_d else ["手法"]),
                   [[x.get("label") or ROLE.get(x.get("role"), x.get("role", "")), f'<td class="t">{mmss(x.get("start"))}–{mmss(x.get("end"))}</td>', x.get("summary", ""), x.get("deliverable", "") if has_d else x.get("technique", "")] for x in stc])
        jn = b.get("structure_notes") or []
        if jn: s += "<p><b>结构判断：</b></p><ol>" + "".join(f"<li>{rich(x)}</li>" for x in jn) + "</ol>"
        sec.append(s + "</div>")
    elif imported and b.get("structure_note"):
        sec.append(H("结构") + f'<div class="card"><p>{rich(b["structure_note"])}</p></div>')

    # ---------- 5 文案
    cp = b.get("copy") or {}
    if cp:
        s = H("文案" + (f"：{cp['title']}" if cp.get("title") else "")) + '<div class="card">'
        if cp.get("patterns"): s += "<h3>固定句式</h3>" + table(["句式", "原文例子", "作用"], [[x.get("name", ""), "<br>".join(f"「{E(e)}」" for e in x.get("examples", [])) and f'<td>{"<br>".join("「" + rich(e) + "」" for e in x.get("examples", []))}</td>', x.get("effect", "")] for x in cp["patterns"]])
        for nt in cp.get("notes") or []: s += f'<h3>{E(nt.get("title", ""))}</h3><p>{rich(nt.get("text", ""))}</p>'
        sec.append(s + "</div>")

    # ---------- 6 转化设计（新字段；没有就退回标题 / 封面分析）
    cv = b.get("conversion") or {}
    t, c = b.get("title") or {}, b.get("cover") or {}
    if cv.get("items"):
        s = H("转化设计" + (f"：{cv['title']}" if cv.get("title") else "")) + '<div class="card">' + table(["环节", "这条怎么做的", "评价"], [[x.get("item", ""), x.get("how", ""), x.get("eval", "")] for x in cv["items"]])
        if cv.get("gap"): s += f'<div class="note"><b class="h">唯一缺的</b>{rich(cv["gap"])}</div>'
        sec.append(s + "</div>")
    elif t.get("formula") or t.get("why") or c.get("why"):
        rows = []
        if t: rows.append(["标题", f'<td>「{rich(t.get("text", ""))}」' + (f"<br>公式：{rich(t.get('formula'))}" if t.get("formula") else "") + "</td>", t.get("why", "")])
        if c.get("text") or c.get("why"): rows.append(["封面", T(c.get("text")) + (f"（{T(c.get('layout'))}）" if c.get("layout") else ""), c.get("why", "")])
        sec.append(H("标题与封面") + '<div class="card">' + table(["环节", "原样", "为什么有效"], rows) + "</div>")

    # ---------- 7 短板
    wk = b.get("weaknesses") or {}
    warn = [x for x in (b.get("takeaways") or []) if re.match(r"^(注意|不适合|不足|问题)", x)]
    if wk.get("points") or warn:
        s = H(wk.get("title") or "短板 / 不适合我们的地方") + '<div class="card">'
        if wk.get("lead"): s += f"<p>{rich(wk['lead'])}</p>"
        s += "<ul>" + "".join(f"<li>{rich(x)}</li>" for x in (wk.get("points") or [re.sub(r'^(注意|不适合|不足|问题)[：:]\s*', '', x) for x in warn])) + "</ul>"
        if wk.get("note"): s += f'<div class="note warn">{rich(wk["note"])}</div>'
        sec.append(s + "</div>")

    # ---------- 8 对照
    cm = b.get("compare") or {}
    if cm.get("rows"):
        s = H(cm.get("title") or "对照") + '<div class="card">'
        if cm.get("lead"): s += f"<p>{rich(cm['lead'])}</p>"
        s += table(cm.get("head") or ["", "这条", "对照"], cm["rows"])
        if cm.get("conclusions"): s += "<p><b>可以直接用的结论：</b></p><ol>" + "".join(f"<li>{rich(x)}</li>" for x in cm["conclusions"]) + "</ol>"
        sec.append(s + "</div>")

    # ---------- 9 可复刻清单（新字段；没有就退回「值得学」+ 入库候选）
    rp = b.get("replicable") or []
    good = [re.sub(r"^(最值得学|值得学)[^：:]*[：:]\s*", "", x) for x in (b.get("takeaways") or []) if re.match(r"^(最值得学|值得学)", x)]
    if rp:
        sec.append(H("可复刻清单") + '<div class="card">' + table(["动作", "能不能直接抄", "需要什么条件", "坑"], [[x.get("action", ""), x.get("verdict", ""), x.get("needs", ""), x.get("pitfall", "")] for x in rp]) + "</div>")
    elif good:
        sec.append(H("值得学") + '<div class="card"><ul>' + "".join(f"<li>{rich(x)}</li>" for x in good) + "</ul></div>")

    # ---------- 10 同款脚本模板
    if b.get("script_template"):
        s = H("同款脚本模板" + (f"（{b['script_template_title']}）" if b.get("script_template_title") else "")) + f'<div class="card"><pre>{E(b["script_template"])}</pre>'
        vi = b.get("variant_idea") or {}
        if vi.get("steps"): s += f'<div class="note"><b class="h">{E(vi.get("title", "差异化版本"))}</b>' + (f"<p>{rich(vi['lead'])}</p>" if vi.get("lead") else "") + "<ul>" + "".join(f"<li>{rich(x)}</li>" for x in vi["steps"]) + "</ul></div>"
        sec.append(s + "</div>")

    # ---------- 11 对标检测
    if fit:
        cls = {"强烈推荐对标": "v3", "可以对标": "v2", "只学形式": "v1", "不建议": "v0"}.get(fit.get("verdict"), "")
        a = fit.get("audience") or {}
        s = H("对标检测") + f'<div class="card"><p><span class="tag {cls}">{E(fit.get("verdict", ""))}</span>' + (f'最适合 <b>{E(fit.get("best"))}</b>' if fit.get("best") else "") + "</p>"
        s += f'<p><b>想吸引</b>：{E(a.get("targeted", "—"))}<br><b>实际来了</b>：{E(a.get("actual", "—"))}</p>'
        if fit.get("products"): s += table(["产品", "人群", "需求激发", "结论", "理由"], [[p.get("product", ""), p.get("people_fit", ""), p.get("need_trigger", ""), p.get("verdict", ""), p.get("why", "")] for p in fit["products"]])
        for p in fit.get("products") or []:
            if p.get("bridge"): s += f'<div class="note"><b class="h">{E(p.get("product"))} 改写思路</b>{rich(p["bridge"])}' + (f'<br>开头示例：「{rich(p["hook_example"])}」' if p.get("hook_example") else "") + "</div>"
        sec.append(s + "</div>")

    # ---------- 12 完整逐句稿
    tr = (load(d / "transcript.json", {}) or {}).get("segments") or []
    if tr:
        body = "\n".join(f"[{mmss(x['start'])}] {x.get('text_punct') or x.get('text', '')}" for x in tr)
        sec.append(H("附：完整逐句稿（带时间码）") + f'<div class="card"><p class="sub">语音识别整理，共 {len(tr)} 段、{M["chars"]:,} 字，专有名词可能有识别错误。</p><details><summary>展开 / 收起全文</summary><pre>{E(body)}</pre></details></div>')
    elif b.get("parsed_text"):
        sec.append(H("附：解析全文") + f'<div class="card"><details open><summary>展开 / 收起全文（{len(b["parsed_text"]):,} 字）</summary><pre>{E(b["parsed_text"])}</pre></details></div>')

    page = f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>拆解报告 · {E(title)}</title><style>{CSS}</style></head><body><div class="wrap">{"".join(sec)}<div class="foot">OneDraft 对标库 · 自动生成，改 breakdown.json 后重新生成</div></div>{EXPORT_UI}</body></html>'
    (d / "report.html").write_text(page, encoding="utf-8")
    return d / "report.html"


def build_all(only=None):
    n = 0
    for d in sorted(p for p in BD.iterdir() if p.is_dir() and (p / "breakdown.json").exists()):
        if only and d.name != only: continue
        try:
            if build(d.name): n += 1
        except Exception as e:
            print(f"{d.name} 报告生成失败：{e}")
    return n


if __name__ == "__main__":
    print(f"已生成 {build_all(sys.argv[1] if len(sys.argv) > 1 else None)} 份拆解报告 report.html")
