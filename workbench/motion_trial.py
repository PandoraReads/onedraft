"""Prepare, review and apply one Motion layout to one narration line."""

import json
import math
import re
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path
from threading import Lock
from time import monotonic

import layout_cache
import motion_adoptions
import pace_plan
from track_switches import hidden_clips
from page_state import page_payloads
from track_motion import seconds, trigger

RECEIPT_TTL = 2700
MAX_RECEIPTS = 64


class StaleTrial(ValueError):
    pass


def _require_keys(obj, allowed):
    if not isinstance(obj, dict) or obj.keys() - allowed:
        raise ValueError("请求包含未知字段或格式无效")


def _row(P, name):
    layout_cache.validate_name(name)
    row = next((entry for entry in P.TE.catalog(P)["layouts"] if entry["name"] == name), None)
    if not row or name in ("screen-annotate", "vertical-frame"):
        raise ValueError("此版式无法独立试配，请在项目画面轨上使用")
    return row


def inspect(P, resolve_template, name, style=None, aspect="16x9", example=None):
    row = _row(P, name)
    if style and not P.available_style(style):
        raise ValueError("主题不存在")
    style = style or P.available_style("neo-brutal") or "handdrawn-notes"
    tdir = resolve_template(name)
    aspect, data = layout_cache.parameters(tdir, {"aspect": aspect, "example": example})
    files = sorted(
        path.stem for path in (tdir / "examples").glob("*.json") if path.is_file() and not path.is_symlink()
    )
    return {
        "layout": name,
        "label": row["label"],
        "fields": row.get("vars", []),
        "advanced_fields": row.get("hidden_vars", []),
        "capabilities": row.get("capabilities", {}),
        "examples": files,
        "when": row.get("when", ""),
        "config": {"layout": name, "style": style, "aspect": aspect, "data": data},
    }


def _project(P, pid):
    if not isinstance(pid, str) or not pid or pid in (".", "..") or any(c in pid for c in "/\\\0"):
        raise ValueError("项目编号无效")
    root = P.pdir(pid)
    setting_path = root / "project.json"
    if root.is_symlink() or root.resolve().parent != P.PROJECTS.resolve() or setting_path.is_symlink():
        raise ValueError("项目目录无效")
    if not setting_path.is_file():
        raise ValueError("项目不存在")
    p = json.loads(setting_path.read_text(encoding="utf-8"))
    if p.get("mode") == "footage" or not p.get("script"):
        raise ValueError("项目需要有按句编号的导演稿")
    path = root / p["script"]
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("导演稿路径无效")
    script = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(script.get("lines"), list):
        raise ValueError("项目导演稿缺少句子")
    return p, path, script


def _timing(P, pid):
    work = P.W(pid)
    align = P.jload(work / "align.json", []) or []
    transcript = P.jload(work / "transcript_cut.json", {}) or {}
    tokens = [token for segment in transcript.get("segments", []) for token in segment.get("tokens", [])]
    return {row["id"]: row for row in align}, tokens


def _stamp(P, p, path, script, align, tokens):
    return P.TE._digest([p, str(path.resolve()), script, align, tokens])


def _check_data(row, data):
    if not isinstance(data, dict) or any(key.startswith("_") for key in data):
        raise ValueError("请填写公开的版式字段，内部参数由剪辑引擎生成")
    if len(json.dumps(data, ensure_ascii=False, allow_nan=False).encode()) > 96_000:
        raise ValueError("版式数据过长")
    if data.get("bg") not in (None, "paper", "white", "transparent"):
        raise ValueError("请为试配选择纸色、白色或透明背景")
    if row["name"] == "phrase-gloss":
        pairs = data.get("pairs")
        if (
            not isinstance(pairs, list)
            or not 1 <= len(pairs) <= 3
            or any(
                not isinstance(pair, dict)
                or set(pair) != {"original", "gloss"}
                or any(
                    not isinstance(pair[key], str) or not 0 < len(pair[key].strip()) <= limit
                    for key, limit in (("original", 42), ("gloss", 24))
                )
                for pair in pairs
            )
        ):
            raise ValueError("请填写 1–3 组双语意群。每组需要原文和中文释义")


