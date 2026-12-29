"""No model, library service or user project is needed by this suite."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'workbench'), str(ROOT / 'motion/tools')]
import pipeline as P
import track_plan as plan
import track_engine as engine
import track_motion as beats

CAT = json.loads((ROOT/'motion/catalog/layouts.json').read_text())
LINES = [{'id':f'L{i}', 'text':f'第{i}个例子', 'visual':{'type':'aroll'}} for i in range(1,6)]
AL = {row['id']:{'id':row['id'], 'start':i*2, 'end':i*2+1.6, 'span_end':i*2+2}
      for i,row in enumerate(LINES)}
PAGE = {'id':'S1','from':'L1','to':'L3','layout':'numbered-list','mode':'overlay',
        'target':'M1','data':{'title':'阅读', 'items':[{'text':s} for s in ('读','查','写')]},
        'events':[{'at':f'L{i}', 'action':'reveal','index':i} for i in range(1,4)]}
MAT = {'id':'M1','from':'L1','to':'L3','source':'book.png','type':'image'}
SCREEN = {'id':'R1','from':'L4','to':'L5','source':'demo.mp4'}
VOICE = {'id':'A1','from':'L1','to':'L2','mode':'pip'}
DOC = {'lines':LINES,'track_version':2,'materials':[MAT],'screen_shots':[SCREEN],
       'motion_shots':[PAGE],'aroll_shots':[VOICE]}


class Tracks(unittest.TestCase):
    def test_saved_motion_with_retired_theme(self):
        for name in ("art-deco", "cobalt-panel", "ruled-margin"):
            self.assertNotIn(name, {s["name"] for s in CAT["styles"]})
            saved = {**DOC, "motion_shots": [{**PAGE, "style": name}]}
            plan.validate(saved, CAT)
            self.assertEqual(saved["motion_shots"][0]["style"], name)
        with self.assertRaises(ValueError):
            plan.validate({**DOC, "motion_shots": [{**PAGE, "style": "unknown-theme"}]}, CAT)

    def test_valid_and_invalid(self):
        plan.validate(DOC, CAT)
        for change in [{'from':'L4'}, {'to':'L7'}, {'id':'../S'}, {'layout':'unknown'},
                       {'target':'R1'}, {'mode':'full'}, {'target':'none'}, {'data':{'invalid':1}},
                       {'events':[{'action':'focus','at':'L4','index':1}]},
                       {'events':[{'action':'reveal','at':'L3','index':4}]}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                plan.validate({**DOC,'motion_shots':[{**PAGE,**change}]}, CAT)
        for material in ({'source':'../book.png'}, {'type':'motion'}, {'source':'fake.exe'}, {'offset':-1}):
            with self.assertRaises(ValueError):
                plan.validate({**DOC,'materials':[{**MAT,**material}]}, CAT)
        with self.assertRaises(ValueError):
            plan.validate({**DOC,'materials':[MAT,{**MAT,'id':'M2'}]}, CAT)

    def test_transfer_and_delete(self):
        before=copy.deepcopy(DOC)
        moved = plan.edit(DOC, {'act':'move','id':'S1','from':'L2'})
        self.assertEqual(moved['motion_shots'][0]['to'],'L4')
        self.assertEqual(moved['motion_shots'][0]['events'][-1]['at'],'L4')
        with self.assertRaises(ValueError):
            plan.validate(moved,CAT)
        with self.assertRaises(ValueError):
            plan.edit(DOC,{'act':'delete','id':'M1'})
        deleted=plan.edit(DOC,{'act':'delete','id':'S1'})
        self.assertFalse(deleted['motion_shots'])
        self.assertEqual(DOC,before)

    def test_migrate(self):
        legacy={'edit_design':{'hold_layouts':True},'lines':[
            {**row,'visual':{'type':'layout','layout':'boil-list','data':{'items':['甲','乙','丙'][:i+1]}}}
            for i,row in enumerate(LINES[:3])]+[{**LINES[3],'visual':{'type':'broll','query':'cat'}},LINES[4]]}
        doc=plan.upgrade(legacy,{'L4':{'local':'pet.mp4'}})
        plan.validate(doc,CAT)
        self.assertEqual(len(doc['motion_shots']),1)
        self.assertEqual(doc['motion_shots'][0]['to'],'L3')
        self.assertEqual(doc['materials'][0]['source'],'pet.mp4')
        self.assertNotIn('track_version',legacy)
        self.assertEqual(plan.upgrade(doc),doc)

    def test_catalog_and_events(self):
        self.assertTrue(all(l.get('capabilities',{}).get('modes') for l in CAT['layouts']))
        data=beats.payload(PAGE,AL,[],(1920,1080))
        self.assertEqual(data['_shot_seconds'],6)
        self.assertEqual(data['_item_times'][1:],[2,4])
        note={**PAGE,'layout':'screen-annotate','data':{},
              'events':[{'at':'L2','word':'查','action':'circle','x':25,'w':30,'y':40,'h':20}]}
        result=beats.payload(note,AL,[{'t':'查','start':2.7}],(1920,1080))
        ann=result['annotations'][0]
        self.assertAlmostEqual(ann['in'],2.7)
        self.assertEqual(ann['x'],480)
        self.assertEqual(ann['w'],576)

    def test_bindings(self):
        shifted=plan.validate(plan.edit(DOC,{"act":"move","id":"M1","from":"L2"}),CAT)
        self.assertEqual(shifted["motion_shots"][0]["events"][2]["at"],"L4")
        with self.assertRaises(ValueError):
            plan.validate({**DOC,"motion_shots":[{**PAGE,"target":"aroll"}]},CAT)
        pip={**VOICE,"to":"L3"}
        plan.validate({**DOC,"aroll_shots":[pip],"motion_shots":[{**PAGE,"target":"A1"}]},CAT)
        with self.assertRaises(ValueError):
            plan.validate({**DOC,"motion_shots":[{**PAGE,"layout":"workflow-flow","data":{"nodes":["a"]}}]},CAT)
        with self.assertRaises(ValueError):
            plan.validate({**DOC,"motion_shots":[{**PAGE,"events":[{"at":"L1","action":"focus","index":3},
                           {"at":"L2","action":"reveal","index":1}]}]},CAT)

    def test_migration_and_missing_inputs(self):
        legacy={"lines":[{**LINES[0],"visual":{"type":"layout","layout":"workflow-flow","data":{}}},
                         {**LINES[1],"visual":{"type":"broll","query":"camp"}},
                         *[{**l,"visual":{"type":"screen","need":"录屏 A：查词"}} for l in LINES[2:]]]}
        doc=plan.upgrade(legacy,{"L2":{"motion":True,"m_mode":"custom_html","m_layout":"custom-html"}})
        plan.validate(doc,CAT)
        self.assertEqual(doc["motion_shots"][0]["mode"],"full")
        self.assertEqual(doc["motion_shots"][1]["legacy"],"L2")
        self.assertEqual(doc["screen_shots"][0]["to"],"L5")
        with self.assertRaises(ValueError):
            plan.check_director({**DOC,"record_mode":"tts","screen_shots":[]},CAT)
        note={**PAGE,"layout":"screen-annotate","data":{},
              "events":[{"at":"L1","action":"spotlight"},{"at":"L1","action":"arrow","label":"注意"}]}
        plan.validate({**DOC,"motion_shots":[note]},CAT)
        inputs=beats.payload(note,AL,[],(1080,1920))
        self.assertEqual(inputs["annotations"][0]["out"],6)
        self.assertTrue(inputs["annotations"][1]["arrow"])

    def test_no_script(self):
        with tempfile.TemporaryDirectory() as d, patch.object(P,"PROJECTS",Path(d)):
            root=Path(d)/"p"
            (root/"work").mkdir(parents=True)
            P.jsave(root/"project.json",{"title":"测试","aspect":"9x16","mode":"talking"})
            P.jsave(root/"work/transcript_cut.json",{"segments":LINES})
            v=engine.view(P,"p")
            self.assertEqual(len(v["lines"]),5)
            engine.update(P,"p",{"act":"save","track":"aroll_shots","clip":VOICE,"revision":v["revision"]})
            self.assertTrue(P._script("p",P.load("p"))["from_transcript"])
            with self.assertRaises(ValueError):
                engine.require_current(P,"p",P.load("p"),{})
            with self.assertRaises(ValueError):
                engine.view(P,"../p")
            with self.assertRaises(ValueError):
                engine.sources(P,"p",P.load("p"),DOC)
            with self.assertRaises(ValueError):
                engine.update(P,"p",{"act":"save","track":"materials","clip":MAT,"revision":engine.view(P,"p")["revision"]})


    def test_project(self):
        with tempfile.TemporaryDirectory() as d, patch.object(P,'PROJECTS',Path(d)):
            p=Path(d)/'p'
            (p/'work').mkdir(parents=True)
            (p/'raw').mkdir()
            for name in ('book.png','demo.mp4'): (p/'raw'/name).touch()
            (p/'project.json').write_text(json.dumps({'id':'p','title':'阅读','script':'script.json','mode':'talking','aroll':'base.mp4','aspect':'16x9'}))
            (p/'script.json').write_text(json.dumps({'lines':LINES}))
            (p/'work/align.json').write_text(json.dumps(list(AL.values())))
            (p/'work/roughcut.json').write_text(json.dumps({'cuts':[{'src_start':0,'src_end':10}]}))
            view=engine.view(P,'p')
            add={'act':'save','track':'materials','clip':MAT,'revision':view['revision']}
            engine.update(P,'p',add)
            with self.assertRaises(ValueError): engine.update(P,'p',add)
            for lane,clip in [('motion_shots',PAGE),('aroll_shots',VOICE),('screen_shots',SCREEN)]:
                engine.update(P,'p',{'act':'save','track':lane,'clip':clip,'revision':engine.view(P,'p')['revision']})
            self.assertTrue(list(p.glob('script.tracks-*.json')))
            renders=[]
            def render(name,style,asp,data,dest):
                renders.append((name,data))
                dest.touch()
            with patch.object(P,'render_layout',render), patch.object(P,'_log'), \
                    patch.object(P,'apply_packaging'), patch.object(P,'edit_report',return_value=[]), \
                    patch.object(engine,'prepare_source',side_effect=lambda *args:args[-1].touch()):
                P.stage_layouts('p',{})
                P.stage_broll('p',{})
                P.stage_timeline('p',{})
            tl=json.loads((p/'work/timeline.json').read_text())
            self.assertEqual(len(renders),1)
            self.assertEqual(renders[0][1]['_item_times'][2],4)
            self.assertEqual(tl['duration'],10)
            self.assertEqual(tl['aroll']['pip_spans'][0][:2],[0,4])
            ov={o.get('clip_id'):o for o in tl['overlays']}
            self.assertEqual((ov['M1']['start'],ov['M1']['end']),(0,6))
            self.assertEqual(ov['S1']['blend'],'alpha')
            self.assertEqual([e['time'] for e in ov['S1']['events']],[0,2,4])
            self.assertEqual((ov['R1']['start'],ov['R1']['end']),(6,10))


if __name__=='__main__':
    unittest.main()
