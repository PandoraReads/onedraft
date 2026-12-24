"""AI 视频生成统一客户端（支持 OpenAI 兼容 / 火山方舟 Seedance / MiniMax 海螺 / 自定义接口）。

配置保存在 <配置目录>/media_config.json 的 "ai_video" 字段（Key 不进项目文件夹；配置目录见 od_paths.py）：
  {
    "protocol": "openai" | "volc" | "minimax" | "custom",
    "base_url": "https://api.openai.com/v1",
    "key": "...",
    "model": "sora-2",
    "duration": 5
  }
"""
import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

PROVIDER_META = [
    {
        "id": "openai",
        "name": "OpenAI 兼容",
        "default_url": "https://api.openai.com/v1",
        "default_model": "sora-2",
        "key_url": "https://platform.openai.com/api-keys",
        "note": "兼容 OpenAI Videos（/v1/videos）及多数中转接口",
    },
    {
        "id": "volc",
        "name": "火山方舟 Seedance",
        "default_url": "https://ark.cn-beijing.volces.com/api/v3",
        "default_model": "doubao-seedance-1-0-pro-250528",
        "key_url": "https://console.volcengine.com/ark",
        "note": "支持 Seedance 1.0 / 1.5 文生视频（/contents/generations/tasks）",
    },
    {
        "id": "minimax",
        "name": "MiniMax 海螺",
        "default_url": "https://api.minimaxi.com/v1",
        "default_model": "MiniMax-Hailuo-02",
        "key_url": "https://platform.minimaxi.com/user-center/basic-information/interface-key",
        "note": "MiniMax 海螺视频生成（/video_generation）",
    },
    {
        "id": "custom",
        "name": "自定义接口",
        "default_url": "",
        "default_model": "",
        "key_url": "",
        "note": "POST {base_url} 或 {base_url}/videos/generations，自动兼容常见返回字段",
    },
]

DEFAULTS = {
    "protocol": "openai",
    "base_url": "https://api.openai.com/v1",
    "model": "sora-2",
    "duration": 5,
}


class AIVideoError(RuntimeError):
    pass


def _join(base, path):
    b = (base or "").rstrip("/")
    p = "/" + (path or "").lstrip("/")
    if b.endswith(p):
        return b
    return b + p


def _req_json(url, method="GET", body=None, headers=None, timeout=60):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    hdr = {"User-Agent": "OneDraft/1.0", **(headers or {})}
    if data is not None:
        hdr.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=hdr, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        raw = ""
        try:
            raw = e.read().decode("utf-8", errors="replace")[:400]
        except Exception:
            pass
        raise AIVideoError(f"AI 视频接口返回 HTTP {e.code}：{raw or e.reason}")
    except AIVideoError:
        raise
    except Exception as e:
        raise AIVideoError(f"连接 AI 视频接口失败：{e}")


def _download(url, out_path, headers=None, timeout=180):
    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "OneDraft/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r, open(out, "wb") as f:
            total = 0
            while True:
                chunk = r.read(1 << 16)
                if not chunk:
                    break
                total += len(chunk)
                if total > 250 * 1024 * 1024:
                    raise AIVideoError("生成的视频文件超过 250MB，已中止下载")
                f.write(chunk)
    except AIVideoError:
        raise
    except Exception as e:
        raise AIVideoError(f"下载生成的视频失败：{e}")
    if not out.exists() or out.stat().st_size < 1024:
        raise AIVideoError("下载到的视频文件为空或损坏")
    return out


def _extract_video_url(obj):
    if not isinstance(obj, dict):
        return ""
    for k in ("video_url", "download_url", "url", "output_url"):
        v = obj.get(k)
        if isinstance(v, str) and v.startswith(("http://", "https://")):
            return v
    for k in ("content", "output", "result", "data", "video"):
        sub = obj.get(k)
        if isinstance(sub, dict):
            u = _extract_video_url(sub)
            if u:
                return u
        elif isinstance(sub, list):
            for item in sub:
                u = _extract_video_url(item)
                if u:
                    return u
    return ""


def _aspect_size(aspect, protocol):
    portrait = str(aspect or "9x16").startswith("9")
    if protocol == "volc":
        return "9:16" if portrait else "16:9"
    return "720x1280" if portrait else "1280x720"


