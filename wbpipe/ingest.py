"""单条素材链接入库：粘贴分享文本/链接 → 识别平台 → 拉元数据 → 写入 videos。

与账号发现（adapters）的区别：这是针对**单条笔记/视频**的手动入口，
用于「主页 token 下载不了，但这条分享链接带笔记级 token」的场景。
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_WB = str(Path(__file__).resolve().parents[1] / "workbench")
if _WB not in sys.path: sys.path.insert(0, _WB)
import od_paths as OP   # noqa: E402

from wbpipe.adapters import MOBILE_UA, _bili_view, _curl_text

XHS_URL_RE = re.compile(r"https?://[^\s，。、）)】]+")
XHS_NOTE_RE = re.compile(r"(?:explore|discovery/item)/([0-9a-fA-F]{24,32})")
BV_RE = re.compile(r"(BV[0-9A-Za-z]{10})")
DOUYIN_RE = re.compile(r"douyin\.com|v\.douyin\.com", re.I)
DOUYIN_ID_RE = re.compile(r"/(?:video|note|slides)/(\d{8,25})")


class IngestError(RuntimeError):
    pass


def extract_url(text: str) -> str:
    m = XHS_URL_RE.search(text or "")
    if not m:
        raise IngestError("没有找到链接，请粘贴完整分享文本或 URL")
    return m.group(0).rstrip(".,，。")


def _follow(url: str, referer: str = "https://www.xiaohongshu.com/") -> str:
    p = subprocess.run(
        ["curl", "-sS", "-L", "--ipv4", "--max-time", "30", "-A", MOBILE_UA,
         "-H", f"Referer: {referer}", "-o", os.devnull, "-w", "%{url_effective}", url],
        capture_output=True, timeout=40,
    )
    return p.stdout.decode("utf-8", "ignore").strip()


def ingest_xhs(text: str) -> dict:
    url = extract_url(text)
    final = _follow(url)
    m = XHS_NOTE_RE.search(final) or XHS_NOTE_RE.search(url)
    if not m:
        raise IngestError(f"链接里找不到笔记 ID（可能分享的是主页而非笔记）: {final[:120]}")
    note_id = m.group(1)
    token = re.search(r"xsec_token=([^&]+)", final) or re.search(r"xsec_token=([^&]+)", url)
    # 原样保留分享链接的域名 / 路径 / query。小红书笔记级 token 与
    # xsec_source / source / xhsshare 是一整套，改写成 explore + app_share 会失效。
    if "xsec_token=" in url:
        src = url
    elif "xsec_token=" in final:
        src = final
    else:
        src = f"https://www.xiaohongshu.com/discovery/item/{note_id}"
    # 标题尽量从分享文本里取（【...】之间的部分），去掉平台后缀
    title = ""
    t = re.search(r"【(.+?)】", text)
    if t:
        title = t.group(1).strip()
        title = re.split(r"\s+[-|]\s+", title)[0].strip()
    return {
        "platform": "xhs", "note_id": note_id, "title": title,
        "note_type": "video", "source_url": src,
        "extra": {"discovery_source": "manual_link", "has_note_token": bool(token)},
    }


def ingest_xhs_with_text(text: str, body: str = "", images: list[str] | None = None,
                         title: str = "", author: str = "", likes: int = 0,
                         collects: int = 0, comments: int = 0, tags: list[str] | None = None) -> dict:
    """补充正文/配图的图文笔记入库（正文来自得到大脑或用户粘贴）。"""
    base = ingest_xhs(text)
    if body:
        base["description"] = body
    if images:
        base["images"] = images
    if title:
        base["title"] = title
    if author:
        base["author_name"] = author
    base["likes"], base["collects"], base["comments"] = likes, collects, comments
    base["note_type"] = "normal" if (not base.get("video") and images) else base["note_type"]
    # 有正文和配图就视为图文笔记，可直接拆解
    if images or body:
        base["note_type"] = "normal"
    extra = base.get("extra") or {}
    if tags:
        extra["tags"] = tags
    extra["content_source"] = "getnote_or_manual"
    base["extra"] = extra
    return base


def ingest_bilibili(text: str) -> dict:
    url = extract_url(text)
    m = BV_RE.search(url) or BV_RE.search(text)
    if not m:
        raise IngestError("链接里找不到 BV 号")
    bvid = m.group(1)
    try:
        d = _bili_view(bvid, 25)
    except Exception:
        d = {}
    stat = d.get("stat") or {}
    owner = d.get("owner") or {}
    return {
        "platform": "bilibili", "note_id": bvid,
        "title": str(d.get("title") or ""),
        "description": str(d.get("desc") or ""),
        "note_type": "video",
        "author_name": str(owner.get("name") or ""),
        "author_id": str(owner.get("mid") or ""),
        "published_at": datetime.fromtimestamp(int(d.get("pubdate", 0)), tz=timezone.utc)
        .astimezone().isoformat() if d.get("pubdate") else None,
        "source_url": f"https://www.bilibili.com/video/{bvid}",
        "cover_url": str(d.get("pic") or ""),
        "likes": int(stat.get("like") or 0), "collects": int(stat.get("favorite") or 0),
        "comments": int(stat.get("reply") or 0), "shares": int(stat.get("share") or 0),
        "extra": {"discovery_source": "manual_link", "play": int(stat.get("view") or 0)},
    }


def _download_images(urls: list[str], note_id: str) -> list[str]:
    """把得到大脑转存的图片拉到本地，返回相对项目根的路径。"""
    if not urls:
        return []
    root = OP.DATA_ROOT
    out = root / "data" / "images" / note_id
    out.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    for i, u in enumerate(urls[:20]):
        dest = out / f"{i + 1:02d}.jpg"
        p = subprocess.run(
            ["curl", "-sS", "-L", "--ipv4", "--max-time", "40", "-A", MOBILE_UA,
             "-o", str(dest), "-w", "%{http_code}", u],
            capture_output=True, timeout=60,
        )
        if p.stdout.decode("utf-8", "ignore").strip() == "200" and dest.exists() and dest.stat().st_size > 800:
            head = dest.read_bytes()[:12]
            if head.startswith(b"\x89PNG"):
                dest = dest.with_suffix(".png")
                (out / f"{i + 1:02d}.jpg").rename(dest)
            saved.append(str(dest.relative_to(root)))
        else:
            dest.unlink(missing_ok=True)
    return saved


def ingest_douyin(text: str) -> dict:
    """抖音单条视频：从分享文本里取链接和视频 ID，标题尽量从文案里取。"""
    url = extract_url(text)
    final = _follow(url, referer="https://www.douyin.com/")
    m = DOUYIN_ID_RE.search(final) or DOUYIN_ID_RE.search(url)
    if not m:
        raise IngestError(f"链接里找不到抖音视频 ID（可能分享的是主页或图文）: {final[:120]}")
    note_id = m.group(1)
    # 分享文案里的第一段中文通常就是标题；去掉话题标签和链接
    clean = re.sub(r"https?://\S+", " ", text or "")
    clean = re.split(r"[#＃]", clean)[0]
    chunks = re.findall(r"[\u4e00-\u9fff][\u4e00-\u9fff0-9A-Za-z，。！？、：；,.!?:;\- ]{3,80}", clean)
    title = max(chunks, key=len).strip() if chunks else ""
    return {
        "platform": "douyin", "note_id": note_id, "title": title,
        "note_type": "video",
        "source_url": final if "douyin.com" in final else url,
        "extra": {"discovery_source": "manual_link"},
    }


def ingest_xhs_auto(text: str, cfg: dict | None = None) -> dict:
    """小红书单条：先按链接入库，再尝试用得到大脑自动补正文+配图。"""
    base = ingest_xhs(text)
    if not (cfg or {}).get("ingest", {}).get("xhs_auto_fetch_text", True):
        return base
    try:
        from wbpipe import getnote_client
        client = getnote_client.GetnoteClient()
        r = client.fetch_note(base["source_url"])
        body = r.get("body") or ""
        if body:
            base["description"] = body
            extra = base.get("extra") or {}
            extra["content_source"] = "getnote_auto"
            extra["getnote_note_id"] = r.get("note_id")
            base["extra"] = extra
            # 带笔记级 token 的分享链接按视频处理：得到大脑也会返回一组图片，
            # 但那不是「图文笔记」的依据。之前无条件改成 normal，会导致视频不下载。
            if not extra.get("has_note_token"):
                base["note_type"] = "normal"
                imgs = _download_images(r.get("images") or [], base["note_id"])
                if imgs:
                    base["images"] = imgs
                    base["cover_path"] = imgs[0]
                base["status"] = "text_ready"
            if not base.get("title") and r.get("title"):
                base["title"] = r["title"]
    except Exception as exc:
        extra = base.get("extra") or {}
        extra["getnote_error"] = str(exc)[:200]
        base["extra"] = extra
    return base


def ingest(text: str, cfg: dict | None = None) -> dict:
    low = (text or "").lower()
    if "xiaohongshu.com" in low or "rednote.com" in low or "xhslink.com" in low:
        return ingest_xhs_auto(text, cfg)
    if "bilibili.com" in low or BV_RE.search(text):
        return ingest_bilibili(text)
    if DOUYIN_RE.search(text):
        return ingest_douyin(text)
    raise IngestError("不认识的链接，目前支持：小红书笔记、B站视频、抖音视频")
