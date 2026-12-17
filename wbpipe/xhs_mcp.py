"""小红书 MCP 客户端（走 BitBrowser 登录态）。

服务端：xiaohongshu-mcp，默认 http://127.0.0.1:18060/mcp
用登录态拿账号主页笔记列表和笔记级 xsec_token，再交给 xhs_fetch.py 下载。

设计原则：
- 服务不可用 / 未登录时不抛异常到流水线，返回可用状态由调用方决定降级。
- 每次 tool call 独立初始化会话，避免服务端状态串扰。
- user_profile 在未登录时可能把服务端打崩，必须先 check_login。
"""
from __future__ import annotations

import json
import re
import urllib.request
from typing import Any

DEFAULT_MCP_URL = "http://127.0.0.1:18060/mcp"


class McpError(RuntimeError):
    pass


class XhsMcp:
    def __init__(self, url: str = DEFAULT_MCP_URL, timeout: int = 60):
        self.url = url
        self.timeout = timeout

    def _post(self, body: dict, session: str | None = None) -> tuple[str | None, str]:
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if session:
            headers["Mcp-Session-Id"] = session
        req = urllib.request.Request(
            self.url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            raw = resp.read().decode("utf-8", "ignore")
            sid = resp.headers.get("Mcp-Session-Id")
        # SSE 格式：取最后一个 data: 行
        if "\ndata:" in raw or raw.startswith("data:"):
            payloads = [ln[5:].strip() for ln in raw.splitlines() if ln.startswith("data:")]
            raw = payloads[-1] if payloads else raw
        return sid, raw

    def call(self, name: str, args: dict | None = None) -> Any:
        """初始化会话 -> 调用工具 -> 返回解析后的内容。"""
        try:
            sid, raw = self._post({
                "jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                           "clientInfo": {"name": "media-workbench", "version": "1.0"}},
            })
            self._post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
            _, raw = self._post({
                "jsonrpc": "2.0", "id": 2, "method": "tools/call",
                "params": {"name": name, "arguments": args or {}},
            }, sid)
            data = json.loads(raw)
        except Exception as exc:
            raise McpError(f"MCP {name} 不可用: {exc}") from exc
        if "error" in data:
            raise McpError(f"MCP {name} 错误: {str(data['error'])[:200]}")
        result = data.get("result") or {}
        contents = result.get("content") or []
        texts = [c.get("text", "") for c in contents if isinstance(c, dict) and c.get("type") == "text"]
        text = "\n".join(texts)
        if result.get("isError"):
            raise McpError(f"MCP {name} 返回错误: {text[:300]}")
        return _parse_text(text)

    def available(self) -> tuple[bool, str]:
        """返回 (服务可用且已登录, 说明)。"""
        try:
            status = self.call("check_login_status")
        except McpError as exc:
            return False, str(exc)
        text = json.dumps(status, ensure_ascii=False) if not isinstance(status, str) else status
        if "未登录" in text or "not logged" in text.lower():
            return False, "小红书 MCP 未登录（需打开 BitBrowser 并在其中登录小红书）"
        if "登录" in text or "logged" in text.lower():
            return True, "已登录"
        return False, f"登录状态未知: {text[:120]}"

    def user_profile(self, user_id: str, xsec_token: str = "") -> Any:
        args = {"user_id": str(user_id)}
        if xsec_token:
            args["xsec_token"] = xsec_token
        return self.call("user_profile", args)

    def feed_detail(self, feed_id: str, xsec_token: str = "") -> Any:
        args = {"feed_id": str(feed_id)}
        if xsec_token:
            args["xsec_token"] = xsec_token
        return self.call("get_feed_detail", args)


def _parse_text(text: str) -> Any:
    """MCP 文本可能是 JSON、带前缀的 JSON、或纯文本。"""
    if not text:
        return {}
    try:
        return json.loads(text)
    except Exception:
        pass
    m = re.search(r"[\{\[][\s\S]*[\}\]]", text)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass
    return text
