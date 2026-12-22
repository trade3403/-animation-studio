import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess
import json
from render_scene_batch import batch, digest, RENDERERS

class BatchTest(unittest.TestCase):
    def test_failure_isolation_and_retry(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            scenes=list(RENDERERS)
            def config(s,v,r):
                return {"output":s}
            def run(cmd, **kwargs):
                s=cmd[cmd.index("--scene")+1]
                if s==scenes[0] and fail[0]:
                    raise subprocess.CalledProcessError(1,cmd)
                out=root/s
                out.mkdir(exist_ok=True)
                video=out/RENDERERS[s][1]
                video.write_bytes(s.encode())
                (out/"report.json").write_text(json.dumps(dict(status="passed",scene_id=s,scene_version="v1",character_version="v1",resolution="1920x1080",fps=30,sha256=digest(video),bytes=video.stat().st_size)))
            fail=[True]
            with patch("render_scene_batch.load_scene",side_effect=config):
                self.assertEqual([r["status"] for r in batch(scenes,root,run)],["failed"]+["passed"]*(len(scenes)-1))
                video=root/scenes[1]/RENDERERS[scenes[1]][1]
                before=digest(video)
                fail[0]=False
                self.assertEqual(batch(scenes[:1],root,run)[0]["status"],"passed")
                self.assertEqual(digest(video),before)
                with self.assertRaises(ValueError):
                    batch([scenes[0]]*2,root,run)

if __name__=="__main__":
    unittest.main()
