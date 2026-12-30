"""Use real ffmpeg and a temporary draft directory. No external model or real project."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_cut_delivery import P,assembly,media,compiler
import ai


class Workflow(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        for ctx in (patch.object(P,"PROJECTS",self.root),patch.object(compiler,"DRAFTS",temp.name)):
            ctx.start()
            self.addCleanup(ctx.stop)
        self.pid=P.create("试剪",aspect="16x9",mode="footage",video_type="tutorial")
        self.raw=P.pdir(self.pid)/"raw"
        media(self.raw)
        self.state=assembly.handle(P,self.pid,{"act":"view"})

    def call(self,act,**kw):
        v=assembly.handle(P,self.pid,dict(act=act,revision=self.state["revision"],**kw))
        if "revision" in v:
            self.state=v
        return v

    def test_realign(self):
        self.call("scan")
        with patch.object(P,"screen_transcript",return_value={"segments":[{"tokens":[
            {"t":"开头","start":.3},{"t":"核对","start":2}]}]}):
            self.call("speech",name="b.mp4")
        self.call("mark",name="a.mp4",shots=[
            dict(start=0,end=1,tag="keep",label="开始"),dict(start=1,end=2,tag="skip",label="等待"),
            dict(start=2,end=4,tag="keep",label="核对")])
        pair=dict(screen="a.mp4",voice="b.mp4")
        with patch.object(P,"_script",return_value={"lines":[dict(id="L1",text="开头检查")]}):
            match=self.call("match",**pair)
            self.assertEqual(match["changes"],self.call("compare",name="b.mp4")["changes"])
        self.assertEqual(match["anchors"],[dict(source=2,target=2)])
        d=self.call("pair",**pair,anchors=match["anchors"])["proposal"]
        self.call("save",plan=d)
        changed=self.call("pair",**pair,anchors=[dict(source=2,target=2.5)])
        self.assertEqual(changed["timeline"]["clips"][1]["start"],2.5)
        self.assertEqual(self.call("view")["plan"],d)
        page={"pages":[{"title":"核对","items":[{"text":"确认"}],"steps":[{"clip":2,"mode":"inset","item":1}]}]}
        with patch.object(ai,"chat_json",return_value=page):
            proposal=self.call("arrange",confirmed=True)["proposal"]
        self.call("save",plan=proposal)
        paired=self.call("pair",**pair,anchors=[dict(source=2,target=2.3)])
        self.assertEqual(paired["proposal"]["motions"],proposal["motions"])
        self.assertEqual(paired["timeline"]["clips"][1]["start"],2.3)
        with patch.object(P,"render_layout",side_effect=lambda *args:args[-1].write_bytes((self.raw/"b.mp4").read_bytes())):
            ready=self.call("preview")
        self.assertEqual(ready["captions"][1]["text"],"核对")
        import cut_render
        marked=[dict(start=.1,t="hello",owner="A",segment=0),dict(start=.3,t="world",owner="A",segment=1)]
        self.assertEqual([c["text"] for c in cut_render.captions({"words":marked,"duration":1,"clips":[]})],["hello","world"])
        self.assertEqual(P.list_projects()[0]["phase"],"to_push")
        import paths
        timeline = P.jload(P.W(self.pid)/"footage"/"timeline.json")
        with patch.object(paths,"DRAFTS",str(self.root)), patch.object(P,"sh",return_value="草稿：临时"):
            compiler.compile_timeline(timeline,name="临时")
            self.assertEqual(self.call("push")["draft"],"临时")
        self.assertEqual(P.list_projects()[0]["phase"],"pushed")
        self.call("undo")
        self.assertEqual(P.list_projects()[0]["phase"],"todo")

    def test_confirmation_and_vision(self):
        self.call("scan")
        with patch.object(ai,"chat_json_msgs",return_value={"labels":["门口"]}) as send,patch.object(ai,"config",return_value={"tasks":{"source_vision":"vision"}}):
            with self.assertRaises(ValueError):
                self.call("vision",name="a.mp4")
            send.assert_not_called()
            self.call("vision",name="a.mp4",confirmed=True)
            self.assertEqual(send.call_args.args[0],"source_vision")
            self.assertEqual(self.state["files"]["a.mp4"]["shots"][0]["label"],"门口")
        with patch.object(ai,"chat_json",return_value={"cuts":[{"key":0,"why":"现场"}],"gaps":["缺少结果"]}) as chat:
            chosen=self.call("story",confirmed=True,names=["a.mp4"])
            self.assertEqual(chosen["gaps"],["缺少结果"])
            self.assertNotIn("b.mp4",chat.call_args.args[2])
        self.assertEqual(self.call("view")["version"],0)
        with self.assertRaises(ValueError):self.call("mark",name="a.mp4",shots=[])
        with self.assertRaises(ValueError):self.call("speech",name="../a.mp4")
        with self.assertRaises(ValueError):self.call("match",screen="gone",voice="none")
        with self.assertRaises(ValueError):self.call("undo")
        with self.assertRaises(ValueError):self.call("unknown")

    def test_still_and_reuse(self):
        subprocess.run(["ffmpeg","-v","error","-i",str(self.raw/"a.mp4"),"-frames:v","1",str(self.raw/"frame.png")],check=True)
        self.call("scan")
        c=dict(source="b.mp4",volume=1)
        clips=[{**c,"id":"a","in":0,"out":1.6,"speed":3},
               {**c,"id":"b","in":2,"out":2.16,"speed":.3},
               {**c,"id":"c","in":0,"out":1.6,"speed":3},
               {"source":"frame.png","id":"d","in":0,"out":.5}]
        self.call("save",plan={"clips":clips})
        msg=assembly.pipeline(P,self.pid,{},"preview")
        self.assertIn("2.10",msg)
        tl=P.jload(P.W(self.pid)/"footage/timeline.json")
        draft=compiler.compile_timeline(tl,name="reuse")
        tracks=P.jload(self.root/draft/"draft_content.json")["tracks"]
        cuts=next(t["segments"] for t in tracks if t["type"]=="video")
        self.assertEqual(len(cuts),4)
        for a,b in zip(cuts,cuts[1:]):
            r=a["target_timerange"]
            self.assertEqual(r["start"]+r["duration"],b["target_timerange"]["start"])


if __name__=="__main__":
    unittest.main()
