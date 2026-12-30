"""Per-project corrections apply when regenerating captions and never change the source."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"workbench"))


def test_caption_fixes():
    import pipeline as P

    with TemporaryDirectory() as tmp, patch.object(P, "PROJECTS", Path(tmp)):
        work = P.W("lesson")
        raw = "我们的预定"
        source = {"segments": [{"tokens": [{"t": t, "start": i*.3} for i,t in enumerate(raw)],
                                "start": 0, "end": 1.8}]}
        P.jsave(work/"transcript_cut.json", source)
        P.stage_captions("lesson", {})
        assert P.jload(work/"captions.json")["captions"][0]["text"] == raw
        fixes = work.parent/"captions_fix.json"
        P.jsave(fixes, {"预定": "预订"})
        P.stage_captions("lesson", {})
        assert P.jload(work/"captions.json")["captions"][0]["text"] == "我们的预订"
        assert P.jload(work/"transcript_cut.json") == source
        for bad in ([], {"": "无效"}, {"文字": 42}):
            P.jsave(fixes, bad)
            try:
                P.stage_captions("lesson", {})
            except ValueError as exc:
                assert "captions_fix.json" in str(exc)
            else:
                raise AssertionError(json.dumps(bad))


if __name__ == "__main__":
    test_caption_fixes()
