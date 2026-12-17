"""OneDraft · 标题自检（12-17）：口播稿出来以后由程序检查标题和封面大字。不调模型、不改文件，只返回问题清单。

查什么（✗ 必须改，工作台会自动让模型重起标题）：
  标题空 / 还是占位符、超字数、红线词、「不是…是 / 而是…」句式、照抄素材库示例句、三条里两条同一种打法或基本是同一句、
  和最近几篇撞车（连续相同 6 字以上；和上一篇开头 3 个字相同、首选是同一种打法）、封面大字超两行或每行明显超 8 字。
只提醒的（⚠）：慎用词（别的平台名、赚钱、保姆级……）、像素材库的骨架换词填出来的、同篇两条有一段相同、标题里的数字口播里没有。
规则和 prompts/voice.md 的「标题规则」是一套，提炼自 Claude 对话里文案 Skill（onedraft-copywriting）的自检脚本；那边改了这里同步改。

用法: import titlecheck as TC; TC.check_titles(口播稿 JSON, examples=[(编号, 示例句, 骨架), …], recent=[(卡片编号, [标题, …], 首选的打法), …])"""
import re
import unicodedata

HARD = r"最(?![近后多终早晚])|第一(?![步个句期天篇次节课页行遍轮张分秒周月年版集单])|唯一|100%|百分百|绝对|永久|顶级|国家级|独家|首[个选发款]|必看|速看|速码|震惊|绝了|闭眼入|家人们|月入|日入|躺赚|暴富|财富自由|稳赚|零风险|包[会过]|一键三连|治疗|治愈|根治|微信(?!读书)|私信|二维码|网盘|扣 ?1|免费领|进群"
SOFT = r"赚钱|副业|变现|搞钱|保姆级|建议收藏|天花板|流量密码|公众号|抖音|B站|小红书|视频号|知乎|微博|推特|Twitter|YouTube|Reddit|Google"
NOTBUT = r"不是[^，,。？！?！]{1,12}[，,]?(而是|是)"
PLACEHOLDER = re.compile(r"[{｛]\s*[a-zA-Z\u4e00-\u9fff_ ]{1,12}\s*[}｝]|^标题[（(]|^[（(]?(首选|备选)\s*\d?[：:]?\s*$")
LIMIT = 20          # title_options 按小红书的长度写（voice.md「分平台」）：英文字母、数字、空格算半个字；小红书的硬限，不留容差
COVER_MAX, COVER_LINES = 8, 2   # 封面大字：每行 ≤8 字，最多两行（半字只是估算法，留半字容差）
COPY, SAME, SAME_WARN, RECENT_SAME = 7, 8, 5, 6   # 连续相同多少字算：照抄示例句 / 同篇两条是同一句 / 同篇两条有一段相同 / 和最近几篇撞车
OWN_PLAT = "小红书"   # 三条标题是给小红书写的：只有它这个平台名不算慎用词
CN = "零一二三四五六七八九"


def norm(s): return "".join(ch for ch in unicodedata.normalize("NFKC", s or "").lower() if ch.isalnum())
def han(s): return "".join(ch for ch in norm(s) if "\u4e00" <= ch <= "\u9fff")   # 只留汉字：去掉英文数字，免得共同关键词被当成同句


def common(a, b):   # 最长连续相同几个字
    best = 0
    for i in range(len(a)):
        for j in range(len(b)):
            k = 0
            while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k]: k += 1
            best = max(best, k)
    return best


def cover(skel, cand):   # 公式骨架（去掉 {占位}）按顺序落在候选里的比例
    it = iter(cand); return sum(ch in it for ch in skel) / max(1, len(skel))


def width(s): return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in unicodedata.normalize("NFKC", s or ""))


def once(xs): return "、".join(dict.fromkeys(xs))

CUT = re.compile(r"[\s，。：；、！？!?…,.:;\"'“”‘’「」『』（）()【】\[\]\-—~·]+")


def around(s, m):   # 红线词前 1 个字、后 3 个字，到标点就断：报出是哪个词里的（「最小版本」里的「最」），模型才知道该换哪个词
    a, b = max(0, m.start() - 1), min(len(s), m.end() + 3)
    return next((x for x in CUT.split(s[a:b]) if m.group() in x), m.group())


def ttext(t): return (t.get("text") or t.get("title") or "").strip() if isinstance(t, dict) else str(t or "").strip()


def tactic(t):   # formula「打法名：一句结构说明」→ (显示用的打法名, 用来比较的键)；老格式「T17 痛点提问型」也认，同编号算同一种
    s = str(t.get("formula") or "") if isinstance(t, dict) else ""
    head = s.replace("：", ":").split(":")[0].strip()
    m = re.match(r"^(T\d+)\s*(.*)$", head)
    name = (m.group(2) or m.group(1)) if m else head
    return name, (m.group(1) if m else name.rstrip("型"))


