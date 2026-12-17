"""细粒度拆解报告生成器（对标 xhs-video-teardown 的 11 章节颗粒度）。

设计：AI 只输出结构化内容块（table/bars/p/ol/quote/code/frames…），
渲染器负责生成 ins 风单文件 HTML。这样 DB 里存的是可查询的结构，不是一坨字符串。
"""
from __future__ import annotations

import base64
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "workbench"))
import od_paths as OP
ROOT = OP.DATA_ROOT   # 抽帧 / 封面缓存写在数据目录下

SYSTEM_PROMPT = """你是短视频内容拆解专家，服务内容创作者做对标分析。

硬性要求：
1. 只基于提供的真实数据（标题、正文、字幕、硬指标）拆解，禁止编造画面、评论、数据。
2. 需要引用画面时，只能写「推断」并说明依据；看不到画面就明说。
3. 数字必须来自给定数据，不许估算。
4. 只输出 JSON，不要 markdown 代码块，不要解释文字。"""

USER_PROMPT = """请拆解这条视频，输出严格 JSON，颗粒度要细，参考专业拆解报告的写法。

【基础信息】
平台：{platform}
标题：{title}
正文：{desc}
作者：{author}
标签：{tags}

【硬指标（真实计算值）】
{metrics_json}

【带时间码的字幕段落（原文，未改写）】
{subtitle}

【输出 JSON 结构】所有文案用中文，不要写"略"、"同上"。
{{
  "lead": "两到四句话的开头结论：这条靠什么成立。用 <em>关键词</em> 标出 2-4 个重点。",
  "stats": [
    {{"n": "04:22", "l": "时长（262 秒）", "hl": false}},
    {{"n": "960×720", "l": "横屏画幅", "hl": false}},
    {{"n": "319", "l": "字/分钟", "hl": false}},
    {{"n": "1.23", "l": "藏赞比", "hl": true}}
  ],
  "sections": [
    {{
      "num": 1,
      "title": "基础盘",
      "blocks": [
        {{"type":"table","headers":["项目","数值","说明"],
          "rows":[["文件规格","h264 / 516 kbps / 16.1 MB","说明"],["硬切换镜","11 处","平均 24 秒一镜"]],
          "tc_cols":[1]}},
        {{"type":"bars","label":"相对点赞量的比值","items":[
          {{"label":"收藏","value":188,"ratio":1.23,"note":"观众在囤货"}},
          {{"label":"评论","value":11,"ratio":0.07,"note":"评论场没起来"}}]}},
        {{"type":"p","text":"结论段落，可含 <b>加粗</b>。","sub":false}}
      ]
    }},
    {{"num":2,"title":"视觉形态","blocks":[
      {{"type":"frames","items":[{{"cap":"00:02 —— 画面描述"}},{{"cap":"00:34 —— 画面描述"}}]}},
      {{"type":"ol","items":["<b>元素名</b>：描述。<span class='tag'>标签</span>"]}},
      {{"type":"p","text":"基于字幕/标题的视觉推断，明确标注推断。","sub":true}}
    ]}},
    {{"num":3,"title":"前 N 秒：钩子拆解","blocks":[
      {{"type":"table","headers":["时间","原话","在干什么"],"rows":[["00:00","「原话」","结论式推荐"]],"tc_cols":[0]}},
      {{"type":"code","text":"结论式推荐 → 证据前置 → 参照系 → 承诺人群"}},
      {{"type":"p","text":"钩子公式的效果判断。","sub":false}}
    ]}},
    {{"num":4,"title":"结构骨架","blocks":[
      {{"type":"bars","label":"时长占比","items":[
        {{"label":"钩子","value":29,"ratio":11.1,"note":"29s"}}]}},
      {{"type":"table","headers":["段落","时间码","讲了什么","交付物"],"rows":[...],"tc_cols":[1]}},
      {{"type":"ol","items":["<b>结构判断一</b>：说明"]}}
    ]}},
    {{"num":5,"title":"文案：句式与口吻","blocks":[
      {{"type":"table","headers":["句式","原文例子","作用"],"rows":[...],"tc_cols":[]}},
      {{"type":"quote","text":"字幕里的原话引用"}},
      {{"type":"p","text":"口吻分析。","sub":true}}
    ]}},
    {{"num":6,"title":"转化设计","blocks":[
      {{"type":"table","headers":["环节","这条怎么做的","评价"],"rows":[...],"tc_cols":[]}},
      {{"type":"p","text":"唯一缺的：最便宜的改进点。","sub":false}}
    ]}},
    {{"num":7,"title":"短板","blocks":[
      {{"type":"ul","items":["<b>短板一</b>：具体说明"]}},
      {{"type":"p","text":"差异化建议。","sub":true}}
    ]}},
    {{"num":8,"title":"可复刻清单","blocks":[
      {{"type":"table","headers":["动作","能不能直接抄","需要什么条件","坑"],
        "rows":[["顶部章节条","<span class='tag'>直接抄</span>","剪辑软件","别超 5 个"]],"tc_cols":[]}}
    ]}},
    {{"num":9,"title":"同款脚本模板","blocks":[
      {{"type":"pre","text":"【0:00-0:25 钩子】\\n1. 建议所有人试试 [工具名]\\n..."}},
      {{"type":"ol","items":["差异化版本怎么做"]}}
    ]}}
  ],
  "script_template": "完整脚本模板全文（与第9节 pre 相同，单独存一份方便复用）",
  "source_label": "字幕来源说明，如：官方字幕 58 条 / 无字幕（推断基于标题）"
}}
block.type 只能用：table, bars, p, h3, ol, ul, quote, code, pre, frames。
sections 至少 7 个、最多 12 个。表格 rows 里每个单元格是字符串。
不要输出 transcript 字段：系统会自动用本地字幕逐句稿填充，输出它只会拉长响应导致 JSON 被截断。"""


