"""下载、硬指标计算、AI 拆解。"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import glob
_sys_path = str(Path(__file__).resolve().parents[1] / "workbench")
if _sys_path not in sys.path: sys.path.insert(0, _sys_path)
import od_paths as OP

# 小红书 / 抖音的下载脚本默认复用本机 WorkBuddy 的（装了才有）；也可以在 workbench/config.json 的 integrations 里改路径：
# xhs_fetch / douyin_fetch / douyin_python / agent_browser
_WB = Path.home() / ".workbuddy"
XHS_FETCH = OP.integration_path("xhs_fetch") or _WB / "skills" / "xhs-video-download" / "xhs_fetch.py"
DOUYIN_FETCH = OP.integration_path("douyin_fetch") or _WB / "skills" / "bzhs-short-video-downloader" / "scripts" / "download_short_video.py"
DOUYIN_PY = OP.integration_path("douyin_python") or _WB / "binaries" / "python" / "envs" / "default" / "bin" / "python"
AGENT_BROWSER = Path(OP.integration_path("agent_browser") or shutil.which("agent-browser") or Path.home() / ".npm-global" / "bin" / "agent-browser")


def _node_bins():
    """node 可执行目录：PATH 里已经有就用；没有再找 Homebrew / nvm / volta / WorkBuddy 自带的。"""
    hs = Path.home()
    extra = ["/opt/homebrew/bin", "/usr/local/bin", str(hs / ".npm-global/bin"), str(hs / ".volta/bin")]
    extra += sorted(glob.glob(str(hs / ".nvm/versions/node/*/bin")), reverse=True)
    extra += sorted(glob.glob(str(hs / ".workbuddy/binaries/node/versions/*/bin")), reverse=True)
    return extra


class ProcessError(RuntimeError):
    pass


def _run(cmd: list[str], timeout: int = 900) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, timeout=timeout)


def download_xhs(video: dict, cfg: dict, root: Path) -> dict:
    if not XHS_FETCH.exists():
        raise ProcessError(
            f"小红书视频下载需要本机的下载脚本：找不到 {XHS_FETCH}。"
            "把下载脚本放到这个位置（或写进 config.json 的 integrations.xhs_fetch）后重试；"
            "B 站视频无需脚本，开箱即用。"
        )
    videos_dir = root / cfg.get("paths", {}).get("videos_dir", "data/videos")
    videos_dir.mkdir(parents=True, exist_ok=True)
    url = video.get("source_url", "")
    if not url:
        raise ProcessError("视频没有 source_url（缺少 xsec_token 的笔记页通常打不开）")

    py = sys.executable or "python3"
    cmd = [py, str(XHS_FETCH), url, "--out", str(videos_dir)]
    if cfg.get("download", {}).get("transcribe"):
        cmd.append("--transcribe")
    p = _run(cmd, timeout=1200)
    if p.returncode != 0:
        msg = (p.stderr.decode("utf-8", "ignore") or p.stdout.decode("utf-8", "ignore")).strip()
        raise ProcessError(msg[-1500:] or "下载脚本失败")

    outdir = videos_dir / f"xhs-{video['note_id']}"
    if not outdir.exists():
        matches = sorted(videos_dir.glob(f"xhs-{video['note_id']}*"))
        if not matches:
            raise ProcessError("下载脚本没有产出预期目录")
        outdir = matches[-1]

    meta_path = outdir / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

    def find(prefix: str) -> str:
        for p in outdir.iterdir():
            if p.is_file() and p.name.startswith(prefix):
                return str(p)
        return ""

    video_info = meta.get("video") or {}
    vfile = outdir / str(video_info.get("file") or "video.mp4")
    if not vfile.exists():
        raise ProcessError("下载完成但没有 video.mp4")

    probe = probe_video(vfile)
    interact = meta.get("interact") or {}
    info = {
        "local_dir": str(outdir),
        "video_path": str(vfile),
        "cover_path": find("cover"),
        "subtitle_path": find("subtitle.srt"),
        "transcript_path": find("transcript.txt"),
        "duration_sec": probe.get("duration_sec") or video_info.get("duration_sec"),
        "width": probe.get("width") or video_info.get("width"),
        "height": probe.get("height") or video_info.get("height"),
        "file_size": vfile.stat().st_size,
        "source_url": meta.get("original_url") or url,
        "meta": meta,
    }
    # 用页面真实数据覆盖主页发现的粗指标
    for key, src in (("likes", "likedCount"), ("collects", "collectedCount"),
                     ("comments", "commentCount"), ("shares", "shareCount")):
        val = interact.get(src)
        if val is not None:
            info[key] = int(str(val).replace(",", "") or 0)
    if meta.get("title"):
        info["title"] = meta["title"]
    if meta.get("desc"):
        info["description"] = meta["desc"]
    if meta.get("published_at"):
        info["published_at"] = meta["published_at"]
    return info


def _ytdlp_cmd() -> list:
    """下载用 yt-dlp：优先 PATH 里的可执行文件；应用版用打包时内置的 yt-dlp.py（zipapp，跑在包内 Python 上）；
    源码运行用 requirements 里装好的模块。都没有就明确报错。"""
    ytdlp = shutil.which("yt-dlp")
    if ytdlp: return [ytdlp]
    bundled = OP.CODE_ROOT / "bin" / "yt-dlp.py"
    if getattr(sys, "frozen", False) and bundled.is_file():
        return [sys.executable, str(bundled)]
    if not getattr(sys, "frozen", False):
        try:
            import yt_dlp  # noqa: F401
            return [sys.executable, "-m", "yt_dlp"]
        except ImportError:
            pass
    raise ProcessError(
        "B 站下载需要 yt-dlp：应用版请重新下载最新安装包（已内置）；"
        "源码运行在虚拟环境里 pip install yt-dlp 后重启工作台即可。"
    )


def download_bilibili(video: dict, cfg: dict, root: Path) -> dict:
    cmd0 = _ytdlp_cmd()
    videos_dir = root / cfg.get("paths", {}).get("videos_dir", "data/videos")
    outdir = videos_dir / f"bili-{video['note_id']}"
    outdir.mkdir(parents=True, exist_ok=True)
    # 浏览器原生 <video> 只稳播 H.264 + AAC；HEVC/AV1 在多数浏览器里直接黑屏
    fmt = ("bv*[vcodec^=avc][height<=1080]+ba[acodec^=mp4a]/"
           "bv*[vcodec^=avc][height<=1080]+ba/"
           "b[vcodec^=avc][height<=1080]/"
           "bv*[height<=1080]+ba/b[height<=1080]/best")
    cmd = [*cmd0, "-f", fmt, "--merge-output-format", "mp4",
           "--write-subs", "--sub-langs", "ai-zh,zh-CN",
           "-o", str(outdir / "video.%(ext)s"), video.get("source_url", "")]
    p = _run(cmd, timeout=1200)
    if p.returncode != 0:
        raise ProcessError((p.stderr.decode("utf-8", "ignore") or "")[-1200:] or "yt-dlp 失败")
    vfiles = [x for x in outdir.glob("video.*") if x.suffix.lower() != ".srt"]
    if not vfiles:
        raise ProcessError("yt-dlp 没有产出视频文件")
    vfile = vfiles[0]
    probe = probe_video(vfile)
    return {
        "local_dir": str(outdir), "video_path": str(vfile), "cover_path": "",
        "subtitle_path": _find_bili_subtitle(outdir), "transcript_path": "",
        "duration_sec": probe.get("duration_sec"), "width": probe.get("width"),
        "height": probe.get("height"), "file_size": vfile.stat().st_size,
        "source_url": video.get("source_url", ""), "meta": {},
    }


def _find_bili_subtitle(outdir: Path) -> str:
    """B 站字幕落盘名形如 video.ai-zh.srt；优先中文字幕，其次任意 srt。"""
    for pat in ("*ai-zh*.srt", "*zh-CN*.srt", "*zh-Hans*.srt", "*.srt"):
        hits = sorted(outdir.glob(pat))
        if hits:
            return str(hits[0])
    return ""


def fetch_bilibili_subtitle(video: dict, cfg: dict, root: Path) -> str:
    """只抓 B 站 AI 中文字幕，不重新下载视频。返回相对项目根的路径，失败返回空串。"""
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        return ""
    videos_dir = root / cfg.get("paths", {}).get("videos_dir", "data/videos")
    outdir = videos_dir / f"bili-{video['note_id']}"
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = [ytdlp, "--no-warnings", "--write-subs", "--sub-langs", "ai-zh,zh-CN",
           "--skip-download", "-o", str(outdir / "video.%(ext)s"),
           video.get("source_url", "")]
    _run(cmd, timeout=240)
    return _find_bili_subtitle(outdir)


def _douyin_browser_fetch(url: str, dest: Path, cover_dest: Path, timeout: int = 180) -> dict:
    """用真实浏览器打开抖音页，从详情接口取播放地址并下载（无需登录/Cookie）。"""
    if not AGENT_BROWSER.exists():
        raise ProcessError("找不到 agent-browser，无法走抖音浏览器下载路径")
    ab = str(AGENT_BROWSER)
    env = dict(os.environ)
    env["PATH"] = ":".join(_node_bins() + [env.get("PATH", "")])
    canonical = url
    m = re.search(r"/(?:video|note|slides)/(\d{8,25})", url or "")
    if m:
        canonical = f"https://www.douyin.com/video/{m.group(1)}"
    steps = [
        [ab, "close"],
        [ab, "open", "about:blank"],
        [ab, "network", "requests", "--clear"],
        [ab, "open", canonical],
        [ab, "wait", "--load", "load"],
        [ab, "wait", "3000"],
        [ab, "network", "requests", "--json"],
    ]
    try:
        outs = []
        for cmd in steps:
            p = subprocess.run(cmd, capture_output=True, timeout=timeout, env=env)
            outs.append((p.stdout or b"").decode("utf-8", "ignore"))
        raw = outs[-1]
        start, end = raw.find("{"), raw.rfind("}")
        data = json.loads(raw[start:end + 1]) if start >= 0 else {}
        detail_ids = []
        for req in (data.get("data") or {}).get("requests") or []:
            u = str(req.get("url") or "")
            if "/aweme/v1/web/aweme/detail/" in u and req.get("requestId"):
                detail_ids.append(str(req["requestId"]))
        detail = None
        for rid in reversed(detail_ids):
            p = subprocess.run([ab, "network", "request", rid, "--json"],
                               capture_output=True, timeout=timeout, env=env)
            body_raw = (p.stdout or b"").decode("utf-8", "ignore")
            s, e = body_raw.find("{"), body_raw.rfind("}")
            if s < 0:
                continue
            try:
                req_data = json.loads(body_raw[s:e + 1]).get("data") or {}
            except Exception:
                continue
            body = req_data.get("responseBody")
            if not body:
                continue
            try:
                obj = json.loads(body) if isinstance(body, str) else body
            except Exception:
                continue
            if (obj.get("aweme_detail") or {}).get("video"):
                detail = obj["aweme_detail"]
                break
        if not detail:
            raise ProcessError("浏览器里没拿到抖音详情接口数据")
        vd = detail.get("video") or {}
        urls = []
        for key in ("play_addr_h264", "play_addr", "download_addr"):
            urls += list((vd.get(key) or {}).get("url_list") or [])
        if not urls:
            raise ProcessError("抖音详情里没有播放地址")
        ua = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
        last = ""
        for play_url in urls[:4]:
            cmd = ["curl", "-sS", "-L", "--ipv4", "-A", ua,
                   "-H", "Referer: https://www.douyin.com/", "-o", str(dest), play_url]
            p = subprocess.run(cmd, capture_output=True, timeout=timeout)
            if p.returncode == 0 and dest.exists() and dest.stat().st_size > 100000:
                # 封面直接存进最终目录，避免随 stage 清理被删掉
                cover_path = ""
                cover_urls = [u for k in ("cover", "cover_original_scale", "origin_cover")
                              for u in ((vd.get(k) or {}).get("url_list") or [])]
                if cover_urls:
                    cp = subprocess.run(
                        ["curl", "-sS", "-L", "--ipv4", "-A", ua,
                         "-H", "Referer: https://www.douyin.com/",
                         "-o", str(cover_dest), cover_urls[0]],
                        capture_output=True, timeout=120,
                    )
                    if cp.returncode == 0 and cover_dest.exists() and cover_dest.stat().st_size > 800:
                        cover_path = str(cover_dest)
                return {"title": str(detail.get("desc") or ""), "author": str((detail.get("author") or {}).get("nickname") or ""),
                        "duration": (vd.get("duration") or 0) / 1000,
                        "id": str(detail.get("aweme_id") or ""), "cover_path": cover_path}
            last = (p.stderr or b"").decode("utf-8", "ignore")[-300:]
        raise ProcessError(f"播放地址下载失败：{last or 'HTTP 错误'}")
    finally:
        try:
            subprocess.run([ab, "close"], capture_output=True, timeout=60, env=env)
        except Exception:
            pass


def download_douyin(video: dict, cfg: dict, root: Path) -> dict:
    """优先走浏览器详情接口；失败再回退到 yt-dlp 技能。"""
    if not DOUYIN_FETCH.exists():
        raise ProcessError(
            f"抖音视频下载需要本机的下载脚本：找不到 {DOUYIN_FETCH}。"
            "把下载脚本放到这个位置（或写进 config.json 的 integrations.douyin_fetch）后重试；"
            "B 站视频无需脚本，开箱即用。"
        )
    py = str(DOUYIN_PY) if DOUYIN_PY.exists() else (sys.executable or "python3")
    videos_dir = root / cfg.get("paths", {}).get("videos_dir", "data/videos")
    videos_dir.mkdir(parents=True, exist_ok=True)
    note_id = str(video.get("note_id") or "")
    outdir = videos_dir / f"douyin-{note_id}"
    stage = videos_dir / f"_douyin_stage-{note_id}"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True, exist_ok=True)
    # 封面直接写进最终目录，必须先建好，否则 curl -o 会失败
    outdir.mkdir(parents=True, exist_ok=True)

    dl_cfg = cfg.get("download", {})
    # 首选路径：真实浏览器 → 详情接口 → 播放直链（无需登录/Cookie）
    browser_meta: dict = {}
    if dl_cfg.get("douyin_use_browser", True):
        try:
            browser_meta = _douyin_browser_fetch(
                video.get("source_url", ""), stage / "video.mp4", outdir / "cover.jpg"
            )
        except Exception as exc:
            print(f"[media] 抖音浏览器路径失败，回退 yt-dlp：{str(exc)[:200]}", flush=True)
    if browser_meta:
        vfile = stage / "video.mp4"
        probe = probe_video(vfile)
        outdir.mkdir(parents=True, exist_ok=True)
        final = outdir / "video.mp4"
        if vfile.resolve() != final.resolve():
            shutil.copy2(vfile, final)
        info = {
            "local_dir": str(outdir), "video_path": str(final),
            "cover_path": str(browser_meta.get("cover_path") or ""),
            "subtitle_path": "", "transcript_path": "",
            "duration_sec": probe.get("duration_sec") or browser_meta.get("duration"),
            "width": probe.get("width"), "height": probe.get("height"),
            "file_size": final.stat().st_size,
            "source_url": video.get("source_url", ""),
            "meta": {"title": browser_meta.get("title", ""), "author": browser_meta.get("author", ""),
                     "duration": browser_meta.get("duration"), "id": browser_meta.get("id") or note_id},
        }
        if browser_meta.get("title"):
            info["title"] = browser_meta["title"]
        if browser_meta.get("author"):
            info["author_name"] = browser_meta["author"]
        (outdir / "meta.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        shutil.rmtree(stage, ignore_errors=True)
        return info

    cmd = [py, str(DOUYIN_FETCH), "--url", video.get("source_url", ""),
           "--out", str(stage), "--quality", str(dl_cfg.get("douyin_quality", "best")),
           "--json", "--apply"]
    cookies_file = str(dl_cfg.get("douyin_cookies_file") or "")
    cookies_browser = str(dl_cfg.get("douyin_cookies_from_browser") or "")
    if cookies_file:
        cmd += ["--cookies", cookies_file]
    if cookies_browser:
        cmd += ["--cookies-from-browser", cookies_browser]

    p = _run(cmd, timeout=1200)
    raw = (p.stdout or b"").decode("utf-8", "ignore").strip()
    result: dict = {}
    try:
        result = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])
    except Exception:
        pass
    items = result.get("items") or []
    item = items[0] if items else {}
    err = str(item.get("error") or result.get("error") or "")
    if p.returncode != 0 or not item.get("ok"):
        msg = err or (p.stderr or b"").decode("utf-8", "ignore")[-1200:] or "抖音下载失败"
        if "cookies" in msg.lower() or "cookie" in msg.lower():
            msg += ("；抖音需要新鲜 Cookie。请先用 Chrome 打开该视频，再在 config.json 的 "
                    "download.douyin_cookies_from_browser 填 chrome，或导出 cookies.txt "
                    "填到 download.douyin_cookies_file。")
        shutil.rmtree(stage, ignore_errors=True)
        raise ProcessError(msg[-1500:])

    meta = item.get("meta") or {}
    saved = [Path(x) for x in (item.get("saved_paths") or []) if x]
    if not saved:
        saved = [x for x in stage.rglob("*") if x.is_file() and x.suffix.lower()
                 in (".mp4", ".webm", ".mkv", ".mov")]
    video_src = next((x for x in saved if x.suffix.lower() in (".mp4", ".webm", ".mkv", ".mov")), None)
    if not video_src or not video_src.exists():
        shutil.rmtree(stage, ignore_errors=True)
        raise ProcessError("抖音下载完成但没有找到视频文件")
    outdir.mkdir(parents=True, exist_ok=True)
    vfile = outdir / f"video{video_src.suffix.lower()}"
    if video_src.resolve() != vfile.resolve():
        shutil.copy2(video_src, vfile)
    probe = probe_video(vfile)
    info = {
        "local_dir": str(outdir), "video_path": str(vfile),
        "cover_path": "", "subtitle_path": "", "transcript_path": "",
        "duration_sec": probe.get("duration_sec") or meta.get("duration"),
        "width": probe.get("width"), "height": probe.get("height"),
        "file_size": vfile.stat().st_size,
        "source_url": video.get("source_url", ""),
        "meta": {"title": meta.get("title") or "", "uploader": meta.get("uploader") or "",
                 "duration": meta.get("duration"), "id": meta.get("id") or note_id},
    }
    if meta.get("title"):
        info["title"] = meta["title"]
    if meta.get("description"):
        info["description"] = meta["description"]
    if meta.get("uploader"):
        info["author_name"] = meta["uploader"]
    if meta.get("like_count"):
        info["likes"] = meta["like_count"]
    (outdir / "meta.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.rmtree(stage, ignore_errors=True)
    return info


DOWNLOADERS = {"xhs": download_xhs, "bilibili": download_bilibili, "douyin": download_douyin}


def probe_video(path: Path) -> dict:
    if not shutil.which("ffprobe"):
        return {}
    p = _run(["ffprobe", "-v", "error", "-show_entries",
              "format=duration,size:stream=codec_type,width,height",
              "-of", "json", str(path)], timeout=60)
    try:
        d = json.loads(p.stdout.decode("utf-8", "ignore"))
    except Exception:
        return {}
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    return {
        "duration_sec": float((d.get("format") or {}).get("duration") or 0),
        "width": v.get("width"), "height": v.get("height"),
    }


def count_scene_cuts(path: Path, max_seconds: int = 900) -> int:
    if not shutil.which("ffmpeg"):
        return 0
    cmd = ["ffmpeg", "-v", "info", "-t", str(max_seconds), "-i", str(path),
           "-vf", "select='gt(scene,0.3)',showinfo", "-f", "null", "-"]
    p = _run(cmd, timeout=300)
    return len(re.findall(r"pts_time:", p.stderr.decode("utf-8", "ignore")))


def parse_subtitle(path: str) -> list[tuple[int, str]]:
    if not path:
        return []
    p = Path(path)
    if not p.is_file():
        return []
    txt = p.read_text(encoding="utf-8", errors="ignore")
    rows = []
    for block in re.split(r"\n\s*\n", txt):
        lines = [x.strip() for x in block.strip().splitlines() if x.strip()]
        if len(lines) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.]", lines[1])
        if not m:
            continue
        sec = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
        rows.append((sec, " ".join(lines[2:])))
    return rows


def compute_metrics(video: dict, info: dict) -> dict:
    path = Path(info.get("video_path", ""))
    duration = float(info.get("duration_sec") or 0)
    cuts = count_scene_cuts(path) if path.exists() else 0
    subs = parse_subtitle(info.get("subtitle_path", ""))
    chars = sum(len(t) for _, t in subs)
    rate = round(chars / (duration / 60), 1) if duration > 0 and chars else 0
    paras: list[dict] = []
    if subs:
        start, buf, prev = subs[0][0], [], subs[0][0]
        for sec, text in subs:
            if buf and (sec - prev > 2.5 or sec - start > 75):
                paras.append({"time": start, "text": "".join(buf)})
                start, buf = sec, []
            buf.append(text)
            prev = sec
        if buf:
            paras.append({"time": start, "text": "".join(buf)})

    likes = int(video.get("likes") or 0)
    collects = int(video.get("collects") or 0)
    comments = int(video.get("comments") or 0)
    shares = int(video.get("shares") or 0)
    return {
        "duration_sec": duration,
        "duration_label": f"{int(duration // 60):02d}:{int(duration % 60):02d}",
        "width": info.get("width"), "height": info.get("height"),
        "file_size_mb": round((info.get("file_size") or 0) / 1024 / 1024, 2),
        "scene_cuts": cuts,
        "cuts_per_min": round(cuts / (duration / 60), 2) if duration else 0,
        "subtitle_count": len(subs), "subtitle_chars": chars,
        "speech_rate": rate,
        "has_subtitle": bool(subs),
        "paragraphs": paras[:40],
        "subtitle_excerpt": "\n".join(f"[{s//60:02d}:{s%60:02d}] {t}" for s, t in subs[:80]),
        "engagement": {
            "likes": likes, "collects": collects, "comments": comments, "shares": shares,
            "collect_like_ratio": round(collects / likes, 3) if likes else 0,
            "comment_like_ratio": round(comments / likes, 3) if likes else 0,
            "share_like_ratio": round(shares / likes, 3) if likes else 0,
        },
    }


SYSTEM_PROMPT = """你是短视频内容拆解专家，服务于做流量获取与个人 IP 的内容创作者。
必须基于提供的真实数据拆解，不得编造没有出现在数据里的画面、评论或结论。
只输出 JSON，不要输出解释文字或代码块标记。"""

USER_PROMPT = """请拆解这条对标视频，输出严格 JSON（不要 markdown 代码块）：

