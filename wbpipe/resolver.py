"""主页链接解析：粘贴链接 → 平台 + UID + 账号公开信息。

只取公开可见信息，不猜、不编。拉不到昵称就留空，让用户在工作台补全。
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from typing import Any
from urllib.parse import parse_qs, urlparse

from wbpipe.adapters import MOBILE_UA, _curl_text


class ResolveError(RuntimeError):
    pass


def _http_json(url: str, referer: str, timeout: int = 20) -> dict:
    raw = _curl_text(url, referer, timeout, ua="Mozilla/5.0")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ResolveError(f"接口返回不是 JSON: {exc}") from exc


def resolve_bilibili(url: str) -> dict:
    m = re.search(r"space\.bilibili\.com/(\d+)", url)
    if not m:
        raise ResolveError("B站链接里找不到数字 UID（应为 space.bilibili.com/<数字>）")
    uid = m.group(1)
    info: dict[str, Any] = {}
    try:
        d = _http_json(f"https://api.bilibili.com/x/web-interface/card?mid={uid}&photo=false",
                       "https://space.bilibili.com/")
        card = (d.get("data") or {}).get("card") or {}
        info = {
            "name": str(card.get("name") or ""),
            "avatar": str(card.get("face") or ""),
            "followers": (d.get("data") or {}).get("follower"),
            "bio": str(card.get("sign") or ""),
        }
    except Exception as exc:
        info = {"name": "", "note": f"公开信息拉取失败: {str(exc)[:100]}"}
    return {
        "platform": "bilibili", "user_id": uid,
        "name": info.get("name", ""),
        "profile_url": f"https://space.bilibili.com/{uid}/video",
        "avatar": info.get("avatar", ""), "followers": info.get("followers"),
        "bio": info.get("bio", ""), "note": info.get("note", ""),
        "extra": {"source": "link_resolve"},
    }


def resolve_xhs(url: str) -> dict:
    q = parse_qs(urlparse(url).query)
    token = (q.get("xsec_token") or [""])[0]
    m = re.search(r"/user/profile/([0-9a-fA-F]{20,32})", url)
    if not m:
        raise ResolveError("小红书链接里找不到用户 ID（应为 /user/profile/<id>）")
    uid = m.group(1)
    profile_url = url
    name, note = "", ""
    try:
        html = _curl_text(profile_url, "https://www.xiaohongshu.com/", 25)
        title = re.search(r"<title>([^<]*)</title>", html, re.I)
        t = title.group(1).strip() if title else ""
        if "@" in t and "个人主页" in t:
            name = t.split("@", 1)[1].split("的", 1)[0].strip()
        elif "验证" in t or t in ("小红书", "rednote (小红书) - global lifestyle hub"):
            note = "主页返回通用/验证页，昵称待补充"
    except Exception as exc:
        note = f"主页信息拉取失败: {str(exc)[:100]}"
    return {
        "platform": "xhs", "user_id": uid,
        "name": name, "profile_url": profile_url,
        "avatar": "", "followers": None, "bio": "", "note": note,
        "extra": {"xsec_token": token, "source": "link_resolve"},
    }


def resolve_link(url: str) -> dict:
    url = url.strip()
    if not url:
        raise ResolveError("链接为空")
    if "space.bilibili.com" in url:
        return resolve_bilibili(url)
    if "xiaohongshu.com" in url or "rednote.com" in url or "xhslink.com" in url:
        if "xhslink.com" in url:
            # 短链需要跟随跳转拿最终主页 URL
            p = subprocess.run(
                ["curl", "-sS", "-L", "--ipv4", "--max-time", "30", "-A", MOBILE_UA,
                 "-o", os.devnull, "-w", "%{url_effective}", url],
                capture_output=True, timeout=40,
            )
            final = p.stdout.decode("utf-8", "ignore").strip()
            if "/user/profile/" not in final:
                raise ResolveError("小红书短链没有跳到用户主页（可能分享的是笔记而非博主主页）")
            return resolve_xhs(final)
        return resolve_xhs(url)
    raise ResolveError("不认识的平台，目前支持：B站 space.bilibili.com、小红书 user/profile")
