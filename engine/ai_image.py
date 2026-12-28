"""AI 图片生成客户端（复用工作台现有的封面生图 API 配置）。

配置优先级：
  1. ~/.opencut/media_config.json 的 "ai_image" 字段（可选覆盖）
  2. ~/.opencut/openai.env（与封面生图 gpt_cover.py 共用 OPENAI_API_KEY / OPENAI_BASE_URL）
  3. 环境变量 OPENAI_API_KEY / OPENAI_BASE_URL
"""
import base64
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

_WB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workbench")
if _WB not in sys.path: sys.path.insert(0, _WB)
import od_paths as OP


class AIImageError(RuntimeError):
    pass


def _read_openai_env():
    e = {}
    p = OP.CONF_DIR / "openai.env"
    if not p.exists():
        p = pathlib.Path.home() / ".opencut" / "openai.env"
    if p.exists():
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if "=" in s and not s.startswith("#"):
                k, v = s.split("=", 1)
                k = k.strip().removeprefix("export ").strip()
                e[k] = v.strip().strip('"').strip("'")
    return e


def resolve_config(cfg=None):
    c = dict(cfg or {})
    env = _read_openai_env()
    c_key = (c.get("key") or "").strip()
    env_os_key = (os.environ.get("OPENAI_API_KEY") or "").strip()
    env_file_key = (env.get("OPENAI_API_KEY") or "").strip()
    key = c_key or env_os_key or env_file_key
    source = "media_config" if c_key else ("env" if env_os_key else ("openai_env" if env_file_key else ""))
    base = (c.get("base_url") or os.environ.get("OPENAI_BASE_URL") or env.get("OPENAI_BASE_URL") or "https://oraapi.ai/v1").strip().rstrip("/")
    model = (c.get("model") or os.environ.get("OPENAI_IMAGE_MODEL") or env.get("OPENAI_IMAGE_MODEL") or "gpt-image-2.5").strip()
    return {"key": key, "base_url": base, "model": model, "source": source, "env_key": env_os_key or env_file_key}


def is_ready(cfg=None):
    r = resolve_config(cfg)
    return bool(r["key"] and r["base_url"])


def test_connection(cfg=None):
    """轻量连通性检查（不触发计费生图）。"""
    r = resolve_config(cfg)
    if not r["key"]:
        raise AIImageError("还没填生图 API Key：请到「常用设置 → 素材与配音 → AI 图片生成」里填写")
    if not r["base_url"]:
        raise AIImageError("还没填生图 Base URL")
    url = r["base_url"].rstrip("/") + "/models"
    req = urllib.request.Request(
        url,
        method="GET",
        headers={"Authorization": f"Bearer {r['key']}", "User-Agent": "OneDraft/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            j = json.loads(raw) if raw.strip() else {}
            n = len(j.get("data") or []) if isinstance(j, dict) else 0
            return {"ok": True, "msg": f"连通正常（获取到 {n} 个模型，当前生图模型：{r['model']}）" if n else f"连通正常（鉴权通过，当前生图模型：{r['model']}）"}
    except urllib.error.HTTPError as e:
        raw = ""
        try:
            raw = e.read().decode("utf-8", errors="replace")[:300]
        except Exception:
            pass
        if e.code in (401, 403):
            raise AIImageError(f"API Key 无效或没有权限（HTTP {e.code}）：{raw or e.reason}")
        if e.code == 404:
            return {"ok": True, "msg": f"地址可达（该接口未开放 /models，实际生图时验证；模型：{r['model']}）"}
        raise AIImageError(f"生图接口返回 HTTP {e.code}：{raw or e.reason}")
    except Exception as e:
        raise AIImageError(f"连接生图接口失败：{e}")


def size_for_aspect(aspect):
    a = str(aspect or "9x16").lower()
    if a.startswith("16"):
        return "1536x1024"
    if a in ("1x1", "1:1"):
        return "1024x1024"
    return "1024x1536"


def _endpoint(base):
    b = (base or "").rstrip("/")
    if b.endswith("/images/generations"):
        return b
    return b + "/images/generations"


def generate_image(prompt, aspect="9x16", out_path=None, cfg=None, timeout=180):
    r = resolve_config(cfg)
    if not r["key"]:
        raise AIImageError("未找到生图 API Key（请在「常用设置 → 素材与配音 → AI 图片生成」或配置目录 openai.env 中配置）")
    size = size_for_aspect(aspect)
    body = json.dumps({
        "model": r["model"],
        "prompt": prompt,
        "n": 1,
        "size": size,
    }).encode("utf-8")
    req = urllib.request.Request(
        _endpoint(r["base_url"]),
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {r['key']}",
            "Content-Type": "application/json",
            "User-Agent": "OneDraft/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        raw = ""
        try:
            raw = e.read().decode("utf-8", errors="replace")[:400]
        except Exception:
            pass
        raise AIImageError(f"AI 生图接口返回 HTTP {e.code}：{raw or e.reason}")
    except Exception as e:
        raise AIImageError(f"调用 AI 生图接口失败：{e}")

    items = data.get("data") or []
    if not items:
        raise AIImageError("AI 生图接口未返回图片数据")
    item = items[0]
    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if item.get("b64_json"):
        out.write_bytes(base64.b64decode(item["b64_json"]))
    elif item.get("url"):
        try:
            img_req = urllib.request.Request(item["url"], headers={"User-Agent": "OneDraft/1.0"})
            with urllib.request.urlopen(img_req, timeout=120) as ir:
                out.write_bytes(ir.read())
        except Exception as e:
            raise AIImageError(f"下载生成图片失败：{e}")
    else:
        raise AIImageError("AI 生图返回中缺少 b64_json 或 url")
    return {"path": str(out), "model": r["model"], "size": size, "revised_prompt": item.get("revised_prompt", "")}