# ---------- 抽帧 ----------
def extract_frames(video_path: str, note_id: str, duration: float, count: int = 2) -> list[str]:
    """抽取关键帧，返回 base64 data URI 列表（340px 宽，q6，内嵌用）。"""
    if not video_path or not shutil.which("ffmpeg") or not Path(video_path).is_file():
        return []
    outdir = ROOT / "data" / "frames" / note_id
    outdir.mkdir(parents=True, exist_ok=True)
    # 均匀取 count+2 个候选点，去掉首尾，取中间 count 个
    times = [duration * (i + 1) / (count + 3) for i in range(count + 2)] if duration > 0 else [2.0, 10.0]
    times = times[1:1 + count]
    result: list[str] = []
    for i, t in enumerate(times):
        dest = outdir / f"f{i:02d}.jpg"
        p = subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", f"{t:.1f}", "-i", video_path,
             "-frames:v", "1", "-q:v", "6", "-vf", "scale=340:-1", str(dest), "-y"],
            capture_output=True, timeout=60,
        )
        if p.returncode == 0 and dest.exists() and dest.stat().st_size > 500:
            b64 = base64.b64encode(dest.read_bytes()).decode("ascii")
            result.append(f"data:image/jpeg;base64,{b64}")
    return result


# ---------- HTML 渲染 ----------
CSS = """
:root{--cream:#FAF7F0;--card:#fff;--ink:#23302A;--ink2:#5F6F66;--green:#3F6B52;
--mint:#CFE8D8;--mint2:#EAF5EE;--coral:#DE7B5F;--line:#E8E2D6;
--shadow:0 2px 0 rgba(35,48,42,.04),0 8px 24px -12px rgba(35,48,42,.14)}
*{box-sizing:border-box}
body{margin:0;background:var(--cream);color:var(--ink);
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
 line-height:1.75;-webkit-font-smoothing:antialiased}
.wrap{max-width:900px;margin:0 auto;padding:32px 22px 60px}
.eyebrow{font-size:12px;letter-spacing:.14em;color:var(--green);font-weight:700;text-transform:uppercase}
h1{font-size:28px;line-height:1.35;margin:10px 0 6px;letter-spacing:-.01em}
.meta{font-size:13px;color:var(--ink2);margin-bottom:24px}
.meta b{color:var(--ink);font-weight:600}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px 24px;
 box-shadow:var(--shadow);margin:16px 0}
.lead{background:linear-gradient(180deg,#FFFDF8,#F4FAF6);border-color:#DDEBE1}
.lead-in{display:flex;gap:18px;align-items:center}
.lead-thumb{flex:0 0 168px;width:168px;aspect-ratio:16/10;object-fit:cover;display:block;
 border-radius:12px;border:1px solid #DDEBE1;background:var(--mint2)}
.lead-txt{flex:1;min-width:0}
.lead-kicker{font-size:10.5px;letter-spacing:.12em;color:var(--green);font-weight:700;
 text-transform:uppercase;margin-bottom:5px}
@media(max-width:600px){.lead-in{flex-direction:column;gap:12px}
 .lead-thumb{flex:none;width:100%;aspect-ratio:16/9}}
.lead .big{font-size:16.5px;line-height:1.8;margin:0}
.lead .big em{font-style:normal;background:linear-gradient(180deg,transparent 62%,var(--mint) 62%);
 padding:0 2px;font-weight:600}
h2{font-size:18.5px;margin:30px 0 4px;letter-spacing:-.01em;display:flex;align-items:center;gap:9px}
h2 .num{display:inline-flex;width:24px;height:24px;border-radius:8px;background:var(--green);
 color:#fff;font-size:12px;align-items:center;justify-content:center;font-weight:700;flex:0 0 auto}
h3{font-size:15px;margin:20px 0 6px;color:var(--green)}
p{margin:10px 0}
.sub{color:var(--ink2);font-size:13.5px}
ul,ol{margin:10px 0;padding-left:22px}
li{margin:6px 0}
code{background:var(--mint2);border-radius:6px;padding:1px 6px;font-size:13px;
 font-family:ui-monospace,SFMono-Regular,Menlo,monospace;color:#2C5340}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:16px 0 4px}
.stat{background:var(--mint2);border-radius:14px;padding:12px 14px}
.stat .n{font-size:21px;font-weight:700;line-height:1.2}
.stat .l{font-size:12px;color:var(--ink2);margin-top:2px}
.stat.hl{background:#FFF0EA}.stat.hl .n{color:var(--coral)}
table{width:100%;border-collapse:collapse;font-size:13px;margin:14px 0}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;color:var(--ink2);font-weight:600;background:#FCFAF5;white-space:nowrap}
tr:last-child td{border-bottom:none}
td.tc{font-variant-numeric:tabular-nums;white-space:nowrap;color:var(--green);font-weight:600}
td:first-child{white-space:nowrap}
.tag{display:inline-block;font-size:11px;padding:1px 8px;border-radius:99px;
 background:var(--mint);color:#2C5340;font-weight:600}
.tag.warn{background:#FBE3DA;color:#9C4227}
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.frame-img{width:100%;border-radius:14px;border:1px solid var(--line);display:block}
.cap{font-size:12px;color:var(--ink2);text-align:center;margin-top:8px}
details{background:#FCFAF5;border:1px solid var(--line);border-radius:14px;padding:4px 18px;margin:14px 0}
summary{cursor:pointer;font-weight:600;font-size:14px;padding:10px 0;color:var(--green)}
pre{white-space:pre-wrap;word-break:break-word;font-size:13px;line-height:1.85;
 font-family:ui-monospace,SFMono-Regular,Menlo,monospace;max-height:420px;overflow:auto;
 background:#fff;padding:14px;border-radius:10px;border:1px solid var(--line)}
.quote{border-left:3px solid var(--coral);background:#FFF8F5;padding:10px 16px;
 border-radius:0 10px 10px 0;font-size:13.5px;color:#6B4235;margin:10px 0}
footer{font-size:12px;color:var(--ink2);text-align:center;margin-top:40px;line-height:2}
/* 导出：普通三个文字按钮，不用浮窗或工具条 */
.export-inline{display:flex;justify-content:flex-end;gap:14px;margin:0 0 4px}
.export-inline button{border:0;background:none;padding:2px 0;font:600 12px/1.6 inherit;
 color:var(--green);cursor:pointer;text-decoration:underline;text-underline-offset:3px}
.export-inline button:hover{color:var(--coral)}
.export-inline button:disabled{opacity:.5;cursor:progress}
@media print{.export-inline{display:none !important}}
@media(max-width:640px){.stats{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}
 h1{font-size:23px}table{font-size:12px}th,td{padding:8px 6px}}
""".strip()

