#!/usr/bin/env python3
"""从剪映本机资源库（只读复制）读「人物特效」（effect_type 8），合并进 motion/catalog/jianying_assets.json 的「人物特效」。
工作台刷新剪映素材时也会写这一类；这个脚本给命令行 / 没开工作台时用。
用法：python3 motion/tools/jy_face_effects.py <ressdk_db 目录>"""
import sys, os, glob, json, shutil, sqlite3, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
src = sys.argv[1]; items = {}
def walk(o):
    if isinstance(o, dict):
        ca = o.get("common_attr")
        if isinstance(ca, dict) and str(ca.get("effect_type")) == "8":
            eid = str(ca.get("effect_id") or ca.get("id") or "")
            try: sx = json.loads(ca.get("sdk_extra") or "{}") if isinstance(ca.get("sdk_extra"), str) else (ca.get("sdk_extra") or {})
            except Exception: sx = {}
            it = {"id": eid, "title": ca.get("title") or "", "vip": '"is_vip":true' in str(ca.get("business_info", "")) or '"is_vip":true' in str(ca.get("extra", "")), "md5": ca.get("md5") or ""}
            if ca.get("third_resource_id_str"): it["res"] = str(ca["third_resource_id_str"])
            ps = (sx.get("setting") or {}).get("effect_adjust_params") or []
            if ps: it["params"] = [[p.get("effect_key"), p.get("default", 0), p.get("min", 0), p.get("max", 1)] for p in ps if p.get("effect_key")]
            if eid: items[eid] = it
            return
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
for db in glob.glob(os.path.join(src, "*", "rp.db")):
    tmp = tempfile.mkdtemp()
    try:
        for f in glob.glob(db + "*"): shutil.copy(f, tmp)
        c = sqlite3.connect(os.path.join(tmp, "rp.db"))
        for (b,) in c.execute("select response_body from http_cache where response_body like '%\"effect_type\":8%'"):
            try: walk(json.loads(b if isinstance(b, str) else b.decode("utf-8", "ignore")))
            except Exception: pass
        c.close()
    finally: shutil.rmtree(tmp, ignore_errors=True)
f = os.path.join(ROOT, "motion/catalog/jianying_assets.json")
cat = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
cat["人物特效"] = sorted(items.values(), key=lambda x: x["title"])
json.dump(cat, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("人物特效", len(items), "个")
