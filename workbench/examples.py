"""示例内容：把 examples/ 里的示范项目、草稿、对标条目复制进数据目录（已存在的不覆盖）。

首次启动时数据目录里一个项目都没有 → 自动载入一遍，新用户打开就能看到完整流程的样子（只自动跑一次）。
之后想补齐缺的示例：工作台运行时 POST /api/examples/import（设置页不再放「载入示例」按钮）。
"""
import shutil, sys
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


def import_all():
    """载入全部示例（已存在的跳过）。返回 {组: [这次新载入的编号]}。"""
    OP.ensure_dirs()
    made = {}
    for name, dst in GROUPS:
        s = SRC / name; made[name] = []
        if not s.exists(): continue
        for p in sorted(s.iterdir()):
            if not p.is_dir() or p.name.startswith((".", "_")): continue
            if not (dst / p.name).exists():
                shutil.copytree(p, dst / p.name); made[name].append(p.name)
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