EXPORT_JS = """<script>
(function(){
  var bar=document.getElementById('exportInline'); if(!bar) return;
  var vid=bar.getAttribute('data-vid')||'';
  function done(btn,msg,label){
    btn.textContent=msg;
    setTimeout(function(){btn.textContent=label||fmtLabel(btn);},1800);
  }
  function fmtLabel(btn){return (btn.getAttribute('data-fmt')||'').toUpperCase();}
  function save(blob,name){
    var a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name;
    document.body.appendChild(a); a.click();
    setTimeout(function(){URL.revokeObjectURL(a.href); a.remove();},4000);
  }
  bar.querySelectorAll('[data-fmt]').forEach(function(btn){
    btn.onclick=function(){
      var fmt=btn.getAttribute('data-fmt'); var label=btn.textContent;
      if(fmt==='html'){
        save(new Blob(['<!DOCTYPE html>\\n'+document.documentElement.outerHTML],
             {type:'text/html;charset=utf-8'}), 'report-'+vid+'.html');
        done(btn,'已下载',label); return;
      }
      if(location.protocol==='file:'){
        done(btn,'请用本地服务打开',label); return;
      }
      btn.disabled=true; btn.textContent='生成中…';
      fetch('/api/videos/'+vid+'/export?format='+fmt).then(function(r){
        if(!r.ok) return r.json().then(function(j){ throw new Error(j.error||'导出失败'); });
        return r.blob();
      }).then(function(blob){ save(blob,'report-'+vid+'.'+fmt); done(btn,'已下载',label); })
        .catch(function(e){ done(btn,e.message||'导出失败',label); })
        .finally(function(){ btn.disabled=false; });
    };
  });
})();
</script>"""


