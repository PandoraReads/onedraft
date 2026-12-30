"""Project-local history of explicitly confirmed motion applications."""

from datetime import datetime, timezone
import json
import os
import re

import layout_cache


def _project_root(P, pid):
    if not isinstance(pid, str) or not pid or pid in (".", "..") or any(c in pid for c in "/\\\0"):
        raise ValueError("项目编号无效")
    root = P.pdir(pid)
    if root.is_symlink() or root.resolve().parent != P.PROJECTS.resolve():
        raise ValueError("项目目录无效")
    return root


def _directory(root):
    directory = root / "motion_adoptions"
    if directory.is_symlink():
        raise ValueError("采用记录目录无效")
    return directory


def _read(path):
    if path.is_symlink() or not path.is_file():
        return None
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None
    return doc if isinstance(doc, dict) else None


def _target(folder, record):
    return folder / (record["id"] + ".json")


def _matches(P, root, entry):
    rel = entry.get("script")
    if not isinstance(rel, str):
        return False
    path = root / rel
    if not path.resolve().is_relative_to(root.resolve()):
        return False
    doc = _read(path)
    return (doc is not None and _identity(path) != entry.get("previous")
            and P.TE._digest(doc) == entry.get("digest"))


def _identity(path):
    stat = path.stat()
    return [stat.st_dev, stat.st_ino, stat.st_mtime_ns]


def _recover(P, root, pending):
    entry = _read(pending)
    record = entry.get("record") if entry else None
    if not isinstance(record, dict) or not re.fullmatch(r"[a-f0-9]{64}", str(record.get("id"))):
        return
    if _matches(P, root, entry):
        os.replace(pending, _target(pending.parent, record))


def history(P, project=None, layout=None):
    if layout is not None:
        layout_cache.validate_name(layout)
    if project is not None:
        roots = [_project_root(P, project)]
    elif P.PROJECTS.exists():
        roots = [root for root in P.PROJECTS.iterdir() if root.is_dir() and not root.is_symlink()]
    else:
        roots = []
    with P._lock:
        items = []
        for root in roots:
            folder = root / "motion_adoptions"
            if folder.is_symlink():
                continue
            for pending in folder.glob("pending-*.json"):
                _recover(P, root, pending)
            for path in folder.glob("*.json"):
                if not re.fullmatch(r"[a-f0-9]{64}\.json", path.name):
                    continue
                entry = _read(path) or {}
                item = entry.get("record")
                if (isinstance(item, dict) and item.get("project") == root.name
                        and isinstance(item.get("adopted_at"), str) and (layout is None or item.get("layout") == layout)):
                    items.append(item)
    return {"items": sorted(items, key=lambda row: row["adopted_at"], reverse=True)}


def apply(P, path, draft, result):
    """Called under the pipeline lock after receipt, version and project checks."""
    pid = result["project"]
    root = _project_root(P, pid)
    folder = _directory(root)
    folder.mkdir(exist_ok=True)
    record = {name: result[name] for name in (
        "project", "project_title", "line", "layout", "label", "style", "aspect", "version", "source"
    )}
    record["clip"] = result["change"].get("id")
    record["id"] = P.TE._digest([pid, record["line"], record["clip"], record["version"], result["change"]])
    target = _target(folder, record)
    existing = (_read(target) or {}).get("record")
    if existing:
        return P.TE.store_script(P, pid, path, draft), existing
    record["adopted_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    pending = folder / ("pending-" + target.name)
    entry = {
        "record": record, "script": path.relative_to(root).as_posix(),
        "digest": P.TE._digest(draft), "previous": _identity(path),
    }
    P.TE._atomic(pending, entry)
    try:
        backup = P.TE.store_script(P, pid, path, draft)
    except Exception:
        if not _matches(P, root, entry):
            pending.unlink(missing_ok=True)
        raise
    os.replace(pending, target)
    return backup, record
