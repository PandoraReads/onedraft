"""Check the same aligned transient in a rendered MP4 and an isolated editable draft."""
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np
from test_cut_delivery import P,compiler
import audio_lib


class PaceDelivery(unittest.TestCase):
    def test_anchor(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(P,"PROJECTS",Path(tmp)),patch.object(compiler,"DRAFTS",tmp):
            pid=P.create("节奏测试",aspect="16x9",mode="talking")
            raw=P.pdir(pid)/"raw"
            work=P.W(pid)
            work.mkdir(exist_ok=True)
            ticks=raw/"ticks.wav"
            with wave.open(str(ticks),"wb") as f:
                f.setparams((1,2,8000,0,"NONE","not compressed"))
                signal=np.zeros(8000*8,dtype="<i2")
                signal[800::4000]=5000
                signal[28800]=29000
                f.writeframes(signal.tobytes())
            P.sh(["ffmpeg","-v","error","-f","lavfi","-i","color=gray:size=320x180:rate=30",
                  "-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t","6","-c:v","libx264","-c:a","aac",str(raw/"take.mp4")])
            P.save(pid,{**P.load(pid),"pace":"music","bgm":"ticks","bgm_volume":.8,"packaging":"none",
                        "script":"script.json","aroll":"take.mp4","look":""})
            P.jsave(work/"roughcut.json",{"cuts":[{"src_start":0,"src_end":6}]})
            P.jsave(work/"captions.json",{"captions":[]})
            P.jsave(work/"transcript_cut.json",{"segments":[]})
            lines=[{"id":k,"text":"验证时间","visual":{"type":"aroll"}} for k in ("A","B")]
            P.jsave(work/"align.json",[{"id":l["id"],"start":3*i,"end":3*i+2.9,"span_end":3*i+3} for i,l in enumerate(lines)])
            P.jsave(P.pdir(pid)/"script.json",{"lines":lines,"edit_design":{"key_line":"B"}})
            with patch.object(audio_lib,"lookup",return_value=("custom-test","ticks",str(ticks))):
                P.stage_timeline(pid,{"log":[]})
                tl=P.jload(work/"timeline.json")
                self.assertAlmostEqual(tl["bgm"]["offset"],.6)
                P.stage_preview(pid,{"log":[]})
                audio=subprocess.check_output(["ffmpeg","-v","error","-i",str(work/"preview.mp4"),"-vn",
                                               "-ac","1","-ar","8000","-f","s16le","-"])
                peak=abs(np.frombuffer(audio,dtype="<i2")).argmax()/8000
                self.assertAlmostEqual(peak,3,delta=.03)
                draft=compiler.compile_timeline(tl,name="pulse")
                content=P.jload(Path(tmp)/draft/"draft_content.json")
                segment=next(t for t in content["tracks"] if t.get("name")=="背景音乐")["segments"][0]
                self.assertEqual(segment["source_timerange"]["start"],600000)
                self.assertAlmostEqual(content["duration"]/1e6,6,delta=.034)


if __name__=="__main__":
    unittest.main()