def esc(s: Any) -> str:
    return str(s if s is not None else "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render_block(b: dict, frames: list[str]) -> str:
    # AI 偶尔把 block 输出成纯字符串，降级为段落
    if isinstance(b, str):
        return f"<p>{b}</p>"
    if not isinstance(b, dict):
        return ""
    t = b.get("type", "p")
    if t == "table":
        headers = b.get("headers") or []
        rows = b.get("rows") or []
        tc = set(b.get("tc_cols") or [])
        out = ["<table><tr>" + "".join(f"<th>{esc(h)}</th>" for h in headers) + "</tr>"]
        for row in rows:
            cells = []
            for i, cell in enumerate(row):
                cls = ' class="tc"' if i in tc else ""
                # 单元格里允许有限 HTML（tag/b），其余转义
                safe = re.sub(r"<(/?)(b|span|code)(\s[^>]*)?>", r"<\1\2\3>", str(cell))
                safe = re.sub(r"<(?!/?(?:b|span|code)\b)[^>]*>", "", safe)
                cells.append(f"<td{cls}>{safe}</td>")
            out.append("<tr>" + "".join(cells) + "</tr>")
        out.append("</table>")
        return "".join(out)
    if t == "bars":
        items = b.get("items") or []
        out = [f'<svg viewBox="0 0 680 {30 + len(items) * 42}" width="100%" height="{30 + len(items) * 42}" role="img">',
               '<g font-family="sans-serif">',
               f'<text x="0" y="14" font-size="12" fill="#5F6F66">{esc(b.get("label", ""))}</text>']
        colors = ["#3F6B52", "#7FB79A", "#DE7B5F", "#4E8A6B", "#D9A441"]
        for i, it in enumerate(items[:5]):
            y = 46 + i * 42
            ratio = float(it.get("ratio") or 0)
            val = float(it.get("value") or 0)
            w = min(320, max(2, ratio * 100 if ratio <= 3.2 else val))
            color = colors[i % len(colors)]
            out.append(f'<text x="0" y="{y}" font-size="12.5" fill="#23302A">{esc(it.get("label", ""))}</text>')
            out.append(f'<rect x="90" y="{y - 13}" width="{w:.0f}" height="18" rx="9" fill="{color}"/>')
            out.append(f'<text x="{90 + w + 8:.0f}" y="{y}" font-size="12" fill="#3F6B52" font-weight="700">{esc(it.get("note", ""))}</text>')
        out.append("</g></svg>")
        return "".join(out)
    if t == "p":
        cls = ' class="sub"' if b.get("sub") else ""
        return f"<p{cls}>{b.get('text', '')}</p>"
    if t == "h3":
        return f"<h3>{b.get('text', '')}</h3>"
    if t in ("ol", "ul"):
        tag = t
        return f"<{tag}>" + "".join(f"<li>{x}</li>" for x in (b.get("items") or [])) + f"</{tag}>"
    if t == "quote":
        return f'<div class="quote">{b.get("text", "")}</div>'
    if t == "code":
        return f"<p><code>{b.get('text', '')}</code></p>"
    if t == "pre":
        return f"<pre>{esc(b.get('text', ''))}</pre>"
    if t == "frames":
        if not frames:
            return '<p class="sub">（本次未抽帧）</p>'
        out = ['<div class="two">']
        caps = b.get("items") or []
        for i, src in enumerate(frames[:2]):
            cap = caps[i].get("cap", "") if i < len(caps) and isinstance(caps[i], dict) else ""
            out.append(f'<div><img class="frame-img" src="{src}" alt=""><div class="cap">{esc(cap)}</div></div>')
        out.append("</div>")
        return "".join(out)
    return ""


IMAGE_USER_PROMPT = """请拆解这条**图文笔记**（没有视频，只有文案和配图），输出严格 JSON。

【基础信息】
平台：{platform}
标题：{title}
作者：{author}
正文全文：
{desc}

【图文指标】
{metrics_json}

【输出 JSON 结构与视频版相同，但章节要换成图文视角】
{{
  "lead": "两到四句话：这条图文靠什么成立，用 <em>关键词</em> 标 2-4 个重点。",
  "stats": [
    {{"n": "1280", "l": "正文字数", "hl": false}},
    {{"n": "9", "l": "配图数", "hl": false}},
    {{"n": "1.23", "l": "藏赞比", "hl": true}},
    {{"n": "4", "l": "话题标签", "hl": false}}
  ],
  "sections": [
    {{"num":1,"title":"文案结构","blocks":[
      {{"type":"table","headers":["段落","内容摘要","承担什么"],"rows":[["标题","...","钩子"],["开头","...","共鸣"]],"tc_cols":[]}},
      {{"type":"p","text":"文案整体判断。","sub":false}}]}},
    {{"num":2,"title":"标题与封面钩子","blocks":[
      {{"type":"table","headers":["要素","这条怎么做的","效果判断"],"rows":[...],"tc_cols":[]}}]}},
    {{"num":3,"title":"配图策略","blocks":[
      {{"type":"ol","items":["<b>首图</b>：...","<b>信息图</b>：..."]}},
      {{"type":"p","text":"配图如何配合文案。","sub":true}}]}},
    {{"num":4,"title":"信息密度与可读性","blocks":[
      {{"type":"bars","label":"结构占比","items":[{{"label":"痛点","value":3,"ratio":30,"note":"30%"}}]}},
      {{"type":"p","text":"...","sub":false}}]}},
    {{"num":5,"title":"话题标签策略","blocks":[
      {{"type":"table","headers":["标签","类型","作用"],"rows":[...],"tc_cols":[]}}]}},
    {{"num":6,"title":"转化设计","blocks":[
      {{"type":"table","headers":["环节","这条怎么做的","评价"],"rows":[...],"tc_cols":[]}}]}},
    {{"num":7,"title":"短板","blocks":[
      {{"type":"ul","items":["<b>短板</b>：..."]}},
      {{"type":"p","text":"差异化建议。","sub":true}}]}},
    {{"num":8,"title":"可复刻清单","blocks":[
      {{"type":"table","headers":["动作","能不能直接抄","需要什么条件","坑"],"rows":[...],"tc_cols":[]}}]}},
    {{"num":9,"title":"同款文案模板","blocks":[
      {{"type":"pre","text":"【标题】...\\n【开头】...\\n【正文】..."}}]}}
  ],
  "script_template": "同款图文文案模板全文",
  "source_label": "文案来源说明"
}}
block.type 只能用：table, bars, p, h3, ol, ul, quote, code, pre, frames。
必须有 7-9 个 section。所有文案用中文，禁止编造正文里没有的内容。"""


def compute_image_metrics(video: dict) -> dict:
    """图文笔记指标：字数、配图数、标签数、互动比。"""
    desc = str(video.get("description") or "")
    images = video.get("images")
    if images is None:
        raw = video.get("images_json") or "[]"
        try:
            images = json.loads(raw) if isinstance(raw, str) else raw
        except Exception:
            images = []
    if not isinstance(images, list):
        images = []
    extra = video.get("extra") or {}
    if isinstance(extra, str):
        try:
            import json as _j
            extra = _j.loads(extra)
        except Exception:
            extra = {}
    tags = extra.get("tags") or []
    likes = int(video.get("likes") or 0)
    collects = int(video.get("collects") or 0)
    comments = int(video.get("comments") or 0)
    return {
        "desc_chars": len(desc),
        "image_count": len(images),
        "tag_count": len(tags),
        "paragraphs": len([p for p in desc.split("\n") if p.strip()]),
        "engagement": {
            "likes": likes, "collects": collects, "comments": comments,
            "collect_like_ratio": round(collects / likes, 3) if likes else 0,
            "comment_like_ratio": round(comments / likes, 3) if likes else 0,
        },
    }


def _sniff_mime(head: bytes, suffix: str) -> str:
    if head.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if head.startswith(b"\x89PNG"):
        return "image/png"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "image/webp"
    if head[:3] == b"GIF":
        return "image/gif"
    return {".png": "image/png", ".webp": "image/webp", ".gif": "image/gif"}.get(
        suffix.lower(), "image/jpeg")


def _embed_copy(p: Path, max_width: int = 1280) -> Path | None:
    """大图统一缩到 1280 宽再内联，避免单文件报告被封面撑到几 MB。"""
    if not shutil.which("ffmpeg"):
        return None
    cache = ROOT / "data" / "covers" / "_embed"
    dest = cache / f"{p.parent.name}-{p.stem}-{max_width}.jpg"
    try:
        if dest.is_file() and dest.stat().st_size > 1000 and dest.stat().st_mtime >= p.stat().st_mtime:
            return dest
        cache.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(p),
             "-vf", f"scale='min({max_width},iw)':-2", "-q:v", "4", str(dest), "-y"],
            capture_output=True, timeout=60,
        )
        if proc.returncode == 0 and dest.is_file() and dest.stat().st_size > 1000:
            return dest
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def cover_uri(video: dict, max_bytes: int = 2_400_000) -> str:
    """把素材封面读成 data URI；单文件报告要能离线打开、能被 PDF/PNG 导出带出来。"""
    cands: list[str] = []
    if video.get("cover_path"):
        cands.append(str(video["cover_path"]))
    imgs = video.get("images")
    if isinstance(imgs, list):
        cands.extend(str(i) for i in imgs if i)
    for raw in cands:
        p = Path(raw)
        if not p.is_absolute():
            p = ROOT / p
        try:
            if not p.is_file() or p.stat().st_size == 0 or p.stat().st_size > max_bytes:
                continue
            src = p
            if p.stat().st_size > 400_000:
                src = _embed_copy(p) or p
            data = src.read_bytes()
        except OSError:
            continue
        mime = _sniff_mime(data[:12], src.suffix)
        return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")
    return ""


