"""Offline contract checks for the material editor's assistant."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_assembly import P, app, bank, FILES, A, B
import ai


class Assistant(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(patch.object(P, "PROJECTS", Path(folder.name)))
        self.enterContext(patch.object(bank, "view", return_value=FILES))
        self.model = self.enterContext(patch.object(ai, "chat_json_msgs"))
        self.pid = P.create("素材测试", mode="footage")
        self.doc = {"clips":[A, B]}
        self.rev = self.call("view")["revision"]
        self.rev = self.call("save", plan=self.doc)["revision"]
        self.ask = dict(confirmed=True, message="加快第一段", selection=["A"], names=["a.mp4"], provider="mock")

    def call(self, action, **kw):
        return app.handle(P, self.pid, {"act":action, "revision":getattr(self, "rev", ""), **kw})

    def test_selection_proposal_and_undo(self):
        self.model.return_value = {"reply":"可以调整第一段速度。", "edits":[{"id":"A","speed":1.2}]}
        msg = self.call("agent_chat", **self.ask)["agent_msg"]
        self.assertEqual(self.model.call_args.args[0], "project_agent")
        self.assertEqual(self.model.call_args.kwargs["provider"], "mock")
        info = json.loads(self.model.call_args.args[1][-1]["content"])
        self.assertEqual(info["context"]["selection"], ["A"])
        self.assertEqual(len(info["context"]["assets"]), 1)
        self.assertEqual(app.read(P,self.pid)["plan"], self.doc)
        candidate = self.call("agent_review", msg_id=msg["id"])
        self.assertEqual(candidate["proposal"]["clips"], [{**A,"speed":1.2},B])
        self.assertEqual(app.read(P,self.pid)["plan"], self.doc)
        self.rev = self.call("save",plan=candidate["proposal"])["revision"]
        with self.assertRaisesRegex(ValueError, "变化"):
            self.call("agent_review", msg_id=msg["id"])
        self.assertEqual(self.call("undo")["plan"], self.doc)
        self.assertFalse((P.pdir(self.pid)/"script.json").exists())

    def test_selected_motion_compositing(self):
        motion={"id":"M","from":"A","to":"A","layout":"numbered-list","mode":"full",
                "data":{"items":[{"text":"讲解"}]}}
        self.rev=self.call("save",plan={**self.doc,"motions":[motion]})["revision"]
        self.model.return_value={"reply":"调整合成","edits":[{"id":"M","mode":"inset","corner":"bl"}]}
        answer=self.call("agent_chat",**self.ask)["agent_msg"]
        candidate=self.call("agent_review",msg_id=answer["id"])
        self.assertEqual(candidate["proposal"]["motions"][0]["mode"],"inset")
        self.assertEqual(app.read(P,self.pid)["plan"]["motions"][0]["mode"],"full")
        with self.assertRaises(ValueError):
            self.call("agent_chat",**{**self.ask,"selection":["B"]})

    def test_chat_and_history_isolation(self):
        self.model.return_value = {"reply":"先选择素材。","ops":[{"op":"trigger_recut"}]}
        reply = self.call("agent_chat", **self.ask)
        self.assertFalse(reply["agent_msg"].get("ops"))
        self.assertEqual(len(self.call("agent_history")["messages"]), 2)
        other = P.create("另一个项目",mode="footage")
        self.assertFalse(app.handle(P, other, {"act":"agent_history"})["messages"])
        self.call("agent_clear")
        self.assertFalse(self.call("agent_history")["messages"])
        self.assertEqual(app.read(P,self.pid)["plan"],self.doc)

    def test_reject_stale_unconfirmed_and_wrong_targets(self):
        for bad in [{"selection":["missing"]},{"confirmed":False},{"revision":"old"}]:
            with self.assertRaises(ValueError):
                self.call("agent_chat",**{**self.ask,**bad})
        self.model.assert_not_called()
        for edit in [{"id":"B","speed":2},{"id":"A","source":"b.mp4"},{"id":"A","speed":80}]:
            self.model.return_value={"reply":"建议","edits":[edit]}
            with self.assertRaises(ValueError):
                self.call("agent_chat",**self.ask)
        self.assertEqual(app.read(P,self.pid)["plan"], self.doc)


if __name__ == "__main__":
    unittest.main()
