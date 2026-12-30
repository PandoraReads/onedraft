"""Install into a fresh profile with checkout timestamps, then reopen every example."""
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
IDS = ["demo-01-intern", "demo-02-vlog", "demo-03-mix", "demo-04-lesson"]


def sources(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key in ("src", "roughcut") and isinstance(item, str):
                yield item
            else:
                yield from sources(item)
    if isinstance(value, list):
        for item in value:
            yield from sources(item)


@patch.dict(os.environ)
def test_examples():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        os.environ.update(ONEDRAFT_HOME=str(root/"home"), ONEDRAFT_DATA_DIR=str(root/"用户 数据"))
        sys.path.insert(0, str(ROOT/"workbench"))
        import assembly
        import examples
        import od_paths as paths
        import pipeline as P
        import track_engine

        src = root/"examples"
        shutil.copytree(ROOT/"examples", src, copy_function=shutil.copyfile)
        for media in src.glob("projects/*/raw/*"):
            os.utime(media, (1500000000, 1500000000))
        with patch.object(examples, "SRC", src):
            assert examples.auto_first_run()["projects"] == IDS
            assert not examples.auto_first_run()
            for pid in IDS:
                p = P.load(pid)
                assert p["id"] == pid and p["demo"] and not p.get("test")
                folder = P.W(pid)
                if p["mode"] == "footage":
                    folder = folder/"footage"
                    view = assembly.handle(P, pid, {"act": "view"})
                    assert view["ready"] and not view["plan_issue"], pid
                    assert set(view["files"]) == set(P.raw_files(pid))
                    for record in view["files"].values():
                        for shot in record["shots"]:
                            if shot.get("frame"):
                                assert shot["frame"].startswith(record["stamp"])
                                assert (folder/shot["frame"]).is_file()
                else:
                    script = P._script(pid, p)
                    assert script["motion_shots"]
                    if pid == IDS[0]:
                        assert p["mode"] == "tts" and "AI 实习生三步法" in p["title"]
                        assert p["packaging"] == "od-verdict" and not p.get("bgm")
                        assert not script.get("finishing") and len(script["materials"]) == 5
                        assert len(script["motion_shots"]) == 2
                        assert len([line for line in script["lines"] if line.get("transition")]) == 4
                        assert P.jload(folder/"align.json")[-1]["span_end"] > 60
                        expected = {p["aroll"], p["voice_audio"], *(m["source"] for m in script["materials"])}
                        assert {f.name for f in (P.pdir(pid)/"raw").iterdir() if not f.name.startswith(".")} == expected
                        assert P.tts_aroll(pid, p) == "配音没变，沿用"
                    else:
                        assert pid == IDS[-1] and p["mode"] == "talking" and script["screen_shots"]
                    assert (paths.DATA_ROOT/p["script_src"]).read_bytes() == (P.pdir(pid)/"script.json").read_bytes()
                    assert P.status(pid)["stages"]["preview"]["state"] == "done"
                timeline = json.loads((folder/"timeline.json").read_text(encoding="utf-8"))
                if pid == IDS[0]:
                    draft = (paths.DATA_ROOT/p["script_src"]).parent
                    voice = P.jload(draft/"voice.json")
                    assert [name for _, name, _ in timeline["chapter_times"]] == script["chapters"]
                    assert voice["confirmed_at"] and voice["chapters"] == script["chapters"]
                    assert [line["text"] for line in voice["lines"]] == [line["text"] for line in script["lines"]]
                    assert (draft/"cover.jpg").stat().st_size > 1000
                assert (folder/"preview.mp4").stat().st_size > 10000
                for ref in sources(timeline):
                    assert ref.startswith("projects/"+pid+"/") and Path(paths.resolve(ref)).is_file(), ref
                if p["mode"] == "footage":
                    ready = P.jload(folder/"ready.json")
                    assert timeline["assembly_revision"] == view["revision"]
                    assert ready["hash"] == track_engine._digest(timeline)
                else:
                    track_engine.require_current(P, pid, p, timeline)
                    P.delivery.check_preview(P,pid,timeline)
            original = assembly.handle(P, IDS[1], {"act": "view"})
            child = P.derive(IDS[1])
            derived = assembly.handle(P, child, {"act": "view"})
            assert len(derived["plan"]["clips"]) == len(original["plan"]["clips"]) > 0
            assert derived["files"].keys() == original["files"].keys() and not derived["ready"]
            for name in derived["files"]:
                assert not (P.pdir(child)/"raw"/name).samefile(P.pdir(IDS[1])/"raw"/name)
            saved = P.pdir(IDS[0])/"project.json"
            saved.write_text('{"title":"我的修改"}', encoding="utf-8")
            assert not examples.import_all()["projects"]
            assert P.load(IDS[0])["title"] == "我的修改"


if __name__ == "__main__":
    test_examples()
