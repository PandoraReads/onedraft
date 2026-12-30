"""Offline end-to-end check, with temporary source, project and flow directories."""
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"workbench"),str(ROOT/"engine"),str(ROOT/"motion/tools")]
import studio as S
import flows
import pipeline as P


def wait(fid):
    limit=time.monotonic()+100
    while time.monotonic()<limit:
        info=S.handle({"act":"status","id":fid})
        if info["status"]!="running":
            assert info["status"]=="done",flows.get(fid)["steps"]
            return info
        time.sleep(.2)
    raise TimeoutError("预览未结束")


def test_production():
    with tempfile.TemporaryDirectory() as d, patch.object(P,"PROJECTS",Path(d)/"projects"), \
            patch.object(flows,"FDIR",Path(d)/"flows"),patch.object(flows,"FL",{}):
        pid=P.create("素材",mode="footage")
        raw=P.pdir(pid)/"raw"/"take.mp4"
        P.sh(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=640x360:rate=30",
              "-f","lavfi","-i","sine=frequency=440","-t","4","-c:v","libx264","-c:a","aac",str(raw)])
        request={"text":"只用本地素材剪成视频，横版","pid":pid,"act":"plan"}
        plan=S.handle(request)
        assert plan["mode"]=="footage" and plan["policy"]=="local"
        info=S.handle({**request,"act":"start","confirmed":True,"model_stamp":plan["model_stamp"]})
        done=wait(info["id"])
        assert done["pid"]!=pid and raw.exists() and done["report"]["duration"]>0
        assert (P.W(done["pid"])/"footage"/"preview.mp4").exists()
        assert not P.status(done["pid"]).get("draft")
        assert wait(S.handle({"act":"start","text":"生成预览","mode":"current","policy":"local",
                              "pid":done["pid"],"confirmed":True,"model_stamp":plan["model_stamp"]})["id"])["report"]


if __name__=="__main__":
    test_production()
