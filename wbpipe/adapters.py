"""账号主页发现适配器。

设计原则：只返回页面上真实出现的数据。抓不到就抛出带原因的异常，
由 runner 记入 runs / accounts.last_error，绝不编造视频。
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse

MOBILE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1"
)


class DiscoveryError(RuntimeError):
    pass


@dataclass
class RawVideo:
    platform: str
    note_id: str
    title: str = ""
    description: str = ""
    note_type: str = ""
    author_name: str = ""
    author_id: str = ""
    published_at: str | None = None
    source_url: str = ""
    cover_url: str = ""
    likes: int = 0
    collects: int = 0
    comments: int = 0
    shares: int = 0
    extra: dict[str, Any] | None = None

    def as_dict(self) -> dict:
        return {
            "platform": self.platform, "note_id": self.note_id, "title": self.title,
            "description": self.description, "note_type": self.note_type,
            "author_name": self.author_name, "author_id": self.author_id,
            "published_at": self.published_at, "source_url": self.source_url,
            "cover_url": self.cover_url, "likes": self.likes, "collects": self.collects,
            "comments": self.comments, "shares": self.shares, "extra": self.extra or {},
        }


def _curl_text(url: str, referer: str, timeout: int = 30, ua: str = MOBILE_UA) -> str:
    cmd = [
        "curl", "-sS", "-L", "--ipv4", "--compressed", "--max-time", str(timeout),
        "-A", ua, "-H", f"Referer: {referer}",
        "-H", "Accept-Language: zh-CN,zh;q=0.9",
        "-w", "\n__HTTP_CODE__%{http_code}",
        url,
    ]
    p = subprocess.run(cmd, capture_output=True, timeout=timeout + 10)
    if p.returncode != 0:
        raise DiscoveryError(f"curl 失败: {p.stderr.decode('utf-8', 'ignore')[:200]}")
    text = p.stdout.decode("utf-8", "ignore")
    m = re.search(r"\n__HTTP_CODE__(\d{3})\s*$", text)
    code = int(m.group(1)) if m else 0
    if code >= 400:
        raise DiscoveryError(f"主页 HTTP {code}")
    return re.sub(r"\n__HTTP_CODE__\d{3}\s*$", "", text)


def _js_undefined_to_null(src: str) -> str:
    """只替换字符串外的 undefined，避免破坏正文。"""
    out, i, n, in_str, quote, esc = [], 0, len(src), False, "", False
    while i < n:
        ch = src[i]
        if in_str:
            out.append(ch)
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == quote:
                in_str = False
            i += 1
            continue
        if ch in ('"', "'"):
            in_str, quote = True, ch
            out.append(ch)
            i += 1
            continue
        if src.startswith("undefined", i) and (i == 0 or not (src[i-1].isalnum() or src[i-1] in "_$")):
            out.append("null")
            i += 9
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def extract_initial_state(html: str) -> dict:
    m = re.search(r"window\.__INITIAL_STATE__\s*=\s*(\{.*?\})\s*</script>", html, re.S)
    if not m:
        m = re.search(r"window\.__INITIAL_STATE__\s*=\s*(\{.*)", html, re.S)
    if not m:
        raise DiscoveryError("主页没有 __INITIAL_STATE__（可能触发登录/验证）")
    raw = m.group(1).split("</script>")[0].strip().rstrip(";")
    try:
        return json.loads(_js_undefined_to_null(raw))
    except json.JSONDecodeError as exc:
        raise DiscoveryError(f"__INITIAL_STATE__ 解析失败: {exc}") from exc


def _as_int(value: Any) -> int:
    if isinstance(value, (int, float)):
        return int(value)
    s = str(value or "").strip().replace(",", "")
    if s.endswith("万"):
        try:
            return int(float(s[:-1]) * 10000)
        except ValueError:
            return 0
    m = re.match(r"[\d.]+", s)
    return int(float(m.group())) if m else 0


def _ms_to_iso(ms: Any) -> str | None:
    try:
        return datetime.fromtimestamp(int(ms) / 1000, tz=timezone.utc).astimezone().isoformat()
    except Exception:
        return None


def _find_notes(obj: Any, depth: int = 0) -> list[dict]:
    """在未知结构的 MCP 返回里递归找笔记对象（含 id + token/title）。"""
    if depth > 8:
        return []
    found: list[dict] = []
    if isinstance(obj, dict):
        keys = set(obj.keys())
        # 笔记对象特征：有 note id 字段
        if ({"noteId", "note_id", "id"} & keys) and (
            {"xsecToken", "xsec_token", "title", "displayTitle", "display_title", "desc"} & keys
        ):
            nid = obj.get("noteId") or obj.get("note_id") or obj.get("id")
            if isinstance(nid, (str, int)) and re.fullmatch(r"[0-9a-fA-F]{20,32}", str(nid)):
                found.append(obj)
        for v in obj.values():
            found.extend(_find_notes(v, depth + 1))
    elif isinstance(obj, list):
        for v in obj:
            found.extend(_find_notes(v, depth + 1))
    elif isinstance(obj, str):
        # 有时返回的是 JSON 字符串
        try:
            found.extend(_find_notes(json.loads(obj), depth + 1))
        except Exception:
            pass
    return found


def discover_xhs_mcp(account: dict, cfg: dict) -> list[RawVideo]:
    """用登录态 MCP 抓账号主页，拿到笔记级 xsec_token（下载关键）。"""
    from wbpipe import xhs_mcp
    client = xhs_mcp.XhsMcp(cfg.get("xhs_mcp_url", xhs_mcp.DEFAULT_MCP_URL))
    ok, why = client.available()
    if not ok:
        raise DiscoveryError(f"MCP 不可用: {why}")
    q = parse_qs(urlparse(str(account.get("profile_url", ""))).query)
    profile_token = (q.get("xsec_token") or [""])[0]
    data = client.user_profile(str(account.get("user_id", "")), profile_token)
    notes = _find_notes(data)
    if not notes:
        raise DiscoveryError("MCP user_profile 返回里找不到笔记对象（需检查返回结构）")

    out: list[RawVideo] = []
    for note in notes:
        nid = str(note.get("noteId") or note.get("note_id") or note.get("id") or "")
        ntype = str(note.get("type") or note.get("noteType") or "").lower()
        if ntype not in ("video", "1", ""):
            continue
        if cfg.get("only_video", True) and ntype not in ("video", "1"):
            continue
        token = str(note.get("xsecToken") or note.get("xsec_token") or "")
        src = f"https://www.xiaohongshu.com/explore/{nid}"
        if token:
            src += f"?xsec_token={token}&xsec_source=pc_user"
        interact = note.get("interactInfo") or note.get("interact_info") or {}
        cover = note.get("cover") or {}
        cover_url = str(cover.get("url") or note.get("coverUrl") or "")
        if cover_url.startswith("//"):
            cover_url = "https:" + cover_url
        out.append(RawVideo(
            platform="xhs", note_id=nid,
            title=str(note.get("title") or note.get("displayTitle") or note.get("display_title")
                      or note.get("desc") or "").strip(),
            description=str(note.get("desc") or ""),
            note_type="video" if ntype in ("video", "1") else "normal",
            author_name=str(account.get("name", "")),
            author_id=str(account.get("user_id", "")),
            source_url=src, cover_url=cover_url,
            likes=_as_int(note.get("likedCount") or interact.get("likedCount") or note.get("likes")),
            collects=_as_int(note.get("collectedCount") or interact.get("collectedCount") or note.get("collects")),
            comments=_as_int(note.get("commentCount") or interact.get("commentCount") or note.get("comments")),
            shares=_as_int(note.get("shareCount") or interact.get("shareCount") or note.get("shares")),
            extra={"discovery_source": "xhs_mcp_login", "has_note_token": bool(token)},
        ))
    # 去重
    seen, uniq = set(), []
    for v in out:
        if v.note_id not in seen:
            seen.add(v.note_id)
            uniq.append(v)
    return uniq[:int(cfg.get("per_account_limit", 15))]


def discover_xhs(account: dict, cfg: dict) -> list[RawVideo]:
    # 优先登录态 MCP
    if cfg.get("xhs_use_mcp", True):
        try:
            return discover_xhs_mcp(account, cfg)
        except Exception as exc:
            # MCP 失败不致命，降级匿名；原因写进 extra 由调用方记录
            print(f"[xhs] MCP 失败，降级匿名: {str(exc)[:150]}", flush=True)

    url = str(account.get("profile_url", "")).strip()
    if not url:
        raise DiscoveryError("账号没有配置 profile_url")
    q = parse_qs(urlparse(url).query)
    token = (q.get("xsec_token") or [""])[0]
    source = (q.get("xsec_source") or ["pc_feed"])[0]
    html = _curl_text(url, "https://www.xiaohongshu.com/", int(cfg.get("request_timeout", 30)))
    title_m = re.search(r"<title>([^<]*)</title>", html, re.I)
    page_title = title_m.group(1).strip() if title_m else ""
    if "验证" in page_title or page_title in ("小红书", "rednote (小红书) - global lifestyle hub"):
        raise DiscoveryError(f"主页返回通用/验证页：{page_title[:40]}")
    state = extract_initial_state(html)
    notes = (state.get("profile") or {}).get("noteData") or []
    if not notes:
        # 兼容另一种页面结构
        notes = (((state.get("user") or {}).get("notes") or {}).get("_rawValue")) or []
    if not notes:
        raise DiscoveryError("主页状态里没有笔记列表")

    user_id = str(account.get("user_id") or "").strip()
    author = (state.get("user") or {}).get("nickname") or ""
    out: list[RawVideo] = []
    for note in notes:
        nid = str(note.get("id") or note.get("noteId") or "").strip()
        # 主页返回的笔记 ID 实测为 24 或 32 位十六进制，两种都收
        if not re.fullmatch(r"[0-9a-fA-F]{24,32}", nid):
            continue
        ntype = "video" if str(note.get("type", "")).lower() in ("video", "1") else "normal"
        if cfg.get("only_video", True) and ntype != "video":
            continue
        src = f"https://www.xiaohongshu.com/explore/{nid}?xsec_token={token}&xsec_source={source}" if token else \
              f"https://www.xiaohongshu.com/explore/{nid}"
        rec = RawVideo(
            platform="xhs", note_id=nid,
            title=str(note.get("title") or note.get("desc") or "").strip(),
            note_type=ntype,
            author_name=str((note.get("user") or {}).get("nickname") or author or account.get("name", "")),
            author_id=str((note.get("user") or {}).get("id") or user_id),
            published_at=_ms_to_iso(note.get("time")) if note.get("time") else None,
            source_url=src,
            cover_url=str(((note.get("cover") or {}).get("url") or "")).replace("//", "https://", 1)
            if str((note.get("cover") or {}).get("url") or "").startswith("//")
            else str((note.get("cover") or {}).get("url") or ""),
            likes=_as_int(note.get("likes")), collects=_as_int(note.get("collects")),
            comments=_as_int(note.get("comments")), shares=_as_int(note.get("shares")),
            extra={
                "sticky": bool(note.get("sticky")),
                "discovery_source": "profile",
                "token_note": "主页 token 可能不适用于单条笔记页，下载失败属已知平台限制",
            },
        )
        out.append(rec)
    limit = int(cfg.get("per_account_limit", 15))
    return out[:limit]


# ---------- Bilibili（WBI 签名） ----------
MIXIN_KEY_ENC_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49,
    33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40,
    61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11,
    36, 20, 34, 44, 52,
]


def _bili_mixin_key(img_key: str, sub_key: str) -> str:
    raw = img_key + sub_key
    return "".join(raw[i] for i in MIXIN_KEY_ENC_TAB)[:32]


def _bili_wbi_params(params: dict, img_key: str, sub_key: str) -> dict:
    params = dict(params)
    params["wts"] = int(time.time())
    clean = {k: "".join(ch for ch in str(v) if ch not in "!'()*") for k, v in sorted(params.items())}
    query = urlencode(clean)
    params["wbi_sign"] = hashlib.md5((query + _bili_mixin_key(img_key, sub_key)).encode()).hexdigest()
    return params


def _bili_view(bvid: str, timeout: int) -> dict:
    """单视频元数据：公开 view 接口，不需要 WBI 签名或登录。"""
    raw = _curl_text(
        f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}",
        "https://www.bilibili.com/", timeout,
    )
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise DiscoveryError("B站 view 接口返回不是 JSON") from exc
    if data.get("code") != 0:
        raise DiscoveryError(f"B站 view 错误 {data.get('code')}: {str(data.get('message'))[:80]}")
    return data.get("data") or {}


def discover_bilibili(account: dict, cfg: dict) -> list[RawVideo]:
    """列表走 yt-dlp（复用浏览器 cookies，绕开 WBI 风控）；元数据走公开 view 接口。"""
    import shutil
    uid = str(account.get("user_id") or "").strip()
    if not uid.isdigit():
        raise DiscoveryError("B站账号需要在 config.json 里填写数字 UID")
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        raise DiscoveryError("B站发现需要 yt-dlp，本机没装（macOS：brew install yt-dlp；Windows：winget install yt-dlp；或 pip install yt-dlp）")
    timeout = int(cfg.get("request_timeout", 30))
    limit = int(cfg.get("per_account_limit", 15))

    cmd = [ytdlp, "--no-warnings", "--flat-playlist", "--playlist-end", str(limit),
           "--dump-json", f"https://space.bilibili.com/{uid}/video"]
    p = subprocess.run(cmd, capture_output=True, timeout=max(90, timeout * 3))
    if p.returncode != 0:
        err = p.stderr.decode("utf-8", "ignore").strip()
        raise DiscoveryError(f"yt-dlp 抓账号列表失败: {err[-400:]}")
    bvids: list[str] = []
    for line in p.stdout.decode("utf-8", "ignore").splitlines():
        try:
            bvid = str(json.loads(line).get("id") or "")
        except Exception:
            continue
        if bvid.startswith("BV") and bvid not in bvids:
            bvids.append(bvid)
    if not bvids:
        raise DiscoveryError("yt-dlp 没有拿到任何 BV 号（账号可能为空或需要登录）")

    out: list[RawVideo] = []
    for bvid in bvids[:limit]:
        try:
            d = _bili_view(bvid, timeout)
        except DiscoveryError as exc:
            # 单条元数据失败不影响其它视频，如实记录
            out.append(RawVideo(
                platform="bilibili", note_id=bvid, title=f"(元数据获取失败: {str(exc)[:60]})",
                note_type="video", author_id=uid,
                source_url=f"https://www.bilibili.com/video/{bvid}",
                extra={"discovery_source": "yt_dlp+view", "meta_error": str(exc)[:300]},
            ))
            continue
        stat = d.get("stat") or {}
        owner = d.get("owner") or {}
        out.append(RawVideo(
            platform="bilibili", note_id=bvid, title=str(d.get("title") or ""),
            description=str(d.get("desc") or ""), note_type="video",
            author_name=str(owner.get("name") or account.get("name", "")),
            author_id=str(owner.get("mid") or uid),
            published_at=datetime.fromtimestamp(int(d.get("pubdate", 0)), tz=timezone.utc).astimezone().isoformat()
            if d.get("pubdate") else None,
            source_url=f"https://www.bilibili.com/video/{bvid}",
            cover_url=str(d.get("pic") or ""),
            likes=_as_int(stat.get("like")), collects=_as_int(stat.get("favorite")),
            comments=_as_int(stat.get("reply")), shares=_as_int(stat.get("share")),
            extra={"play": _as_int(stat.get("view")), "duration": d.get("duration"),
                   "discovery_source": "yt_dlp+view"},
        ))
    return out


DISCOVERERS = {
    "xhs": discover_xhs,
    "bilibili": discover_bilibili,
}


def discover(account: dict, cfg: dict) -> list[RawVideo]:
    platform = str(account.get("platform", "")).lower()
    fn = DISCOVERERS.get(platform)
    if not fn:
        raise DiscoveryError(f"不支持的平台: {platform}")
    return [v.as_dict() for v in fn(account, cfg)]
