import unittest
import hashlib
from verify_production import verify_report
class ProductionTest(unittest.TestCase):
    def test_reject_invalid_outputs(self):
        video=b'fixture'
        report=dict(status='passed',scene_id='hotel-checkin',scene_version='v1',character_version='v1',bytes=len(video),sha256=hashlib.sha256(video).hexdigest(),duration_seconds=2)
        cues=[dict(dialogue_id='d1',start=0,end=1)]
        verify_report(report,'hotel-checkin',video,cues,1)
        for r,v,c,n in [(dict(report,scene_id='other'),video,cues,1),(report,b'corrupt',cues,1),(report,video,[],1),(report,video,[dict(dialogue_id='d1',start=0,end=3)],1)]:
            with self.assertRaises(ValueError):
                verify_report(r,'hotel-checkin',v,c,n)
if __name__=='__main__': unittest.main()