def _check_cfg(cfg):
    key = (cfg.get("key") or "").strip()
    base = (cfg.get("base_url") or "").strip()
    model = (cfg.get("model") or "").strip()
    proto = (cfg.get("protocol") or "openai").strip().lower()
    if not key:
        raise AIVideoError("还没填 AI 视频 API Key：请到「常用设置 → 素材与配音 → AI 视频生成」里填写")
    if not base:
        raise AIVideoError("还没填 AI 视频 Base URL")
    if not model and proto != "custom":
        raise AIVideoError("还没填 AI 视频模型名（Model）")
    return key, base, model, proto


def test_connection(cfg):
    """轻量连通性检查（不触发计费生成）。"""
    key, base, model, proto = _check_cfg(cfg or {})
    hdr = {"Authorization": f"Bearer {key}"}
    if proto in ("openai", "volc"):
        url = _join(base, "/models")
        try:
            j = _req_json(url, "GET", headers=hdr, timeout=15)
            n = len(j.get("data") or []) if isinstance(j, dict) else 0
            return {"ok": True, "msg": f"连通正常（获取到 {n} 个模型）" if n else "连通正常（鉴权通过）"}
        except AIVideoError as e:
            msg = str(e)
            if "HTTP 401" in msg or "HTTP 403" in msg:
                raise AIVideoError("API Key 无效或没有权限：" + msg)
            if "HTTP 404" in msg:
                return {"ok": True, "msg": "地址可达（该接口未开放 /models，实际生成时验证）"}
            raise
    return {"ok": True, "msg": "配置已保存（该协议不支持免计费测连，首次点击「生成 AI 视频」时验证）"}


