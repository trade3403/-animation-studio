import unittest
import xml.etree.ElementTree as ET
from character_motion import animate_characters

class MotionTest(unittest.TestCase):
    def test_gate_dialogue_without_props(self):
        roles=("staff","traveler")
        nodes={r+"-"+part:ET.Element("g") for r in roles for part in ("mouth","eyes","head")}
        torso={r:ET.Element("path") for r in roles}
        brows={r:ET.Element("path") for r in roles}
        body={r:[] for r in roles}
        expression={r:[] for r in roles}
        levels={r:0.0 for r in roles}
        mouth_levels=levels.copy()
        shapes=dict.fromkeys(("closed","small","wide","round","teeth"),0)
        counts=dict.fromkeys(("mouth","blink","nod"),0)
        cues=[{"dialogue_id":"gate-1","speaker":"staff","start":0,"end":1}]
        timing={"gate-1":[{"start":0,"end":1,"pose":"wide"}]}
        mouth=[{"mouth_open":True,"speaker":"staff","energy":.8}]*50
        events=[{"type":"blink","target":"traveler","start":0,"end":1}]
        for i in range(30):
            animate_characters(i/30,30,torso,body,mouth,events,mouth_levels,cues,timing,{"gate-1":"May I see your pass?"},levels,brows,expression,shapes,nodes,counts)
        self.assertEqual(sum(shapes.values()),60)
        self.assertEqual(counts["mouth"],30)
        self.assertEqual(counts["blink"],30)
        self.assertGreater(expression["staff"][-1],3)
        self.assertEqual(expression["traveler"][-1],0)
        self.assertEqual(nodes["traveler-mouth"].get("fill"),"none")
        self.assertGreater(shapes["wide"],0)
        self.assertEqual(len(body["staff"]),30)

if __name__=="__main__":
    unittest.main()