def _events(events, lid, aligned, tokens):
    if not isinstance(events, list) or len(events) > 200:
        raise ValueError("事件必须是数组，最多 200 条")
    for event in events:
        _require_keys(event, {"at", "action", "word", "index", "label"})
        word = event.get("word", "")
        if not isinstance(word, str) or len(word) > 160 or event.get("at", lid) != lid:
            raise ValueError("事件只能引用当前句，触发词最多 160 字")
    if not events:
        return []
    if lid not in aligned:
        raise ValueError("请先完成口播对齐，再试配口播触发事件")
    row = aligned[lid]
    if not 0 <= row["start"] < row["span_end"] or not math.isfinite(row["span_end"]):
        raise ValueError("这句的口播时间无效，请重新对齐")

    def normalized(text):
        return "".join(c.lower() for c in text if c.isalnum())

    spoken = normalized(
        "".join(t.get("t", "") for t in tokens if row["start"] <= t["start"] < row["span_end"])
    )
    for event in events:
        word = event.get("word", "")
        if word and (not normalized(word) or normalized(word) not in spoken):
            raise ValueError(f"在这句的已对齐口播里找不到触发词「{word}」")
    return [{**e, "at": lid} for e in events]


def _style(P, project, body, old):
    if body.get("style") and not P.available_style(body["style"]):
        raise ValueError("主题不存在")
    return body.get("style") or P.available_style((old or {}).get("style")) or P.style_name(project)


def _shot(P, project, script, lid, body, name, data, events):
    overlaps = [shot for shot in script.get("motion_shots", []) if lid in P.TP.extent(script, shot)]
    requested = body.get("clip")
    if requested is not None:
        old = next((shot for shot in overlaps if shot["id"] == requested), None)
        if not old:
            raise ValueError("指定的动效分镜不覆盖目标句")
    else:
        if len(overlaps) > 1:
            raise ValueError("这句有多个动效分镜，请指明要替换的片段编号")
        old = overlaps[0] if overlaps else None
    if old and (
        old["from"] != old["to"]
        or old.get("resume")
        or any(shot.get("resume") == old["id"] for shot in script.get("motion_shots", []))
    ):
        raise ValueError("该分镜含跨句或接续画面，请在时间线编辑完整分镜")
    clip = old["id"] if old else f"S_try_{lid}"
    if not old:
        used = {clip["id"] for clips in P.TP.lanes(script).values() for clip in clips}
        while clip in used:
            clip += "_n"
    mode = (
        body.get("mode")
        or ("overlay" if data.get("bg") == "transparent" else (old or {}).get("mode"))
        or "full"
    )
    if mode not in ("full", "inset", "overlay"):
        raise ValueError("无效的镜头合成方式")
    if (mode == "overlay" and data.get("bg") in ("paper", "white")) or (
        mode != "overlay" and data.get("bg") == "transparent"
    ):
        raise ValueError("背景与合成方式不一致，请按试配所需选择")
    bg = "transparent" if mode == "overlay" else "white" if data.get("bg") == "white" else "paper"
    keep = {
        k: v
        for k, v in (old or {}).items()
        if k in ("samples", "layer", "corner") or (k == "target" and mode != "full")
    }
    return {
        **keep,
        "id": clip,
        "from": lid,
        "to": lid,
        "layout": name,
        "data": {**data, "bg": bg},
        "style": _style(P, project, body, old),
        "mode": mode,
        "events": events,
    }, old