def generate_video(prompt, aspect="9x16", duration=None, out_path=None, cfg=None, timeout_sec=240):
    """调用已配置的 AI 视频生成接口，轮询并下载 mp4 到 out_path。"""
    prompt = (prompt or "").strip()
    if not prompt:
        raise AIVideoError("提示词不能为空")
    cfg = cfg or {}
    key, base, model, proto = _check_cfg(cfg)
    dur = int(duration or cfg.get("duration") or 5)
    dur = max(2, min(15, dur))
    hdr = {"Authorization": f"Bearer {key}"}
    deadline = time.time() + timeout_sec

    if proto == "openai":
        create_url = _join(base, "/videos")
        payload = {
            "model": model,
            "prompt": prompt,
            "size": _aspect_size(aspect, proto),
            "seconds": str(dur),
        }
        r = _req_json(create_url, "POST", payload, headers=hdr, timeout=60)
        direct_url = _extract_video_url(r)
        if direct_url:
            _download(direct_url, out_path)
            return {"ok": True, "protocol": proto, "model": model, "duration": dur}
        tid = r.get("id") or (r.get("data") or {}).get("id")
        if not tid:
            raise AIVideoError(f"创建任务成功但没返回任务 ID：{str(r)[:200]}")
        poll_url = _join(base, f"/videos/{urllib.parse.quote(str(tid))}")
        while time.time() < deadline:
            time.sleep(3)
            st = _req_json(poll_url, "GET", headers=hdr, timeout=30)
            status = str(st.get("status") or "").lower()
            if status in ("completed", "succeeded", "success", "done"):
                u = _extract_video_url(st)
                if u:
                    _download(u, out_path)
                else:
                    _download(_join(base, f"/videos/{urllib.parse.quote(str(tid))}/content"), out_path, headers=hdr)
                return {"ok": True, "protocol": proto, "model": model, "duration": dur, "task_id": tid}
            if status in ("failed", "error", "cancelled", "canceled"):
                raise AIVideoError(f"AI 视频生成失败：{st.get('error') or st.get('message') or status}")
        raise AIVideoError(f"AI 视频生成超时（>{timeout_sec}s），任务 ID：{tid}")

    if proto == "volc":
        create_url = _join(base, "/contents/generations/tasks")
        ratio = _aspect_size(aspect, proto)
        payload = {
            "model": model,
            "content": [{"type": "text", "text": f"{prompt} --ratio {ratio} --dur {dur}"}],
        }
        r = _req_json(create_url, "POST", payload, headers=hdr, timeout=60)
        tid = r.get("id") or (r.get("data") or {}).get("id")
        if not tid:
            raise AIVideoError(f"火山方舟未返回任务 ID：{str(r)[:200]}")
        poll_url = _join(base, f"/contents/generations/tasks/{urllib.parse.quote(str(tid))}")
        while time.time() < deadline:
            time.sleep(3)
            st = _req_json(poll_url, "GET", headers=hdr, timeout=30)
            status = str(st.get("status") or "").lower()
            if status in ("succeeded", "completed", "success"):
                u = _extract_video_url(st)
                if not u:
                    raise AIVideoError(f"任务已完成但未找到视频 URL：{str(st)[:200]}")
                _download(u, out_path)
                return {"ok": True, "protocol": proto, "model": model, "duration": dur, "task_id": tid}
            if status in ("failed", "expired", "cancelled", "error"):
                raise AIVideoError(f"火山方舟生成失败：{st.get('error') or status}")
        raise AIVideoError(f"火山方舟生成超时（>{timeout_sec}s），任务 ID：{tid}")

    if proto == "minimax":
        create_url = _join(base, "/video_generation")
        payload = {"model": model, "prompt": prompt}
        r = _req_json(create_url, "POST", payload, headers=hdr, timeout=60)
        tid = r.get("task_id") or (r.get("data") or {}).get("task_id")
        if not tid:
            raise AIVideoError(f"MiniMax 未返回 task_id：{str(r)[:200]}")
        poll_url = _join(base, "/query/video_generation") + "?task_id=" + urllib.parse.quote(str(tid))
        while time.time() < deadline:
            time.sleep(4)
            st = _req_json(poll_url, "GET", headers=hdr, timeout=30)
            status = str(st.get("status") or "").lower()
            if status in ("success", "succeeded", "completed"):
                fid = st.get("file_id")
                if fid:
                    fr = _req_json(_join(base, "/files/retrieve") + "?file_id=" + urllib.parse.quote(str(fid)), "GET", headers=hdr, timeout=30)
                    u = ((fr.get("file") or {}).get("download_url")) or _extract_video_url(fr)
                else:
                    u = _extract_video_url(st)
                if not u:
                    raise AIVideoError(f"MiniMax 任务完成但没拿到下载链接：{str(st)[:200]}")
                _download(u, out_path)
                return {"ok": True, "protocol": proto, "model": model, "duration": dur, "task_id": tid}
            if status in ("fail", "failed", "error"):
                raise AIVideoError(f"MiniMax 视频生成失败：{st.get('base_resp') or status}")
        raise AIVideoError(f"MiniMax 视频生成超时（>{timeout_sec}s），task_id：{tid}")

    # custom: 通用 POST {base_url} 或 {base_url}/videos/generations
    create_url = base if "/video" in base.lower() else _join(base, "/videos/generations")
    payload = {"prompt": prompt, "aspect_ratio": "9:16" if str(aspect or "9x16").startswith("9") else "16:9", "duration": dur}
    if model:
        payload["model"] = model
    r = _req_json(create_url, "POST", payload, headers=hdr, timeout=90)
    u = _extract_video_url(r)
    if u:
        _download(u, out_path)
        return {"ok": True, "protocol": proto, "model": model, "duration": dur}
    tid = r.get("id") or r.get("task_id") or (r.get("data") or {}).get("id") or (r.get("data") or {}).get("task_id")
    if not tid:
        raise AIVideoError(f"自定义接口未返回视频 URL 或任务 ID：{str(r)[:220]}")
    poll_url = _join(create_url, f"/{urllib.parse.quote(str(tid))}")
    while time.time() < deadline:
        time.sleep(3)
        st = _req_json(poll_url, "GET", headers=hdr, timeout=30)
        u = _extract_video_url(st)
        status = str(st.get("status") or (st.get("data") or {}).get("status") or "").lower()
        if u and status in ("", "completed", "succeeded", "success", "done"):
            _download(u, out_path)
            return {"ok": True, "protocol": proto, "model": model, "duration": dur, "task_id": tid}
        if status in ("failed", "error", "cancelled"):
            raise AIVideoError(f"自定义接口生成失败：{st.get('error') or st.get('message') or status}")
    raise AIVideoError(f"自定义接口生成超时（>{timeout_sec}s），任务 ID：{tid}")