【基础信息】
平台：{platform}
标题：{title}
正文：{desc}
作者：{author}
标签：{tags}

【硬指标】
{metrics_json}

【带时间码的字幕段落 / 原文】
{subtitle}

【输出 JSON 结构】
{{
  "one_line": "一句话结论：这条靠什么成立，不是讲了什么",
  "basics": "基础盘诊断：规格/剪辑密度/语速/字幕/互动，必须引用上面的数字",
  "interaction_diagnosis": "互动结构诊断：藏赞比、评赞比、转赞比各意味着什么",
  "visual_form": "视觉形态判断：只能基于标题、正文、字幕推断，明确标注哪些是推断",
  "hook_lines": [{{"time":"00:00","text":"原话","function":"这句在干什么"}}],
  "structure": [{{"time":"00:00","duration":"30s","weight":"25%","what":"讲了什么","function":"承担什么功能"}}],
  "conversion": "转化设计：封面/标题/正文/结尾的状态",
  "weaknesses": ["短板1（直说，不美化）", "短板2"],
  "replicable": ["能直接抄的", "需要条件的", "坑"],
  "script_template": "可复刻脚本模板，保留 [...] 空位",
  "data_caveats": "哪些结论因缺少画面/字幕只是推断"
}}
要求：数字必须来自给定数据；没有字幕就明确说没有，不要编造口播原话。"""


def call_deepseek(messages: list[dict], cfg: dict) -> str:
    api_key = os.environ.get(cfg.get("ai", {}).get("api_key_env", "DEEPSEEK_API_KEY"), "")
    if not api_key:
        raise ProcessError("缺少 AI API Key：请设置环境变量 DEEPSEEK_API_KEY")
    body = {
        "model": cfg.get("ai", {}).get("model", "deepseek-chat"),
        "messages": messages,
        "max_tokens": int(cfg.get("ai", {}).get("max_tokens", 3000)),
        "temperature": float(cfg.get("ai", {}).get("temperature", 0.3)),
        "response_format": {"type": "json_object"},
    }
    import urllib.request
    req = urllib.request.Request(
        cfg.get("ai", {}).get("base_url", "https://api.deepseek.com/chat/completions"),
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.load(resp)
        return data["choices"][0]["message"]["content"]
    except Exception as exc:
        raise ProcessError(f"AI 调用失败: {exc}") from exc


def ai_teardown(video: dict, metrics: dict, cfg: dict) -> tuple[dict, str]:
    extra = video.get("extra") or {}
    if isinstance(extra, str):
        try:
            extra = json.loads(extra)
        except Exception:
            extra = {}
    prompt = USER_PROMPT.format(
        platform=video.get("platform", ""), title=video.get("title", ""),
        desc=(video.get("description") or "")[:1500], author=video.get("author_name", ""),
        tags=json.dumps(extra.get("tags", []), ensure_ascii=False),
        metrics_json=json.dumps({k: v for k, v in metrics.items() if k != "subtitle_excerpt"},
                                ensure_ascii=False),
        subtitle=metrics.get("subtitle_excerpt") or "（无字幕，禁止编造口播原话）",
    )
    raw = call_deepseek(
        [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}], cfg
    )
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    try:
        report = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ProcessError(f"AI 返回的不是合法 JSON: {exc}") from exc
    return report, render_markdown(report, video, metrics)


def ai_teardown_image(video: dict, cfg: dict) -> dict:
    """图文笔记拆解：无视频，基于正文 + 配图 + 互动。"""
    from wbpipe import report_v2
    extra = video.get("extra") or {}
    if isinstance(extra, str):
        try:
            extra = json.loads(extra)
        except Exception:
            extra = {}
    metrics = report_v2.compute_image_metrics(video)
    prompt = report_v2.IMAGE_USER_PROMPT.format(
        platform=video.get("platform", ""), title=video.get("title", ""),
        author=video.get("author_name", ""),
        desc=(video.get("description") or "（正文为空）")[:3000],
        metrics_json=json.dumps(metrics, ensure_ascii=False),
    )
    report = None
    last_err = ""
    for _ in range(int(cfg.get("ai", {}).get("json_retries", 3))):
        raw = call_deepseek(
            [{"role": "system", "content": report_v2.SYSTEM_PROMPT},
             {"role": "user", "content": prompt}], cfg
        )
        try:
            report = _parse_json_lenient(raw)
            break
        except ProcessError as exc:
            last_err = str(exc)
    if report is None:
        raise ProcessError(f"AI 返回的不是合法 JSON（已重试）: {last_err}")
    report.setdefault("lead", "")
    report.setdefault("sections", [])
    report.setdefault("stats", [])
    report.setdefault("transcript", [])
    return report


def _parse_json_lenient(raw: str) -> dict:
    """容错解析 AI 返回：去代码块、取第一个完整 JSON 对象、去尾随逗号。"""
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", (raw or "").strip())
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        pass
    start = s.find("{")
    if start >= 0:
        # AI 有时在 sections 后多写一个 } 提前闭合根对象，raw_decode 只取第一个完整对象
        try:
            obj, _ = json.JSONDecoder().raw_decode(s[start:])
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    fixed = re.sub(r",(\s*[}\]])", r"\1", s)
    try:
        return json.loads(fixed)
    except json.JSONDecodeError:
        pass
    if start >= 0:
        try:
            obj, _ = json.JSONDecoder().raw_decode(fixed[start:])
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    raise ProcessError("AI 返回的不是合法 JSON")


def ai_teardown_v2(video: dict, metrics: dict, cfg: dict) -> dict:
    """细粒度拆解：返回 report dict，由 report_v2 渲染 11 章节 HTML。"""
    from wbpipe import report_v2
    extra = video.get("extra") or {}
    if isinstance(extra, str):
        try:
            extra = json.loads(extra)
        except Exception:
            extra = {}
    # 逐句稿：从字幕段落还原，原文不改
    transcript = [{"t": f"{p['time']//60:02d}:{p['time']%60:02d}", "text": p["text"]}
                  for p in (metrics.get("paragraphs") or [])]
    prompt = report_v2.USER_PROMPT.format(
        platform=video.get("platform", ""), title=video.get("title", ""),
        desc=(video.get("description") or "")[:1500], author=video.get("author_name", ""),
        tags=json.dumps(extra.get("tags", []), ensure_ascii=False),
        metrics_json=json.dumps({k: v for k, v in metrics.items()
                                 if k not in ("subtitle_excerpt", "paragraphs")}, ensure_ascii=False),
        subtitle=metrics.get("subtitle_excerpt") or "（无字幕，禁止编造口播原话）",
    )
    report = None
    last_err = ""
    for _ in range(int(cfg.get("ai", {}).get("json_retries", 3))):
        raw = call_deepseek(
            [{"role": "system", "content": report_v2.SYSTEM_PROMPT},
             {"role": "user", "content": prompt}], cfg
        )
        try:
            report = _parse_json_lenient(raw)
            break
        except ProcessError as exc:
            last_err = str(exc)
    if report is None:
        raise ProcessError(f"AI 返回的不是合法 JSON（已重试）: {last_err}")
    # 逐句稿以本地字幕为准，不让 AI 编
    if transcript:
        report["transcript"] = transcript
    report.setdefault("lead", str(report.get("one_line", "")))
    report.setdefault("sections", [])
    report.setdefault("stats", [])
    return report


def render_markdown(report: dict, video: dict, metrics: dict) -> str:
    lines = [f"# {video.get('title', '(无标题)')}", ""]
    lines += [f"- 平台：{video.get('platform','')}　作者：{video.get('author_name','')}",
              f"- 时长：{metrics.get('duration_label','')}　硬切：{metrics.get('scene_cuts',0)} 次　"
              f"语速：{metrics.get('speech_rate',0)} 字/分", ""]
    lines += ["## 一句话结论", str(report.get("one_line", "")), ""]
    sections = [
        ("基础盘", "basics"), ("互动结构诊断", "interaction_diagnosis"),
        ("视觉形态", "visual_form"), ("转化设计", "conversion"),
    ]
    for title, key in sections:
        if report.get(key):
            lines += [f"## {title}", str(report[key]), ""]
    for title, key in (("钩子逐句拆", "hook_lines"), ("结构表", "structure")):
        items = report.get(key) or []
        if not items:
            continue
        lines += [f"## {title}", "| " + " | ".join(items[0].keys()) + " |",
                  "|" + "---|" * len(items[0])]
        for it in items:
            lines.append("| " + " | ".join(str(v).replace("|", "/") for v in it.values()) + " |")
        lines.append("")
    for title, key in (("短板", "weaknesses"), ("可复刻清单", "replicable")):
        items = report.get(key) or []
        if items:
            lines += [f"## {title}"] + [f"- {x}" for x in items] + [""]
    if report.get("script_template"):
        lines += ["## 同款脚本模板", str(report["script_template"]), ""]
    if report.get("data_caveats"):
        lines += ["## 数据边界", str(report["data_caveats"]), ""]
    return "\n".join(lines)