def render_html(report: dict, video: dict, metrics: dict, frames: list[str]) -> str:
    lead = report.get("lead", "")
    stats = report.get("stats") or []
    sections = report.get("sections") or []
    transcript = report.get("transcript") or []
    source_label = report.get("source_label", "")
    meta_parts = [f"作者 <b>{esc(video.get('author_name', '—'))}</b>"]
    if video.get("published_at"):
        meta_parts.append(f"发布 <b>{esc(str(video['published_at'])[:16])}</b>")
    is_image = str(video.get("note_type", "")).lower() in ("normal", "image")
    if metrics.get("duration_label"):
        meta_parts.append(f"时长 <b>{esc(metrics['duration_label'])}</b>")
    if is_image and metrics.get("desc_chars"):
        meta_parts.append(f"正文 <b>{metrics['desc_chars']} 字</b>")
    meta_parts.append(f"抓取于 <b>{esc(video.get('analyzed_at') or video.get('downloaded_at') or '')[:16]}</b>")
    tags = (video.get("extra") or {}).get("tags", []) if isinstance(video.get("extra"), dict) else []
    if tags:
        meta_parts.append(" ".join(f"#{esc(t)}" for t in tags))

    out = [
        "<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        f"<title>拆解报告 · {esc(video.get('title', ''))}</title>",
        f"<style>{CSS}</style></head><body><div class='wrap'>",
        f"<div class='export-inline' id='exportInline' data-vid='{esc(str(video.get('id', '')))}'>"
        "<button type='button' data-fmt='html'>HTML</button>"
        "<button type='button' data-fmt='pdf'>PDF</button>"
        "<button type='button' data-fmt='png'>PNG</button></div>",
    ]
    cover = cover_uri(video)
    if cover:
        label = {"xhs": "小红书", "bilibili": "B站"}.get(
            str(video.get("platform", "")).lower(), str(video.get("platform", "")).upper())
        kicker = (f"<div class='lead-kicker'>{esc(label)} · "
                  f"{'图文' if is_image else '视频'}原封面</div>")
        lead_html = (f"<div class='card lead'><div class='lead-in'>"
                     f"<img class='lead-thumb' src='{cover}' alt='封面'>"
                     f"<div class='lead-txt'>{kicker}<p class='big'>{lead}</p></div></div></div>")
    else:
        lead_html = f"<div class='card lead'><p class='big'>{lead}</p></div>"
    out += [
        f"<div class='eyebrow'>{'图文笔记拆解' if is_image else '对标视频拆解'} · 内容结构分析</div>",
        f"<h1>《{esc(video.get('title', '无标题'))}》</h1>",
        f"<div class='meta'>{' · '.join(meta_parts)}</div>",
        lead_html,
        "<div class='stats'>",
    ]
    for s in stats[:4]:
        cls = " stat hl" if s.get("hl") else " stat"
        out.append(f"<div class='{cls.strip()}'><div class='n'>{esc(s.get('n', ''))}</div>"
                   f"<div class='l'>{esc(s.get('l', ''))}</div></div>")
    out.append("</div>")
    for sec in sections:
        out.append(f"<h2><span class='num'>{esc(sec.get('num', ''))}</span>{esc(sec.get('title', ''))}</h2>")
        out.append("<div class='card'>")
        for b in sec.get("blocks") or []:
            out.append(render_block(b, frames))
        out.append("</div>")
    if transcript:
        out.append("<h2><span class='num'>附</span>完整逐句稿（带时间码）</h2><div class='card'>")
        out.append(f"<p class='sub'>{esc(source_label or '字幕原文，未改写')}</p>")
        chars = sum(len(str(x.get("text", ""))) for x in transcript)
        out.append(f"<details><summary>展开 / 收起全文（{chars:,} 字）</summary><pre>")
        for x in transcript:
            out.append(f"[{esc(x.get('t', ''))}] {esc(x.get('text', ''))}\n")
        out.append("</pre></details></div>")
    out.append(f"<footer>数据来源：{esc(video.get('platform', ''))} · {esc(video.get('note_id', ''))}<br>"
               f"拆解模型：{esc(video.get('model', ''))}　本地视频：{esc(video.get('video_path', ''))}</footer>")
    out.append("</div>")
    out.append(EXPORT_JS)
    out.append("</body></html>")
    return "".join(out)


