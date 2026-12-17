#!/usr/bin/env python3
"""对标视频拆解记录：区分 _inbox/对标视频/ 里哪些已拆、哪些是新增待拆，避免重复工作。

记录文件：breakdown/拆解记录.json（可以手看，改状态请用下面的命令）。
按「文件指纹」（大小 + 头尾各 1MB 的 sha1）识别视频，所以改文件名不会被当成新视频。

用法（在 OneDraft 根目录运行）：
  python3 motion/tools/inbox_ledger.py                 扫描 inbox，新视频记为「待拆」，打印清单
  python3 motion/tools/inbox_ledger.py done <文件名> <编号> [--cover <封面文件名>] [--keep]
        标记已拆（拆完入档后），并自动整理：改成规范文件名「日期-平台-编号-标题」，挪进 _inbox/对标视频/已拆/（--keep 不挪不改名）
  python3 motion/tools/inbox_ledger.py tidy            把所有已拆的视频补做整理；跳过的素材挪到 _inbox/素材/
  python3 motion/tools/inbox_ledger.py skip <文件名> [--note <原因>]                 标记跳过（不是对标视频，如测试素材）
  python3 motion/tools/inbox_ledger.py todo <文件名>                                 改回待拆
  python3 motion/tools/inbox_ledger.py json            只输出 JSON（给 Agent 读）

状态：待拆 / 已拆（带编号）/ 跳过 / 待确认（拿不准是不是对标视频，问作者）。
"""
import hashlib, json, re, sys, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "workbench"))   # 目录解析都在 workbench/od_paths.py
import od_paths as OP
ROOT = OP.DATA_ROOT
INBOX = OP.INBOX / "对标视频"
DONE_DIR = INBOX / "已拆"
ASSET_DIR = OP.INBOX / "素材"
PLAT = [("小红书", "xhs"), ("B站", "bili"), ("哔哩", "bili"), ("bilibili", "bili"), ("抖音", "dy"), ("视频号", "sph"), ("YouTube", "yt"), ("快手", "ks")]
LEDGER = OP.BREAKDOWN / "拆解记录.json"
VIDEO = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".flv"}
IMAGE = {".png", ".jpg", ".jpeg", ".webp", ".heic"}
ORDER = ["待拆", "待确认", "已拆", "跳过"]


def today(): return datetime.date.today().isoformat()


def fingerprint(p: Path) -> str:
    size = p.stat().st_size
    h = hashlib.sha1(str(size).encode())
    with p.open("rb") as f:
        h.update(f.read(1 << 20))
        if size > 2 << 20:
            f.seek(-(1 << 20), 2); h.update(f.read())
    return h.hexdigest()[:16]


def load():
    try: return json.loads(LEDGER.read_text(encoding="utf-8"))
    except FileNotFoundError: return {"videos": []}


def save(d):
    d["videos"].sort(key=lambda v: (ORDER.index(v["status"]) if v["status"] in ORDER else 9, v.get("added", ""), v["file"]))
    LEDGER.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def scan(d):
    by_fp = {v["fp"]: v for v in d["videos"]}
    seen = set()
    for p in sorted(INBOX.rglob("*")):
        if p.name.startswith(".") or p.suffix.lower() not in VIDEO or not p.is_file(): continue
        fp = fingerprint(p); seen.add(fp)
        v = by_fp.get(fp)
        if v is None:
            v = {"fp": fp, "file": p.name, "size_mb": round(p.stat().st_size / 1e6, 1), "status": "待拆",
                 "id": "", "cover": "", "note": "", "added": today()}
            d["videos"].append(v); by_fp[fp] = v
        elif v["file"] != p.name:
            v.setdefault("old_names", []).append(v["file"]); v["file"] = p.name
        v["path"] = p.relative_to(INBOX).as_posix()
        v.pop("missing", None)
    for v in d["videos"]:
        if v["fp"] not in seen: v["missing"] = True   # 已从 inbox 移走，记录保留
    used = {v.get("cover") for v in d["videos"]}
    d["unpaired_images"] = sorted(p.name for p in INBOX.iterdir()
                                  if p.is_file() and p.suffix.lower() in IMAGE and p.name not in used)
    return d


def find(d, name):
    hits = [v for v in d["videos"] if v["file"] == name or name in v.get("old_names", [])]
    if not hits:
        hits = [v for v in d["videos"] if name in v["file"]]
    if len(hits) != 1: sys.exit(f"找不到唯一匹配「{name}」的视频（匹配 {len(hits)} 条）")
    return hits[0]


def opt(args, key):
    if key in args:
        i = args.index(key); val = args[i + 1]; del args[i:i + 2]; return val
    return None


