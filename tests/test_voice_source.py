"""Agent narration and project editing, without contacting a voice provider."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from test_cut_delivery import P
import studio
import tts


class Narration(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(P,"PROJECTS",Path(tmp.name)))
        self.pid=P.create("音色测试",mode="tts")
        self.raw=P.pdir(self.pid)/"raw"
        self.doc={"lines":[{"id":"L1","text":"先听这句话。"}]}
        P.jsave(P.pdir(self.pid)/"script.json",self.doc)
        P.save(self.pid,{**self.project(),"script":"script.json","from_flow":"studio-offline"})
        self.cfg={"key":"fixture","default_voice":"speakerA"}
        self.enterContext(patch.object(tts,"cfg",return_value=self.cfg))
        self.enterContext(patch.object(tts,"active_provider",return_value="minimax"))
        self.enterContext(patch.object(P,"media_dur",return_value=2))
        self.enterContext(patch.object(P,"_tts_wrap",side_effect=lambda pid,p,src,dst:dst.write_bytes(src.read_bytes())))
        self.service=self.enterContext(patch.object(tts,"synthesize",side_effect=self.speak))
        self.req={"text":"生成预览","mode":"current","pid":self.pid,"policy":"subscription","act":"plan"}

    def project(self):
        return P.load(self.pid)

    def speak(self,text,voice,dst,**kw):
        Path(dst).write_bytes(voice.encode())
        return {"chars":len(text)}

    def generate(self,request=None):
        token=studio.ACTIVE.set(request)
        try:
            return P.tts_aroll(self.pid,self.project())
        finally:
            studio.ACTIVE.reset(token)

    def test_defaults_and_authorization(self):
        plan=studio.handle(self.req)
        self.assertEqual(plan["voice_default"],"minimax")
        self.assertIn("speakerA",plan["voice_label"])
        self.assertNotIn("fixture",str(plan))
        start={**self.req,"act":"start","confirmed":True,"model_stamp":plan["model_stamp"],"voice_stamp":plan["voice_stamp"]}
        with self.assertRaisesRegex(ValueError,"确认当前配音"):
            studio.handle(start)
        with self.assertRaisesRegex(ValueError,"设置已变"):
            studio.handle({**start,"voice_confirm":True,"voice_stamp":"stale"})
        self.assertEqual(studio.handle({**self.req,"policy":"local"})["voice_default"],"local")
        with patch.object(tts,"cfg",return_value={}):
            self.assertEqual(studio.handle(self.req)["voice_default"],"local")
        self.service.assert_not_called()

    def test_previous_auto_file_cannot_mask_new_voice(self):
        old=self.raw/"本机配音-1234567890ab.wav"
        old.write_bytes(b"local")
        P.save(self.pid,{**self.project(),"voice_audio":old.name,"voice":"speakerB"})
        plan=studio.handle(self.req)
        self.generate({**plan,"voice":plan["voice_default"]})
        self.assertEqual(self.service.call_args.args[1],"speakerB")
        self.assertFalse(self.project().get("voice_audio"))
        self.assertEqual(old.read_bytes(),b"local")
        self.generate()
        self.service.assert_called_once()
        P.delivery.update(P,self.pid,{"voice_speed":1.2})
        self.generate()
        self.assertEqual(self.service.call_args.kwargs["speed"],1.2)
        self.assertEqual(self.service.call_count,2)

    def test_manual_binding_and_preview_rebuild(self):
        src=self.raw/"自己录音.wav"
        src.write_bytes(b"own")
        P.jsave(P.W(self.pid)/"roughcut.json",{"cuts":[]})
        P.delivery.update(P,self.pid,{"voice_audio":src.name})
        self.assertEqual(studio.handle(self.req)["voice_default"],"local")
        self.generate({"voice":"local"})
        self.service.assert_not_called()
        with self.assertRaisesRegex(ValueError,"配音"):
            P.delivery.update(P,self.pid,{"voice":"speakerB"})
        P.delivery.update(P,self.pid,{"voice":"speakerB","voice_audio":""})
        with patch.object(P,"_run") as run:
            self.assertTrue(P.run(self.pid,["align","layouts","broll","timeline","preview"]))
            P._running[self.pid].join()
            run.assert_called_once_with(self.pid,P.AUTO)
        self.generate()
        self.assertEqual((self.raw/self.project()["aroll"]).read_bytes(),b"speakerB")
        self.assertEqual(src.read_bytes(),b"own")

    def test_agent_fallback_only_for_service_failure(self):
        import voice_source
        plan=studio.handle(self.req)
        req={**plan,"voice":"minimax"}
        local=self.raw/"本机配音-1234567890ab.wav"
        local.write_bytes(b"offline")
        with patch.object(voice_source,"local_file",return_value=local.name) as fallback:
            with self.assertRaisesRegex(ValueError,"授权"):
                self.generate({**req,"voice_stamp":"wrong"})
            fallback.assert_not_called()
            self.service.side_effect=tts.TTSError("sensitive details")
            with self.assertRaises(tts.TTSError):
                self.generate()
            fallback.assert_not_called()
            self.generate(req)
            self.assertNotIn("sensitive",str(self.project()))
            self.assertEqual(self.project()["voice_audio"],local.name)
            self.assertIn("失败",self.project()["voice_note"])
            self.assertFalse(list(P.W(self.pid).glob("配音-*.mp3")))
            self.service.side_effect=self.speak
            self.generate(req)
            self.assertFalse(self.project().get("voice_audio"))
            self.assertFalse(self.project().get("voice_note"))

    def test_missing_configuration_uses_offline_and_explicit_file_is_preserved(self):
        import voice_source
        src=self.raw/"本机配音-1234567890ab.wav"
        src.write_bytes(b"local")
        with patch.object(tts,"cfg",return_value={}),patch.object(voice_source,"local_file",return_value=src.name):
            plan=studio.handle(self.req)
            self.generate({"voice":plan["voice_default"],"voice_reason":plan["voice_reason"]})
        self.assertIn("未配置",self.project()["voice_note"])
        P.delivery.update(P,self.pid,{"voice_audio":src.name})
        self.assertTrue(studio.handle(self.req)["voice_file"])
        self.generate({"voice":"local"})
        self.service.assert_not_called()
        self.assertFalse(self.project()["voice_note"])
        with self.assertRaises(ValueError):
            P.delivery.update(P,self.pid,{"voice_speed":0})
        with self.assertRaises(ValueError):
            P.delivery.update(P,self.pid,{"voice_audio":"../bad.wav"})

    def test_windows_speech_treats_text_as_data(self):
        import voice_source
        with patch.object(voice_source.sys,"platform","win32"),patch.object(voice_source.subprocess,"run") as run:
            path=voice_source.read_aloud(self.raw,"中文配音")
            self.assertEqual(path.suffix,".wav")
            self.assertNotIn("中文配音",str(run.call_args.args))
            self.assertEqual((self.raw/"speech.txt").read_text(encoding="utf-8"),"中文配音")

    def test_unusable_response_is_not_cached(self):
        import voice_source
        plan=studio.handle(self.req)
        self.service.side_effect=lambda *args,**kwargs:{"chars":2}
        with patch.object(voice_source,"local_file",side_effect=ValueError("no speaker")):
            with self.assertRaisesRegex(ValueError,"本机朗读也不可用"):
                self.generate({**plan,"voice":plan["voice_default"]})
        self.assertFalse(self.project().get("aroll"))
        self.assertFalse(list(P.W(self.pid).glob("配音-*.mp3")))


if __name__ == "__main__":
    unittest.main(argv=["test_voice_source"])
