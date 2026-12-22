import unittest
from unittest.mock import patch
from speech_runtime import build_viseme_timing

class SpeechRuntimeTest(unittest.TestCase):
    @patch("speech_runtime.phoneme_visemes", return_value=["closed","wide","teeth"])
    def test_multiple_dialogues(self, mock):
        cues=[{"dialogue_id":"gate-1","start":1.0,"end":3.0},
              {"dialogue_id":"hotel-2","start":4.0,"end":5.0}]
        seq, timing=build_viseme_timing(cues, {"gate-1":"Board now","hotel-2":"Room please"})
        self.assertEqual(mock.call_count,2)
        for cue in cues:
            spans=timing[cue["dialogue_id"]]
            self.assertEqual(spans[0]["start"],cue["start"])
            self.assertEqual(spans[-1]["end"],cue["end"])
            self.assertEqual([x["pose"] for x in spans],seq[cue["dialogue_id"]])
            self.assertTrue(all(a["end"]==b["start"] for a,b in zip(spans,spans[1:])))
            self.assertGreater(spans[1]["end"]-spans[1]["start"],spans[0]["end"]-spans[0]["start"])

    def test_real_ipa(self):
        seq, timing=build_viseme_timing([{"dialogue_id":"x","start":0,"end":2}],{"x":"May I board now?"})
        self.assertTrue(seq["x"])
        self.assertEqual(timing["x"][-1]["end"],2)

if __name__=="__main__":
    unittest.main()
