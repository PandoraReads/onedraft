"""对标库 → 自动推荐转选题（12-08）。

每条对标按下面的规则打分，分数 ≥ THRESHOLD 且还没转过选题的，卡片上挂「推荐转选题」标签，对标库顶部「推荐转选题」分类里能筛出来。
规则都写在这里，想调就改这个文件（改完重启工作台）。
内容方向：默认不加方向分。想给自己的账号方向加权，在 workbench/config.json 里配（刷新页面即生效，不用重启）：
  "recommend": {"directions": [["Agent|自动化|工作流", 15, "AI 工作流方向"], ["独立开发|做产品", 15, "独立开发方向"]],
                "off_directions": [["英语|雅思", -15, "暂不做的方向"]]}
每条是 [正则, 分数, 标签]。
"""
import json, re, sys, time
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

THRESHOLD = 40

FIT_SCORE = {"强烈推荐对标": 40, "可以对标": 25, "只学形式": 5, "不建议": -30}

DIRECTION = []        # 内容方向加分：命中第一条就加分
OFF_DIRECTION = []    # 反向：命中就扣分


def rules():
    c = OP.cfg().get("recommend") or {}
    return (c.get("directions") or DIRECTION), (c.get("off_directions") or OFF_DIRECTION)


def num(s):
    """「2.6万」「14.4万」「1,445」→ 数字。"""
    if s is None: return 0
    if isinstance(s, (int, float)): return int(s)
    m = re.match(r"\s*([\d.,]+)\s*(万|w|W)?", str(s))
    if not m: return 0
    v = float(m.group(1).replace(",", ""))
    return int(v * 10000) if m.group(2) else int(v)


def counts(bd, meta):
    st = bd.get("stats") or {}
    if isinstance(st.get("likes"), int): return st.get("likes") or 0, st.get("saves") or 0
    s = str((bd.get("source") or {}).get("likes") or meta.get("likes") or "")
    lk = re.search(r"点赞\s*([\d.,]+万?)", s); sv = re.search(r"收藏\s*([\d.,]+万?)", s)
    return num(lk.group(1)) if lk else 0, num(sv.group(1)) if sv else 0


def score(bd, meta, fit, converted):
    """返回 {score, reasons, recommend}。converted = 这条已经转过的选题卡片 id 列表。"""
    pts, why = 0, []
    v = (fit or {}).get("verdict")
    if v in FIT_SCORE:
        pts += FIT_SCORE[v]; why.append(f"对标检测：{v}" + (f"（最适合 {fit.get('best')}）" if fit.get("best") else ""))
    likes, saves = counts(bd, meta)
    for lim, p, t in ((100000, 20, "点赞 10 万+"), (50000, 15, "点赞 5 万+"), (20000, 10, "点赞 2 万+"), (10000, 5, "点赞 1 万+")):
        if likes >= lim: pts += p; why.append(t); break
    if likes and saves:
        r = saves / likes
        if r >= 1: pts += 10; why.append("收藏比点赞多（干货型）")
        elif r >= .6: pts += 5; why.append("收藏率高")
    text = " ".join(str(x) for x in [(bd.get("title") or {}).get("text"), meta.get("title"), meta.get("title_original"), bd.get("topic_type"), meta.get("category")] if x)
    hit = False
    direction, off_direction = rules()
    for pat, p, t in direction:
        if not hit and re.search(pat, text, re.I): pts += p; why.append(t); hit = True
    for pat, p, t in off_direction:
        if re.search(pat, text): pts += p; why.append(t)
    pub = meta.get("published") or (bd.get("source") or {}).get("published") or ""
    try:
        if time.time() - time.mktime(time.strptime(str(pub)[:10], "%Y-%m-%d")) < 90 * 86400: pts += 5; why.append("90 天内发布")
    except Exception:
        pass
    return {"score": pts, "reasons": why, "recommend": pts >= THRESHOLD and not converted}


def converted_map(root):
    """扫 scripts/*/draft.json 的 refs，看哪些对标已经转过选题：{对标编号: [卡片 id]}。"""
    out = {}
    for f in (Path(root) / "scripts").glob("*/draft.json"):
        try: m = json.loads(f.read_text(encoding="utf-8"))
        except Exception: continue
        for r in m.get("refs") or []:
            if r.get("breakdown_id"): out.setdefault(r["breakdown_id"], []).append(f.parent.name)
    return out
