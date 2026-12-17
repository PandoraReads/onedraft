"""AI 封面：调 OpenAI 兼容的图片生成接口（/images/generations），每条提示词出一张图。

配置：配置目录里 media_config.json 的 "image"（设置页「素材与配音 → AI 封面」里填）：
  {"key": "...", "base_url": "https://api.openai.com/v1", "model": "gpt-image-1"}
任务：<配置目录>/covers/jobs/<任务名>.json   {"items": [{"id": "v1", "size": "1024x1536", "prompt": "…"}, …]}
产出：<配置目录>/covers/out/<任务名>/<序号>_<id>.png（已存在的图不重做）+ log_<时间>.json
"""
import base64, json, os, sys, time, urllib.request, urllib.error
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

COVERS = OP.CONF_DIR / "covers"


def cfg():
    try: c = (json.loads((OP.CONF_DIR / "media_config.json").read_text(encoding="utf-8")) or {}).get("image") or {}
    except Exception: c = {}
    c.setdefault("base_url", "https://api.openai.com/v1"); c.setdefault("model", "gpt-image-1")
    return c, c.get("key") or os.environ.get("OPENAI_API_KEY") or ""


def run_job(job_path, on_progress=None):
    """跑一个封面任务。没配 Key 时报错，告诉用户去哪里填。返回 (生成的图, 每条的结果)。"""
    c, key = cfg()
    if not key: raise RuntimeError("还没配置生图接口：到「常用设置 → 素材与配音 → AI 封面」填 Key（OpenAI 兼容的图片接口）")
    jp = Path(job_path); job = json.loads(jp.read_text(encoding="utf-8"))
    out = jp.parent.parent / "out" / jp.stem; out.mkdir(parents=True, exist_ok=True)
    model = job.get("model") or c["model"]
    items = [x for x in (job.get("items") or []) if x.get("prompt")]
    log = []
    for i, it in enumerate(items, 1):
        f = out / f"{i}_{it['id']}.png"
        if f.exists(): continue
        if on_progress: on_progress(f"AI 正在画封面 {i}/{len(items)}")
        body = json.dumps({"model": it.get("model") or model, "prompt": it["prompt"], "n": 1, "size": it.get("size") or "1024x1536"}).encode()
        req = urllib.request.Request(f"{c['base_url'].rstrip('/')}/images/generations", data=body, method="POST",
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        t = time.time()
        try:
            with urllib.request.urlopen(req, timeout=300) as r: resp = json.loads(r.read())
            d = (resp.get("data") or [{}])[0]
            if d.get("b64_json"): f.write_bytes(base64.b64decode(d["b64_json"]))
            else:
                with urllib.request.urlopen(d["url"], timeout=120) as r: f.write_bytes(r.read())
            log.append({"id": it["id"], "ok": True, "sec": round(time.time() - t, 1), "file": f.name})
        except urllib.error.HTTPError as e:
            log.append({"id": it["id"], "ok": False, "code": e.code, "error": e.read().decode("utf-8", "replace")[:300]})
        except Exception as e:
            log.append({"id": it["id"], "ok": False, "error": str(e)[:300]})
    (out / f"log_{time.strftime('%m%d-%H%M%S')}.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    return sorted(out.glob("*.png")), log


if __name__ == "__main__":
    print(json.dumps(run_job(sys.argv[1])[1], ensure_ascii=False, indent=1))
