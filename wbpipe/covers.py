"""把远程封面拉到本地，避免 CDN 防盗链 / mixed-content 导致工作台不显示。"""
from __future__ import annotations

import subprocess
from pathlib import Path

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1] / "workbench"))
import od_paths as OP
ROOT = OP.DATA_ROOT   # 视频 / 封面 / 报告都写在数据目录下
COVERS = ROOT / "data" / "covers"


def _https(url: str) -> str:
    return "https://" + url[len("http://"):] if url.startswith("http://") else url


def fetch_cover(video_id: int, url: str, referer: str = "https://www.bilibili.com/") -> str:
    """返回相对项目根目录的封面路径；失败返回空串。"""
    if not url:
        return ""
    COVERS.mkdir(parents=True, exist_ok=True)
    dest = COVERS / f"{video_id}.jpg"
    if dest.exists() and dest.stat().st_size > 1000:
        return str(dest.relative_to(ROOT))
    candidates = [_https(url)]
    if url.startswith("https://"):
        candidates.append("http://" + url[len("https://"):])
    for u in candidates:
        p = subprocess.run(
            ["curl", "-sS", "-L", "--ipv4", "--max-time", "30", "-A", "Mozilla/5.0",
             "-H", f"Referer: {referer}", "-o", str(dest), "-w", "%{http_code}", u],
            capture_output=True, timeout=40,
        )
        code = p.stdout.decode("utf-8", "ignore").strip()
        if code == "200" and dest.exists() and dest.stat().st_size > 1000:
            # 确认是图片，不是错误 XML
            head = dest.read_bytes()[:16]
            if head.startswith(b"\xff\xd8") or head.startswith(b"\x89PNG"):
                return str(dest.relative_to(ROOT))
    dest.unlink(missing_ok=True)
    return ""


def backfill(conn) -> tuple[int, int]:
    """给所有还没有本地封面的视频补封面。返回 (成功数, 失败数)。"""
    conn.row_factory = __import__("sqlite3").Row
    rows = conn.execute(
        "SELECT id,platform,cover_url,cover_path FROM videos WHERE cover_url!=''"
    ).fetchall()
    ok = fail = 0
    for r in rows:
        if r["cover_path"]:
            continue
        referer = ("https://www.xiaohongshu.com/" if r["platform"] == "xhs"
                   else "https://www.bilibili.com/")
        path = fetch_cover(r["id"], r["cover_url"], referer)
        if path:
            conn.execute("UPDATE videos SET cover_path=? WHERE id=?", (path, r["id"]))
            ok += 1
        else:
            fail += 1
    conn.commit()
    return ok, fail
