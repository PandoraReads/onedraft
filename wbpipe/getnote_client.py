"""通过本地 MCP 代理调用得到大脑（getnote），实现小红书图文正文/配图自动抓取。

原理：WorkBuddy 把 MCP 服务器聚合到 http://127.0.0.1:50002/mcp，
凭 CODEBUDDY_MCP_CONFIG 里的 Authorization 头即可从本地 Python 直连。
这样工作台按钮就能全自动补正文，不再需要 agent 中转。
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.request

DEFAULT_URL = "http://127.0.0.1:50002/mcp"


class GetnoteError(RuntimeError):
    pass


def _config() -> tuple[str, dict]:
    raw = os.environ.get("CODEBUDDY_MCP_CONFIG", "")
    if not raw:
        raise GetnoteError("缺少 CODEBUDDY_MCP_CONFIG，无法连接 MCP 代理")
    cfg = json.loads(raw)
    proxy = (cfg.get("mcpServers") or {}).get("connector-proxy") or {}
    return proxy.get("url", DEFAULT_URL), proxy.get("headers") or {}


class GetnoteClient:
    def __init__(self, timeout: int = 90):
        self.url, self.headers = _config()
        self.timeout = timeout
        self._session: str | None = None

    def _parse(self, raw: str) -> dict:
        payloads = [ln[5:].strip() for ln in raw.splitlines() if ln.startswith("data:")]
        text = payloads[-1] if payloads else raw
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # 有些响应是纯 SSE 且只有 event 行，或空体会话确认
            return {"_raw": text}

    def _post(self, body: dict) -> dict:
        h = {"Content-Type": "application/json",
             "Accept": "application/json, text/event-stream", **self.headers}
        if self._session:
            h["Mcp-Session-Id"] = self._session
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), headers=h, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                self._session = resp.headers.get("Mcp-Session-Id") or self._session
                return self._parse(resp.read().decode("utf-8", "ignore"))
        except Exception as exc:
            raise GetnoteError(f"MCP 代理不可用: {exc}") from exc

    def _init(self):
        if self._session:
            return
        self._post({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                               "clientInfo": {"name": "media-workbench", "version": "1.0"}}})
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def call(self, tool: str, args: dict) -> dict:
        self._init()
        d = self._post({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                        "params": {"name": tool, "arguments": args}})
        if "error" in d:
            raise GetnoteError(f"{tool} 错误: {str(d['error'])[:200]}")
        result = d.get("result") or {}
        contents = [c.get("text", "") for c in result.get("content") or []
                    if isinstance(c, dict) and c.get("type") == "text"]
        text = "\n".join(contents)
        if result.get("isError"):
            raise GetnoteError(f"{tool} 返回错误: {text[:300]}")
        try:
            return json.loads(text)
        except Exception:
            return {"_text": text}

    def fetch_note(self, link_url: str, wait_sec: int = 90) -> dict:
        """把小红书链接存成得到大脑笔记并读回正文+配图。"""
        req_id = f"wb-{int(time.time())}-{abs(hash(link_url)) % 100000}"
        created = self.call("getnote_save_note", {
            "note_type": "link", "link_url": link_url, "client_request_id": req_id,
        })
        tasks = created.get("tasks") or []
        if not tasks:
            raise GetnoteError(f"得到大脑没有返回任务: {str(created)[:200]}")
        task_id = tasks[0].get("task_id")
        note_id = tasks[0].get("note_id")
        deadline = time.time() + wait_sec
        while time.time() < deadline:
            prog = self.call("getnote_get_note_task_progress", {"task_id": task_id})
            status = prog.get("status")
            note_id = prog.get("note_id") or note_id
            if status == "success":
                break
            if status in ("failed", "error"):
                raise GetnoteError(f"得到大脑解析失败: {str(prog)[:200]}")
            time.sleep(3)
        if not note_id:
            raise GetnoteError("得到大脑未返回 note_id")
        # 读原文 + 完整笔记（图片在 get_note 里）
        original = self.call("getnote_get_note_original", {"id": str(note_id)})
        detail = self.call("getnote_get_note", {"id": str(note_id)})
        body = original.get("original") or ""
        image_urls = _extract_images(body)
        title = detail.get("title") or original.get("title") or ""
        return {"note_id": note_id, "title": title, "body": _strip_images(body),
                "images": image_urls, "raw": detail}


IMG_RE = re.compile(r"!\[[^\]]*\]\((https?://[^\s)]+)\)")


def _extract_images(text: str) -> list[str]:
    return IMG_RE.findall(text or "")


def _strip_images(text: str) -> str:
    return IMG_RE.sub("", text or "").strip()


def available() -> tuple[bool, str]:
    try:
        c = GetnoteClient(timeout=20)
        c._init()
        return True, "MCP 代理可用"
    except Exception as exc:
        return False, str(exc)[:160]
