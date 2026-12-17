"""精修回流：在剪映里把工作台推过去的草稿改成终版后，读出改了什么，写成报告，供更新规则用。

剪映保存后 draft_content.json 是加密的，读不到；能读的只有：
  1. 草稿文件夹的 key_value.json：在剪映里从素材库新加的东西（音效、特效、贴纸、转场、花字、滤镜……）的名字和 ID；
  2. 从剪映「导出字幕」得到的 .srt（放进项目文件夹）：和工作台生成的字幕逐字对比，找出识别错字 → 词表候选；
  3. 导出的成片 .mp4（可选，放进项目文件夹）：对比时长，看删了多少。
用法：python3 motion/tools/draft_feedback.py <项目id> [--draft 草稿名] [--srt 路径] [--video 路径]
输出：projects/<id>/work/精修回流.md
"""
import argparse, difflib, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "workbench"))   # 目录解析都在 workbench/od_paths.py
import od_paths as OP
ROOT = OP.DATA_ROOT
sys.path.insert(0, str(OP.CODE_ROOT / "engine"))
from paths import DRAFTS
CAT = {"trans": "转场", "sound": "音效", "music": "音乐", "effect": "特效", "sticker": "贴纸", "text_template": "文字模板",
       "flower": "花字", "filter": "滤镜", "animation": "动画", "font": "字体", "bubble": "气泡"}


def jl(p, d=None):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d


def srt_lines(p):
    out = []
    for blk in re.split(r"\n\s*\n", Path(p).read_text(encoding="utf-8-sig").strip()):
        ls = [x for x in blk.splitlines() if x.strip()]
        if len(ls) >= 3 and "-->" in ls[1]: out.append(" ".join(ls[2:]).strip())
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("pid"); ap.add_argument("--draft"); ap.add_argument("--srt"); ap.add_argument("--video")
    a = ap.parse_args()
    pd = OP.PROJECTS / a.pid; W = pd / "work"
    p = jl(pd / "project.json", {}); st = jl(pd / "status.json", {}) or {}
    tl = jl(W / "timeline.json", {}) or {}
    draft = a.draft or st.get("draft") or f"OC_{p.get('title', '')}"
    R = [f"# 精修回流 · {p.get('title', a.pid)}", "", f"草稿：{draft}", ""]

    # 1. 剪映里新加的素材
    kv = jl(DRAFTS / draft / "key_value.json", None)
    R += ["## 1. 在剪映里新加的素材", ""]
    if kv is None:
        R += [f"读不到 `{draft}/key_value.json`（草稿名不对，或还没在剪映里保存过）。", ""]
    else:
        used = {x.get("name") for x in tl.get("effects", [])} | {x.get("name") for x in tl.get("stickers", [])} | {x.get("sound") for x in tl.get("sfx", [])}
        rows = [(CAT.get(v.get("materialCategory"), v.get("materialCategory") or "?"), v.get("materialName", ""), k, v.get("materialSubcategory", ""))
                for k, v in kv.items() if isinstance(v, dict) and v.get("materialName")]
        if not rows: R += ["没有新加素材。", ""]
        else:
            R += ["| 类别 | 名字 | ID | 子类 | 工作台已用过 |", "|---|---|---|---|---|"]
            R += [f"| {c} | {n} | {i} | {s} | {'是' if n in used else ''} |" for c, n, i, s in sorted(rows)]
            R += ["", "→ 新音效：登记进 jianying_audio_used.json，看要不要进 sfx_rules / transition_sfx；新特效、贴纸、转场：看要不要进包装默认。", ""]

    # 2. 字幕改了哪些字
    srt = a.srt or next((str(f) for f in sorted(pd.glob("*.srt")) + sorted((pd / "raw").glob("*.srt"))), None)
    R += ["## 2. 字幕改动", ""]
    caps = [c["text"] for c in (jl(W / "captions.json", {}) or {}).get("captions", [])]
    if not srt: R += ["没有终版字幕。想对比的话：剪映「导出 → 字幕 SRT」，把 .srt 放进项目文件夹。", ""]
    elif not caps: R += ["工作台这边没有 captions.json。", ""]
    else:
        fin = srt_lines(srt); A, B = "".join(caps), "".join(fin)
        fixes, dels = [], []
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
            if op == "replace" and (i2 - i1) <= 12 and (j2 - j1) <= 12: fixes.append((A[max(0, i1 - 4):i1] + "【" + A[i1:i2] + "】" + A[i2:i2 + 4], B[j1:j2]))
            elif op == "delete" and i2 - i1 >= 4: dels.append(A[i1:i2])
            elif op == "insert" and j2 - j1 >= 1: fixes.append((A[max(0, i1 - 4):i1] + "【+】" + A[i1:i1 + 4], B[j1:j2]))
        R += [f"工作台 {len(caps)} 条 → 终版 {len(fin)} 条；文字相似度 {difflib.SequenceMatcher(None, A, B, autojunk=False).ratio():.0%}", ""]
        if fixes:
            R += ["| 原来（【】里是被改的） | 改成 |", "|---|---|"] + [f"| {x} | {y} |" for x, y in fixes[:80]] + [""]
            R += ["→ 反复出现的识别错字：加进 engine/presets/vocab.json 的 fixes。", ""]
        if dels: R += ["删掉的字幕片段：", ""] + [f"- {d}" for d in dels[:40]] + [""]

    # 3. 成片时长
    vid = a.video or next((str(f) for f in sorted(pd.glob("*.mp4")) if "终版" in f.name or "final" in f.name.lower()), None)
    R += ["## 3. 时长", ""]
    if vid:
        try:
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid], capture_output=True, text=True).stdout.strip())
            R += [f"工作台时间线 {tl.get('duration', 0):.1f} 秒 → 成片 {d:.1f} 秒（{d - tl.get('duration', 0):+.1f} 秒）", ""]
        except Exception as e: R += [f"读不到成片时长：{e}", ""]
    else: R += [f"工作台时间线 {tl.get('duration', 0):.1f} 秒；成片没放进项目文件夹（文件名带「终版」或 final 的 .mp4）。", ""]

    R += ["## 4. 口头补充", "", "（剪映加密了草稿，删特效、挪贴纸、换字幕样式这类改动读不到，请用一句话补充。）", ""]
    out = W / "精修回流.md"; out.write_text("\n".join(R), encoding="utf-8")
    print(OP.rel(out))


if __name__ == "__main__":
    main()
