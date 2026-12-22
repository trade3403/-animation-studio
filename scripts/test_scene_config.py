import unittest
import tempfile
import json
from pathlib import Path
from scene_config import load_scene, REGISTRY


class SceneConfigTest(unittest.TestCase):
    def test_valid(self):
        outputs=[]
        for scene,version in REGISTRY:
            data=load_scene(scene,version)
            self.assertEqual(data['character_version'],'v1')
            self.assertNotEqual(data['output'],'artifacts-camera')
            outputs.append(data['output'])
        self.assertEqual(len(outputs),len(set(outputs)))

    def test_unknown(self):
        for key in [('unknown','v1'),('airport-checkin','v2'),('../','v1')]:
            with self.assertRaisesRegex(ValueError,'unsupported scene/version'):
                load_scene(*key)

    def test_invalid_manifest(self):
        for key in REGISTRY:
            original=load_scene(*key)
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                path=root/REGISTRY[key];path.parent.mkdir(parents=True)
                # Valid fixture assets ensure each assertion reaches its intended guard.
                for field in ('background','lesson'):
                    asset=root/original[field];asset.parent.mkdir(parents=True,exist_ok=True);asset.touch()
                path.write_text(json.dumps(original))
                self.assertEqual(load_scene(*key,root),original)
                for field,value,error in [('output','artifacts-camera','unexpected output'),('version','v2','identity mismatch'),('background','../../outside.svg','invalid scene asset'),('character_version','v2','unsupported action'),('action_profile','other-v1','unsupported action')]:
                    path.write_text(json.dumps(dict(original,**{field:value})))
                    with self.assertRaisesRegex(ValueError,error):
                        load_scene(*key,root)
                path.write_text(json.dumps(original))
                (root/original['output']).symlink_to(root/'elsewhere')
                with self.assertRaisesRegex(ValueError,'output symlink'):
                    load_scene(*key,root)


if __name__=='__main__':
    unittest.main()