def cn_num(n):   # 0–99 的中文写法：标题写「3 个」、口播念「三个」也算对得上
    if n < 10: return CN[n]
    if n < 20: return "十" + (CN[n % 10] if n % 10 else "")
    return CN[n // 10] + "十" + (CN[n % 10] if n % 10 else "")


def fmt(w): return str(int(w)) if w == int(w) else f"{w:.1f}"


def cover_big(v):   # 封面大字的几行。新格式 cover.text.big 是数组；老稿 cover.text 本身就是一行字
    ct = (v.get("cover") or {}).get("text") or {}
    big = ct.get("big") if isinstance(ct, dict) else ct
    return [str(x) for x in big] if isinstance(big, list) else ([str(big)] if big else [])


def check_titles(v, examples=(), recent=(), mode="rebuild"):
    """v：口播稿 JSON（看 title_options、cover.text.big、lines）。
    examples：素材库的标题公式 [(编号, 示例句, 去掉占位的骨架)]；recent：最近几篇，最近的在前 [(卡片编号, [标题, …], 首选的打法)]。
    返回 [{"level": "✗" | "⚠", "where": "标题 1" / "封面" / "三条", "msg": "…"}]，✗ 在前。"""
    out = []
    add = lambda level, where, msg: out.append({"level": level, "where": where, "msg": msg})
    opts = [t for t in (v.get("title_options") or []) if isinstance(t, (dict, str))]
    if len(opts) < 3: add("✗", "三条", f"只出了 {len(opts)} 条，要 3 条（首选 + 两个备选，各是一种打法）")
    lines = "\n".join(str(l.get("text") or "") for l in (v.get("lines") or []) if isinstance(l, dict))
    norm_lines = norm(lines)
    rows = []
    for n, t in enumerate(opts[:3], 1):
        raw = ttext(t); s = unicodedata.normalize("NFKC", raw); c, h = norm(s), han(s); where = f"标题 {n}"
        if not raw:
            add("✗", where, "是空的"); rows.append((where, s, h, "", "")); continue
        if PLACEHOLDER.search(s): add("✗", where, "还是占位符，没换成真的标题")
        w = width(s) / 2
        if w > LIMIT: add("✗", where, f"超字数：约 {fmt(w)} 字，上限 {LIMIT} 字（英文字母、数字、空格算半个字）")
        hard = [(m.group(), around(s, m)) for m in re.finditer(HARD, s)]
        if hard: add("✗", where, "红线词：" + once(w for w, _ in hard) + "（在「" + "」「".join(dict.fromkeys(c for _, c in hard)) + "」里；带这些字的词整个换掉）")
        if re.search(NOTBUT, s): add("✗", where, "用了「不是…是 / 而是…」句式，改成直接陈述")
        for tid, ex, skel in examples:
            e = norm(ex)
            if len(e) >= 5 and common(c, e) >= COPY: add("✗", where, f"照抄 {tid} 的示例句（连续相同 {common(c, e)} 字）")
            if mode != "replicate":
                k = han(skel)
                if len(k) >= 4 and cover(k, h) >= 0.8: add("⚠", where, f"像 {tid} 换词填出来的（骨架重合 {cover(k, h):.0%}）")
        soft = [m.group() for m in re.finditer(SOFT, s) if m.group() != OWN_PLAT]
        if soft: add("⚠", where, "慎用词：" + once(soft) + "（标题里不放；提到别的平台写成「文章」「视频」）")
        for num in dict.fromkeys(re.findall(r"(?<![A-Za-z0-9.])\d+(?:\.\d+)?(?![A-Za-z])", s)):   # 0Tok、GPT4 这种词里的数字不算
            if num not in norm_lines and not (num.isdigit() and int(num) < 100 and cn_num(int(num)) in lines):
                add("⚠", where, f"数字「{num}」在口播里没找到（标题里的数字要来自这篇稿子）")
        rows.append((where, s, h, *tactic(t)))
    for i, (wa, sa, ha, na, ka) in enumerate(rows):
        for wb, sb, hb, nb, kb in rows[i + 1:]:
            if ka and kb and ka == kb: add("✗", wb, f"和 {wa} 是同一种打法「{nb}」，换一个打法")
            k = common(ha, hb)
            if k >= SAME: add("✗", wb, f"和 {wa} 基本是同一句（连续相同 {k} 字）：{sb}")
            elif k >= SAME_WARN: add("⚠", wb, f"和 {wa} 有一段相同（{k} 字），三条要各说各的角度")
    if rows and rows[0][2]:
        wa, sa, ha, na, ka = rows[0]
        for i, (card, olds, old_t) in enumerate(recent):
            ok_name, ok_key = tactic({"formula": old_t}) if old_t else ("", "")
            for old in olds:
                ho = han(old); k = common(ha, ho)
                if k >= RECENT_SAME: add("✗", wa, f"和 {card} 用过的「{old}」连续相同 {k} 字")
                elif i == 0 and len(ha) >= 3 and len(ho) >= 3 and ha[:3] == ho[:3]: add("✗", wa, f"上一篇（{card}）用过的「{old}」开头 3 个字相同")
            if i == 0 and ka and ok_key and ka == ok_key: add("✗", wa, f"上一篇（{card}）的首选就是「{ok_name}」这个打法，换一个打法")
    if v.get("cover") is not None:
        big = cover_big(v)
        if not big: add("✗", "封面", "封面大字没写")
        if len(big) > COVER_LINES: add("✗", "封面", f"封面大字有 {len(big)} 行，最多 {COVER_LINES} 行")
        for n, ln in enumerate(big[:COVER_LINES], 1):
            w = width(ln.strip()) / 2
            if not ln.strip(): add("✗", "封面", f"第 {n} 行是空的")
            elif w > COVER_MAX + 0.5: add("✗", "封面", f"第 {n} 行约 {fmt(w)} 字，超过 {COVER_MAX} 字：「{ln.strip()}」")
    out.sort(key=lambda x: x["level"] != "✗")   # ✗ 排前面
    return out


def summarise(issues):
    """存进 voice.json 的摘要：ok = 没有必须改的。"""
    return {"ok": not any(i["level"] == "✗" for i in issues),
            "bad": [f"{i['where']}：{i['msg']}" for i in issues if i["level"] == "✗"],
            "warn": [f"{i['where']}：{i['msg']}" for i in issues if i["level"] == "⚠"]}
