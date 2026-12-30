"""Local macOS integration run with a failing provider and a local stand-in for success."""
from pathlib import Path
from unittest.mock import patch
import tempfile
from test_cut_delivery import P


def main():
    import studio
    import tts
    import voice_source
    with tempfile.TemporaryDirectory(dir=P.PROJECTS.parent) as root, \
            patch.object(P,"PROJECTS",Path(root)/"projects"), \
            patch.object(tts,"active_provider",return_value="minimax"), \
            patch.object(tts,"cfg",return_value={"key":"fixture","default_voice":"first"}), \
            patch.object(tts,"synthesize",side_effect=tts.TTSError("offline")) as api:
        pid=P.create("校对配音",mode="tts")
        project=P.pdir(pid)
        text="今天我们来听一段简单的中文配音。"
        P.sh(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=270x480:rate=30",
              "-t","7","-c:v","libx264",str(project/"raw"/"screen.mp4")])
        doc={"record_mode":"tts","aspect":"9x16","lines":[{"text":text,"id":"L1","visual":{"type":"aroll"}}],
             "track_version":2,"materials":[{"id":"M1","from":"L1","to":"L1","type":"video","source":"screen.mp4"}],
             "aroll_shots":[],"screen_shots":[],"motion_shots":[]}
        P.jsave(project/"script.json",doc)
        P.save(pid,{**P.load(pid),"script":"script.json","bgm":"","packaging":"none"})
        plan=studio.handle({"text":"生成预览","mode":"current","pid":pid,"act":"plan"})
        token=studio.ACTIVE.set({**plan,"voice":plan["voice_default"]})
        try:
            assert P.run(pid,["transcribe","roughcut","captions","align"])
            P._running[pid].join()
        finally:
            studio.ACTIVE.reset(token)
        status=P.status(pid)
        assert status["stages"]["align"]["state"]=="done",status["log"][-4:]
        data=P.load(pid)
        old=project/"raw"/data["voice_audio"]
        assert "失败" in data["voice_note"] and old.exists()
        assert voice_source.local_file(P,pid,doc,plan["duration"])==old.name
        before=P.media_dur(project/"raw"/data["aroll"])

        def fixture(script,name,dst,provider,speed):
            assert script==text and name=="second" and speed==1.2
            P.sh(["ffmpeg","-v","error","-y","-i",str(old),"-af",f"atempo={speed}",dst])
            return {"chars":len(text)}
        api.side_effect=fixture
        P.delivery.update(P,pid,{"voice_audio":"","voice":"second","voice_speed":1.2})
        assert P.run(pid,["align","layouts","broll","timeline","preview"])
        P._running[pid].join()
        result=P.status(pid)
        assert result["stages"]["preview"]["state"]=="done",result["log"][-5:]
        assert not result.get("source_dirty")
        assert (P.W(pid)/"preview.mp4").stat().st_size>0
        assert old.exists() and not P.load(pid)["voice_audio"] and api.call_count==2
        after=P.media_dur(project/"raw"/P.load(pid)["aroll"])
        assert after<before-.15
        print("local seconds",before,"new seconds",after,"preview seconds",P.media_dur(P.W(pid)/"preview.mp4"))


if __name__=="__main__":
    main()
