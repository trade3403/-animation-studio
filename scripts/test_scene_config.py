import unittest
import tempfile
import json
from pathlib import Path
from scene_config import load_scene, ROOT, REGISTRY

class SceneConfigTest(unittest.TestCase):
    def test_valid(self):
        data=load_scene("airport-checkin","v1")
        self.assertEqual(data["character_version"],"v1")
        self.assertNotEqual(data["output"],"artifacts-camera")
    def test_unknown(self):
        for key in [("airport-boarding","v1"),("airport-checkin","v2"),("../","v1")]:
            with self.assertRaises(ValueError):
                load_scene(*key)
    def test_invalid_manifest(self):
        original=load_scene("airport-checkin","v1")
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            path=root / REGISTRY[("airport-checkin","v1")]
            path.parent.mkdir(parents=True)
            for field,value in [("output","artifacts-camera"),("version","v2"),("background","../../outside.svg"),("character_version","v2")]:
                path.write_text(json.dumps(dict(original,**{field:value})))
                with self.assertRaises(ValueError):
                    load_scene("airport-checkin","v1",root)

if __name__=="__main__":
    unittest.main()
