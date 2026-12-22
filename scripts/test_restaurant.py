import math
import unittest
import xml.etree.ElementTree as ET

from scene_config import load_scene
from restaurant_motion import action_times, restaurant_state, map_speakers, WATER_TABLE
from render_restaurant import build_scene, apply_action

def cues():
    return [dict(dialogue_id=f'd{i+1}', speaker=('server','guest')[i%2],
                 start=2.35*i, end=2.35*i+2) for i in range(6)]

class RestaurantTest(unittest.TestCase):
    def test_role_mapping_and_cue_validation(self):
        original = cues()
        self.assertEqual([c['speaker'] for c in map_speakers(original)], ['staff','traveler']*3)
        self.assertEqual(original[0]['speaker'], 'server')
        self.assertIsNone(map_speakers([{'speaker':None}])[0]['speaker'])
        for invalid in (original[:-1], list(reversed(original)), [dict(original[0],speaker='guest')]+original[1:]):
            with self.assertRaises(ValueError):
                action_times(invalid)

    def test_full_motion_and_contact(self):
        times = action_times(cues())
        phases = set()
        previous = None
        for i in range(math.ceil(times[-1]*30)):
            t = i/30
            state = restaurant_state(t,times)
            phases.add(state['phase'])
            self.assertEqual(state['guest_palm'],(state['menu'][0],state['menu'][1]+45))
            if state['glass_owner']=='staff':
                self.assertEqual(state['server_palm'],(state['glass'][0]+31,state['glass'][1]+35))
            else:
                self.assertEqual(state['glass'],WATER_TABLE)
            if previous:
                for key in ('guest_palm','server_palm','glass','menu'):
                    self.assertLess(math.dist(state[key],previous[key]),20)
            previous = state
        self.assertEqual(phases,{'menu','serve','release','water-ready','bill-request'})

    def test_scene_composition_and_ik(self):
        cfg = load_scene('restaurant-ordering','v1')
        root,nodes,*props = build_scene(cfg)
        ids = [n.get('id') for n in root.iter() if n.get('id')]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertIn('restaurant-menu',ids)
        self.assertIn('restaurant-water',ids)
        self.assertNotIn('boarding-pass-prop',ids)
        times = action_times(cues())
        for i in range(math.ceil(times[-1]*30)):
            t=i/30
            offsets={r:1.8*math.sin(t*2+phase) for r,phase in (('staff',1.1),('traveler',0))}
            self.assertLess(apply_action(restaurant_state(t,times),offsets,*props),.001)
        import cairosvg
        png=cairosvg.svg2png(bytestring=ET.tostring(root),output_width=480,output_height=270)
        self.assertTrue(png.startswith(b'\x89PNG\r\n\x1a\n'))

if __name__=='__main__':
    unittest.main()