def _as_list(x) -> list:
    """AI 偶尔把本该是数组的字段输出成单个对象，这里统一成列表。"""
    if isinstance(x, list):
        return x
    if isinstance(x, dict):
        return [x]
    return []


def _normalize_report(report: dict) -> dict:
    r = dict(report or {})
    r["stats"] = _as_list(r.get("stats"))
    r["transcript"] = _as_list(r.get("transcript"))
    sections = []
    for s in _as_list(r.get("sections")):
        if not isinstance(s, dict):
            continue
        s = dict(s)
        blocks = []
        for b in _as_list(s.get("blocks")):
            if not isinstance(b, dict):
                continue
            b = dict(b)
            for key in ("headers", "items", "tc_cols"):
                b[key] = _as_list(b.get(key))
            b["rows"] = [_as_list(row) for row in _as_list(b.get("rows"))]
            blocks.append(b)
        s["blocks"] = blocks
        sections.append(s)
    r["sections"] = sections
    return r


def build_v2(report: dict, video: dict, metrics: dict, cfg: dict) -> dict:
    """返回 v2 存库所需的字段集合。"""
    report = _normalize_report(report)
    frames = extract_frames(video.get("video_path", ""), str(video.get("note_id", "")),
                            float(video.get("duration_sec") or 0))
    html = render_html(report, video, metrics, frames)
    return {
        "lead": report.get("lead", ""),
        "stats": report.get("stats") or [],
        "sections": report.get("sections") or [],
        "script_template": report.get("script_template", ""),
        "transcript": report.get("transcript") or [],
        "frames": [f"<frame:{i}>" for i in range(len(frames))],  # 只存占位，图片在 html 里
        "html": html,
        "source_label": report.get("source_label", ""),
    }