def _check_script(P, draft):
    with tempfile.TemporaryDirectory(prefix="onedraft-trial-") as folder:
        path = Path(folder) / "script.json"
        path.write_text(json.dumps(draft, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        check = subprocess.run(
            [sys.executable, "-B", str(P.ROOT / "motion/tools/check_script.py"), str(path)],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
    issues = [line for line in check.stdout.splitlines() if line.startswith("✗ 错误")][:15]
    if check.returncode:
        raise ValueError(
            "导演稿校验未通过。" + "\n".join(issues or (check.stderr or check.stdout).splitlines()[-4:])
        )
    return {
        "summary": "导演稿校验通过，可确认应用",
        "warnings": [
            line.removeprefix("△ 提醒：") for line in check.stdout.splitlines() if line.startswith("△ 提醒：")
        ][:15],
    }


def _prepare(P, body):
    _require_keys(body, {"project", "line", "layout", "style", "mode", "clip", "data", "events"})
    pid, lid, name = (body.get(key) for key in ("project", "line", "layout"))
    p, path, script = _project(P, pid)
    row = _row(P, name)
    if not isinstance(lid, str) or not re.fullmatch(r"L\d{1,8}", lid):
        raise ValueError("需要提供目标句编号")
    line = next((item for item in script["lines"] if item.get("id") == lid), None)
    if (
        not line
        or not isinstance(line.get("text"), str)
        or not line["text"].strip()
        or line["text"].strip() in ("—", "-")
    ):
        raise ValueError("请选择有口播的目标句")
    if lid in ((script.get("edit_design") or {}).get("plain_lines") or []):
        raise ValueError("这句在导演稿中标记为留素，请选择其他句子")
    if body.get("mode") is not None and body["mode"] not in ("full", "inset", "overlay"):
        raise ValueError("无效的镜头合成方式")
    aspect = p.get("aspect")
    if aspect not in ("16x9", "9x16"):
        raise ValueError("项目画幅无效")
    data = body.get("data")
    _check_data(row, data)
    aligned, tokens = _timing(P, pid)
    events = _events(body.get("events", []), lid, aligned, tokens)
    cues = []
    if P.TP.active(script):
        shot, old = _shot(P, p, script, lid, body, name, data, events)
        draft = P.TP.edit(script, {"act": "save", "track": "motion_shots", "clip": shot})
        cat = P.TE.catalog(P)
        P.TP.check_director(draft, cat)
        if shot["id"] in hidden_clips(p, draft):
            raise ValueError("目标动效轨或底图当前隐藏，请在时间线开启后试配")
        if lid not in aligned:
            raise ValueError("请先完成口播对齐，再按目标句时长试配独立动效")
        timed, _, _ = pace_plan.project(p, draft, aligned, tokens)
        # The same narration clock and payload builder as track_engine.motions.
        preview_data = {
            **page_payloads(timed, aligned, tokens, P.CANVAS[aspect])[shot["id"]],
            "bg": shot["data"]["bg"],
        }
        lead, _ = seconds(shot, aligned)
        effective = next(clip for clip in timed["motion_shots"] if clip["id"] == shot["id"])
        cues = [
            {
                "action": e["action"],
                "index": e.get("index"),
                "word": original.get("word", ""),
                "at": round(trigger(e, aligned, tokens) - lead, 3),
            }
            for e, original in zip(effective["events"], events)
        ]
        changed = shot
    else:
        if events or body.get("clip") or body.get("mode") == "inset":
            raise ValueError("口播触发与独立画中卡片需要现有独立动效轨道")
        if "motion:1" in p.get("track_mutes", []):
            raise ValueError("动效轨当前隐藏，请在时间线开启后试配")
        import shot_plan

        if any(lid in ids and len(ids) > 1 for ids in shot_plan.layout_runs(script).values()):
            raise ValueError("该句属于连续镜头，请在时间线编辑完整镜头")
        old = line.get("visual") or {}
        mode = body.get("mode") or (
            "overlay"
            if data.get("bg") == "transparent" or (data.get("bg") is None and old.get("overlay") is True)
            else "full"
        )
        if (mode == "overlay" and data.get("bg") in ("paper", "white")) or (
            mode == "full" and data.get("bg") == "transparent"
        ):
            raise ValueError("背景与合成方式不一致，请按试配所需选择")
        changed = {
            "type": "layout",
            "layout": name,
            "style": _style(P, p, body, old),
            "overlay": mode == "overlay",
            "data": {
                **data,
                "bg": "transparent"
                if mode == "overlay"
                else "white"
                if data.get("bg") == "white"
                else "paper",
            },
            **({"pip": True} if old.get("pip") and not body.get("mode") and mode != "overlay" else {}),
            **({"title": old["title"]} if old.get("title") else {}),
        }
        P.TP.check_motion(
            {"id": "trial", "layout": name, "mode": mode, "data": changed["data"]}, [lid], {name: row}, {}
        )
        draft = {
            **script,
            "lines": [{**item, "visual": changed} if item["id"] == lid else item for item in script["lines"]],
        }
        if any(lid in ids and len(ids) > 1 for ids in shot_plan.layout_runs(draft).values()):
            raise ValueError("应用后会和相邻句合并成连续镜头，请在时间线编辑完整镜头")
        preview_data = changed["data"]
    result = {
        "project": pid,
        "project_title": p.get("title") or pid,
        "line": lid,
        "text": line["text"],
        "layout": name,
        "label": row["label"],
        "style": changed["style"],
        "aspect": aspect,
        "before": old,
        "change": changed,
        "cues": cues,
        "preview_scope": "layout_only",
    }
    return path, draft, preview_data, result, _stamp(P, p, path, script, aligned, tokens)


class Trials:
    def __init__(self):
        self._lock = Lock()
        self._records = {}

    def create(self, P, preview_page, body, source_for):
        path, draft, data, result, stamp = _prepare(P, body)
        result["check"] = _check_script(P, draft)
        url, duration = preview_page(result["layout"], result["style"], result["aspect"], data)
        if not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration <= 0:
            raise ValueError("试配时长无效")
        receipt = secrets.token_urlsafe(24)
        result = {
            **result,
            "preview": url,
            "duration": duration,
            "version": Path(url).parent.name,
            "source": source_for(result["layout"], result["style"], result["aspect"]),
            "receipt": receipt,
            "review": "/web/motion-review.html?receipt=" + receipt,
        }
        with self._lock:
            self._records[receipt] = (monotonic() + RECEIPT_TTL, result, path, draft, stamp, data)
            while len(self._records) > MAX_RECEIPTS:
                del self._records[next(iter(self._records))]
        return result

    def _record(self, receipt):
        if not isinstance(receipt, str) or not re.fullmatch(r"[\w-]{32}", receipt):
            raise ValueError("试配编号无效")
        record = self._records.get(receipt)
        if not record or record[0] < monotonic():
            self._records.pop(receipt, None)
            raise StaleTrial("试配已应用、过期或服务已重启，请重新试配")
        return record

    def review(self, receipt):
        with self._lock:
            return self._record(receipt)[1]

    def apply(self, P, preview_page, body):
        _require_keys(body, {"receipt", "confirm"})
        if body.get("confirm") is not True:
            raise ValueError("请先查看试播，再明确确认应用")
        receipt = body.get("receipt")
        with self._lock, P._lock:
            _, result, path, draft, stamp, data = self._record(receipt)
            pid = result["project"]
            p, current_path, script = _project(P, pid)
            status = P.status(pid)
            if status.get("running") or status.get("queued"):
                raise StaleTrial("项目正在剪辑，请等当前任务结束")
            if stamp != _stamp(P, p, current_path, script, *_timing(P, pid)):
                raise StaleTrial("项目导演稿、设置或对齐已变化，请重新试配")
            url, _ = preview_page(result["layout"], result["style"], result["aspect"], data)
            if url != result["preview"]:
                raise StaleTrial("版式或主题版本已变化，请重新试配")
            backup, adoption = motion_adoptions.apply(P, path, draft, result)
            del self._records[receipt]
        return {
            "ok": True,
            "project": pid,
            "line": result["line"],
            "layout": result["layout"],
            "backup": backup.name,
            "adoption": adoption,
            "stages": ["layouts", "broll", "timeline", "preview"],
        }
