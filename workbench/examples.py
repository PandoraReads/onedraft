"""示例内容：把 examples/ 里的示范项目、草稿、对标条目复制进数据目录（已存在的不覆盖）。

首次启动时数据目录里一个项目都没有 → 自动载入一遍，新用户打开就能看到完整流程的样子（只自动跑一次）。
之后想补齐缺的示例：工作台运行时 POST /api/examples/import（设置页不再放「载入示例」按钮）。
"""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

SRC = OP.CODE_ROOT / "examples"
GROUPS = (("projects", OP.PROJECTS), ("scripts", OP.SCRIPTS), ("breakdown", OP.BREAKDOWN))


def _ids(name):
    s = SRC / name
    return sorted(p.name for p in s.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))) if s.exists() else []


def installed():
    """已经载入数据目录的示例：{组: [已载入的编号]}。"""
    return {name: [n for n in _ids(name) if (dst / n).exists()] for name, dst in GROUPS}


def _prepare_footage(project):
    """Git 和安装器会重写时间戳。仅对新副本重建索引，不动用户已编辑的项目。"""
    folder = project / "work" / "footage"
    manifest = folder / "bundle.json"
    if not manifest.is_file():
        return
    import assembly
    from cut_index import signature
    from track_engine import _digest, _atomic

    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))

    def reindex(name, record):
        if Path(name).name != name or name != record["name"] or name in (".", ".."):
            raise ValueError("示例素材名无效")
        stamp = signature(project / "raw" / name)

        def reframe(shot):
            old = shot.get("frame")
            if not old:
                return shot
            if not re.fullmatch(r"[a-f0-9]{24}_[0-9]+\.jpg", old):
                raise ValueError("示例关键帧文件名无效")
            new = stamp + old[24:]
            if new != old:
                (folder / old).rename(folder / new)
            return {**shot, "frame": new}

        updated = {**record, "stamp": stamp, "shots": [reframe(s) for s in record["shots"]]}
        _atomic(folder / (stamp+".json"), updated)
        return updated

    bundle = read(manifest)
    files = {name: reindex(name, item) for name, item in bundle["files"].items()}
    settings = read(project / "project.json")
    revision = assembly.revision(read(project / "assembly.json"), files, settings)
    timeline = {**read(folder / "timeline.json"), "assembly_revision": revision}
    _atomic(folder / "timeline.json", timeline)
    _atomic(folder / "ready.json", {
        "revision": revision, "hash": _digest(timeline), "settings": assembly.settings(settings),
        "stamps": {name: item["stamp"] for name, item in files.items()},
        "captions": bundle["captions"], "warnings": bundle["warnings"],
    })
    manifest.unlink()


def _prepare_directed(pid):
    """仅为首次复制的完整示例重建本机文件时间戳和预览校验信息。"""
    import pipeline as P

    settings = P.load(pid)
    work = P.W(pid)
    timeline = P.jload(work/"timeline.json")
    P.TE.require_current(P, pid, settings, timeline)
    if settings.get("voice_audio"):
        src = P.pdir(pid)/"raw"/settings["voice_audio"]
        settings = {**settings, "tts_hash": P.own_voice_hash(src, settings["aspect"])}
        P.TE._atomic(P.pdir(pid)/"project.json", settings)
    sources = work/"tracks"/"sources.json"
    P.TE._atomic(sources, {**P.jload(sources), "raw": P.delivery.raw_versions(P, pid)})
    current = {**timeline, "input_revision": P.delivery.revision(P, pid, settings)}
    P.TE._atomic(work/"timeline.json", current)
    P.delivery.record_preview(P, pid, current)


def import_all():
    """载入全部示例（已存在的跳过）。返回 {组: [这次新载入的编号]}。"""
    OP.ensure_dirs()
    made = {}
    for name, dst in GROUPS:
        s = SRC / name; made[name] = []
        if not s.exists(): continue
        for p in sorted(s.iterdir()):
            if not p.is_dir() or p.name.startswith((".", "_")): continue
            target = dst / p.name
            if target.exists():
                continue
            with tempfile.TemporaryDirectory(dir=dst, prefix=".import-") as temp:
                staged = shutil.copytree(p, Path(temp) / p.name)
                if name == "projects":
                    _prepare_footage(staged)
                if not target.exists():
                    staged.rename(target)
                    if name == "projects" and p.name in ("demo-01-intern", "demo-04-lesson"):
                        _prepare_directed(p.name)
                    made[name].append(p.name)
        for f in sorted(s.glob("*.md")):   # 顶层文件（如 breakdown/products.md 模板）
            if not (dst / f.name).exists(): shutil.copy2(f, dst / f.name)
    return made


def auto_first_run():
    """数据目录里一个项目都没有时自动载入示例。只自动跑一次（记在配置目录里），之后用户删光了也不会再塞回来。"""
    OP.ensure_dirs()
    mark = OP.CONF_DIR / ".examples_seen"
    if mark.exists(): return {}
    try: mark.write_text(time_stamp(), encoding="utf-8")
    except Exception: pass
    if any(OP.PROJECTS.iterdir()): return {}
    return import_all()


def time_stamp():
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")
