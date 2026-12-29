"""导出已在独立数据目录完成预览的四个内置示例。输出到新目录，供核对后放入 examples。"""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"workbench"))
import assembly
from track_engine import _digest

INTERN = "demo-01-intern"
FOOTAGE = ("demo-02-vlog", "demo-03-mix")
LESSON = "demo-04-lesson"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    text = json.dumps(data, ensure_ascii=False, indent=1)
    if re.search(r'/(?:Users|home|private|tmp)/|[A-Za-z]:\\\\', text):
        raise ValueError(f"{path.name} 包含本机路径")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text+"\n", encoding="utf-8")


def copy_asset(root, out, relative):
    src = (root / relative).resolve(strict=True)
    if not src.is_relative_to(root) or src != root / relative:
        raise ValueError("示例文件必须位于项目内")
    dst = out / relative
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix == ".json":
        write(dst, read(src))
    else:
        shutil.copyfile(src, dst)


def footage(src, out, project):
    base = Path("work/footage")
    state = read(src/"assembly.json")
    ready = read(src/base/"ready.json")
    files = {name: read(src/base/(stamp+".json")) for name, stamp in ready["stamps"].items()
             if re.fullmatch(r"[0-9a-f]{24}", stamp)}
    timeline = read(src/base/"timeline.json")
    if (assembly.revision(state, files, project) != ready["revision"]
            or _digest(timeline) != ready["hash"] or ready["settings"] != assembly.settings(project)):
        raise ValueError(f"{src.name} 需要重新生成预览")
    for record in files.values():
        for shot in record["shots"]:
            if shot.get("frame"):
                copy_asset(src, out, base/shot["frame"])

    def portable(value):
        if isinstance(value, list):
            return [portable(item) for item in value]
        if isinstance(value, dict):
            return {k: portable(item) for k, item in value.items()}
        if isinstance(value, str) and Path(value).is_absolute():
            relative = Path(value).resolve(strict=True).relative_to(src)
            if relative.parent not in (Path("raw"), base):
                raise ValueError("时间线引用了项目外的资源")
            copy_asset(src, out, relative)
            return (Path("projects")/src.name/relative).as_posix()
        return value

    write(out/"assembly.json", {**state, "history": [], "redo": []})
    copy_asset(src, out, base/"preview.mp4")
    write(out/base/"timeline.json", portable(timeline))
    write(out/base/"bundle.json", {"files": files, "captions": ready["captions"], "warnings": ready["warnings"]})


def directed(src, out):
    stages = read(src/"status.json")["stages"]
    if stages["preview"]["state"] != "done":
        raise ValueError("请先生成讲解项目预览")
    write(out/"status.json", {"stages": {k: v for k,v in stages.items() if k != "push"}, "log": []})
    copy_asset(src, out, "captions_fix.json")
    for name in ("align", "captions", "edit_report", "roughcut", "transcript", "transcript_cut"):
        copy_asset(src, out, f"work/{name}.json")
    # 安装后按实际文件重建校验信息，避免沿用导出机器的时间戳。
    timeline = read(src/"work/timeline.json")
    write(out/"work/timeline.json", {k: v for k, v in timeline.items() if k != "input_revision"})
    copy_asset(src, out, "work/preview.mp4")
    for kind in ("motion", "sources"):
        index = Path("work/tracks")/(kind+".json")
        manifest = read(src/index)
        write(out/index, {k: v for k, v in manifest.items() if k != "raw"})
        for name in manifest["files"].values():
            copy_asset(src, out, index.parent/name)


def export(root, target):
    target.mkdir(parents=True, exist_ok=False)
    for pid in (INTERN, *FOOTAGE, LESSON):
        src, out = root/"projects"/pid, target/"projects"/pid
        project = read(src/"project.json")
        if project.get("demo") is not True or project["id"] != pid:
            raise ValueError("只允许导出指定的演示项目")
        copy_asset(src, out, "project.json")
        if project.get("script"):
            copy_asset(src, out, "script.json")
        if pid == INTERN:
            doc = read(src/"script.json")
            media = {project["aroll"], project["voice_audio"], *(m["source"] for m in doc["materials"])}
        else:
            media = {p.name for p in (src/"raw").iterdir() if p.suffix in (".mp4", ".wav")}
        for name in sorted(media):
            if Path(name).name != name or Path(name).suffix not in (".mp4", ".wav"):
                raise ValueError("示例素材必须为项目内的 MP4 或 WAV 文件")
            copy_asset(src, out, Path("raw")/name)
        if pid in FOOTAGE:
            footage(src, out, project)
        else:
            directed(src, out)
            for name in ("draft.json", "voice.json", "script.json", "提词稿.md"):
                copy_asset(root, target, Path("scripts")/pid/name)
            cover = Path("scripts")/pid/"cover.jpg"
            if (root/cover).is_file():
                copy_asset(root, target, cover)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    export(args.data.resolve(strict=True), args.target.resolve())
