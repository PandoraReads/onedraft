import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"workbench"))
import track_plan as TP
import writer


class DirectorTracks(unittest.TestCase):
    def test_writer_and_validator(self):
        sample=json.loads(writer.sample_text())
        self.assertEqual(sample["track_version"],2)
        self.assertEqual(len(sample["motion_shots"]),1)
        self.assertEqual(sample["motion_shots"][0]["events"][-1]["at"],"L3")
        voice={**sample,"confirmed_at":"test","topic":"阅读","opening":"开场","title_options":["读"],"chapters":["练习"],"aspect":"16x9"}
        with tempfile.TemporaryDirectory() as d, patch.object(writer,"cdir",return_value=Path(d)), \
             patch.object(writer,"get_voice",return_value=voice), patch.object(writer,"log"), \
             patch.object(writer,"packaging",return_value={}), patch.object(writer.D,"get_picks",return_value=[]), \
             patch.object(writer,"broll_rule",return_value=""), patch.object(writer.ai,"chat",side_effect=AssertionError), \
             patch.object(writer.ai,"chat_json",side_effect=[{"items":[]},sample]) as model:
            result=writer.gen_director({},"demo")
            self.assertFalse(result["errors"])
            self.assertIn("motion_shots",model.call_args.args[2])
            self.assertIn("reveal",model.call_args.args[2])
            path=Path(d)/"script.json"
            doc=json.loads(path.read_text())
            self.assertEqual(doc["motion_shots"],sample["motion_shots"])
            self.assertEqual(TP.project(doc)["lines"][2]["visual"]["type"],"layout")
            with self.assertRaises(ValueError):
                TP.replace_range(doc,{"L2"}, {"lines":[]})
            no_page=TP.replace_range(doc,{"L2","L3"},{"lines":doc["lines"][1:3]})
            self.assertEqual(no_page["motion_shots"],[])
            doc["motion_shots"][0]["to"]="L1"
            path.write_text(json.dumps(doc))
            self.assertTrue(writer.run_check(path)[1])


if __name__=="__main__":
    unittest.main()