def show(d):
    for st in ORDER:
        vs = [v for v in d["videos"] if v["status"] == st]
        if not vs: continue
        print(f"\n【{st}】{len(vs)} 条")
        for v in vs:
            extra = " ".join(x for x in [v.get("id", ""), f"封面:{v['cover']}" if v.get("cover") else "",
                                         v.get("note", ""), "（已不在 inbox）" if v.get("missing") else ""] if x)
            print(f"  - {v['file']}  {v['size_mb']}MB  {extra}")
    if d.get("unpaired_images"):
        print("\n【未配对的图片】（可能是新视频的封面）")
        for n in d["unpaired_images"]: print(f"  - {n}")


def jl(p):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return {}


def canonical(v):
    """规范文件名：日期-平台-编号-标题.扩展名（已经是这个格式的保留原名）。"""
    name = v["file"]; ext = Path(name).suffix.lower()
    if re.match(r"^\d{4}-\d{2}-\d{2}-[a-z]+-[^-]+-.+", name): return name
    bd = OP.BREAKDOWN / (v.get("id") or "_")
    meta = jl(bd / "meta.json"); b = jl(bd / "breakdown.json"); src = b.get("source") or {}
    plat_cn = meta.get("platform") or src.get("platform") or ""
    plat = next((k for c, k in PLAT if c.lower() in plat_cn.lower()), "web")
    url = meta.get("url") or src.get("url") or ""
    m = (re.search(r"(BV[0-9A-Za-z]{10})", name + " " + url) or re.search(r"XHS([0-9a-f]{6,})", name)
         or re.search(r"(?:explore|item)/([0-9a-f]{24})", url))
    nid = (m.group(1)[:12] if m.group(1).startswith("BV") else m.group(1)[:8]) if m else (v.get("id") or "x")
    title = meta.get("title") or src.get("title") or (b.get("title") or {}).get("text") or Path(name).stem
    title = re.sub(r"[\\/:*?\"<>|#\n\r\t]+", " ", title)
    title = "".join(ch for ch in title if ord(ch) < 0x2190 or 0x3000 <= ord(ch) <= 0x9FFF or 0xFF00 <= ord(ch) <= 0xFFEF)   # 去掉 emoji
    title = re.sub(r"\s+", "", title).strip("-_ ")[:30] or (v.get("id") or "未命名")
    date = (v.get("added") or today())[:10]
    return f"{date}-{plat}-{nid}-{title}{ext}"


def move(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and dst.resolve() != src.resolve():
        dst = dst.with_name(dst.stem + "_" + src.stat().st_size.__str__()[-4:] + dst.suffix)
    src.rename(dst); return dst


def archive(v):
    """已拆的视频：改规范名、挪进 已拆/；同名封面图一起挪。"""
    src = INBOX / v.get("path", v["file"])
    if not src.exists(): return False
    new = canonical(v); dst = DONE_DIR / new
    if src.resolve() == dst.resolve(): return False
    old = v["file"]; dst = move(src, dst)
    if dst.name != old: v.setdefault("old_names", []).append(old)
    v["file"] = dst.name; v["path"] = dst.relative_to(INBOX).as_posix()
    c = v.get("cover") or ""
    if c and "/" not in c and (INBOX / c).exists():   # inbox 里的原封面截图跟着视频走
        cd = move(INBOX / c, DONE_DIR / (Path(new).stem + "_封面" + Path(c).suffix.lower())); v["cover"] = cd.name
    print(f"  整理：{old} → 已拆/{dst.name}")
    return True


def main():
    args = sys.argv[1:]
    d = scan(load())
    cmd = args.pop(0) if args else "scan"
    if cmd == "done":
        keep = "--keep" in args
        if keep: args.remove("--keep")
        cover = opt(args, "--cover"); v = find(d, args[0])
        v.update(status="已拆", id=args[1], done=today())
        if cover: v["cover"] = cover
        if not keep: archive(v)
        d = scan(d)
    elif cmd == "tidy":
        for v in d["videos"]:
            if v["status"] == "已拆" and not v.get("missing"): archive(v)
            elif v["status"] == "跳过" and not v.get("missing"):
                src = INBOX / v.get("path", v["file"])
                if src.exists():
                    dst = move(src, ASSET_DIR / src.name); print(f"  素材：{src.name} → _inbox/素材/"); v["note"] = (v.get("note") or "") + "（已挪到 _inbox/素材/）"
        d = scan(d)
    elif cmd == "skip":
        note = opt(args, "--note"); v = find(d, args[0]); v["status"] = "跳过"
        if note: v["note"] = note
    elif cmd == "todo":
        find(d, args[0])["status"] = "待拆"
    elif cmd == "confirm":
        note = opt(args, "--note"); v = find(d, args[0]); v["status"] = "待确认"
        if note: v["note"] = note
    elif cmd not in ("scan", "json", "tidy"):
        sys.exit(__doc__)
    save(d)
    if cmd == "json": print(json.dumps(d, ensure_ascii=False, indent=1))
    else: show(d)


if __name__ == "__main__":
    main()
