"""仅记录模型与请求元数据，不保存输入、输出或原始错误文本。"""

import json
import time
import uuid
from collections import deque
from contextlib import contextmanager
from contextvars import ContextVar

_target = ContextVar("model_target", default="")
_active = ContextVar("model_operation", default="")
_request = ContextVar("model_request", default={})


@contextmanager
def operation(identifier=None, target=None):
    scope = _target.set(target if isinstance(target, str) else _target.get())
    token = _active.set(identifier or _active.get() or uuid.uuid4().hex[:10])
    try:
        yield
    finally:
        _target.reset(scope)
        _active.reset(token)


@contextmanager
def request(provider, source, retry=0, batch=0):
    token = _request.set({"provider": provider, "source": source, "retry": retry, "batch": batch})
    try:
        yield
    finally:
        _request.reset(token)


def log(path, task, model, usage, secs, ok, continuation=0, skipped=""):
    info = _request.get()
    reason = (
        "截断续写"
        if continuation
        else "格式重试"
        if info.get("retry")
        else "导演稿返修"
        if task == "director_repair"
        else "正常"
    )
    row = {
        **info,
        "target": _target.get(),
        "at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "task": task,
        "model": model,
        "operation": _active.get() or uuid.uuid4().hex[:10],
        "reason": skipped or reason,
        "in": usage.get("prompt_tokens"),
        "out": usage.get("completion_tokens"),
        "secs": round(secs, 2),
        "ok": ok,
        "skipped": bool(skipped),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def history(path, targets=None):
    try:
        with path.open(encoding="utf-8") as f:
            lines = deque(f, maxlen=5000)
    except OSError:
        return {}, []
    totals, recent = {}, deque(maxlen=100)
    fields = (
        "at",
        "task",
        "model",
        "operation",
        "reason",
        "provider",
        "source",
        "batch",
        "in",
        "out",
        "secs",
        "ok",
        "skipped",
    )
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict) or not isinstance(row.get("task"), str):
            continue
        if targets is not None and (not row.get("target") or row.get("target") not in targets):
            continue
        stat = totals.setdefault(row["task"], {"calls": 0, "in": 0, "out": 0, "unknown": 0, "failed": 0})
        if not row.get("skipped"):
            stat["calls"] += 1
            stat["failed"] += int(row.get("ok") is False)
            stat["unknown"] += int(row.get("in") is None or row.get("out") is None)
            for key in ("in", "out"):
                if isinstance(row.get(key), int):
                    stat[key] += row[key]
        recent.appendleft({k: row.get(k) for k in fields})
    return totals, list(recent)
