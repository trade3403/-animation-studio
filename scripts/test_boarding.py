import json
import math
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from boarding_motion import action_times, boarding_state, SCANNER
from render_airport_boarding import build_scene, apply_action
from scene_config import load_scene, ROOT
from verify_character_assets import canonical


class BoardingTest(unittest.TestCase):
    def setUp(self):
        self.cues = [dict(dialogue_id=f'd{i}', start=(i-1)*3, end=i*3-.35) for i in range(1, 9)]
        self.times = action_times(self.cues)

    def test_contact_continuity_and_owner(self):
        states = [boarding_state(i/30, self.times) for i in range(720)]
        self.assertEqual({s['phase'] for s in states}, {'hold', 'present', 'scan', 'return', 'ready'})
        self.assertEqual({s['owner'] for s in states}, {'traveler'})
        self.assertTrue(all(math.dist(s['barcode'], SCANNER) < 1e-9 for s in states if s['phase'] == 'scan'))
        self.assertLess(max(math.dist(a['palm'], b['palm']) for a,b in zip(states, states[1:])), 4)
        for t in self.times:
            self.assertLess(math.dist(boarding_state(t-1e-6,self.times)['palm'], boarding_state(t+1e-6,self.times)['palm']), .001)
        self.assertEqual(states[0]['pass'], states[-1]['pass'])
        self.assertTrue(states[-1]['accepted'])
        self.assertGreater(max(s['point'] for s in states), .99)

    def test_reject_bad_cues(self):
        for cues in (self.cues[:-1], self.cues+[self.cues[0]], [dict(c, start=100) if c['dialogue_id']=='d3' else c for c in self.cues]):
            with self.assertRaises(ValueError):
                action_times(cues)

    def test_reusable_characters_and_rendered_contact(self):
        cfg=load_scene('airport-boarding','v1')
        root,nodes,sleeve,palm,staff_arm,staff_palm,card,grip=build_scene(cfg)
        for role in ('traveler','staff'):
            asset=ET.parse(ROOT/f'assets/characters/v1/{role}.svg').getroot()
            head=next(n for n in asset.iter() if n.get('id')==role+'-head')
            self.assertEqual(canonical(head),canonical(nodes[role+'-head']))
        ids=[n.get('id') for n in root.iter() if n.get('id')]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(ids.count('boarding-pass-prop'),1)
        # Verify the scan anchor against the actual SVG scanner placement.
        light=nodes['scanner-light']
        scanner=nodes['gate-scanner']
        dx=float(scanner.get('transform').removeprefix('translate(').split()[0])
        self.assertEqual((float(light.get('cx'))+dx,float(light.get('cy'))),SCANNER)
        pngs=[]
        import cairosvg
        for t in (0,self.times[1]+.2,self.times[4]+1):
            state=boarding_state(t,self.times)
            self.assertLess(apply_action(state,dict(traveler=0,staff=0),sleeve,palm,staff_arm,staff_palm,card,grip),1e-9)
            self.assertEqual(card.get('transform'),grip.get('transform'))
            pngs.append(cairosvg.svg2png(bytestring=ET.tostring(root),output_width=480,output_height=270))
        self.assertEqual(len(set(pngs)),3)

    def test_lesson_and_scene_isolation(self):
        checkin=load_scene('airport-checkin','v1')
        boarding=load_scene('airport-boarding','v1')
        for field in ('background','lesson','output','action_profile'):
            self.assertNotEqual(checkin[field],boarding[field])
        lesson=json.loads((ROOT/boarding['lesson']).read_text())
        manifest=json.loads((ROOT/'lessons/daily-english/manifest.json').read_text())
        self.assertIn(lesson['id'], {item['id'] for item in manifest['lessons']})
        self.assertEqual(len(lesson['dialogue']),8)
        translations=lesson['locales']['zh-CN']['translations']
        self.assertTrue(all(d['id'] in translations for d in lesson['dialogue']))
        self.assertEqual({d['speaker'] for d in lesson['dialogue']},{'staff','traveler'})
        for question in lesson['quiz']:
            self.assertTrue(0<=question['answer']<len(question['options']))


if __name__=='__main__':
    unittest.main()
