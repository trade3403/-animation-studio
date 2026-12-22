"""Shared approximate phoneme timing; no forced alignment."""
import subprocess
import unicodedata
def phoneme_visemes(text):
 ipa=subprocess.check_output(["espeak-ng","-q","--ipa","-v","en-us",text],text=True)
 result=[]
 for ch in unicodedata.normalize("NFD",ipa):
  if ch in "pbm": result.append("closed")
  elif ch in "fv": result.append("teeth")
  elif ch in "uwʊoɔ": result.append("round")
  elif ch in "æɑaʌəɐɒ": result.append("wide")
  elif ch in "iɪeɛj": result.append("small")
  elif ch.isalpha(): result.append("small")
 if not result: raise ValueError("empty phoneme sequence")
 return result

def build_viseme_timing(speaker_cues, lesson_lines):
 viseme_sequences={e["dialogue_id"]:phoneme_visemes(lesson_lines[e["dialogue_id"]]) for e in speaker_cues}
 # Allocate phonemes by relative pose duration, not equal slots.
 weights={"closed":.65,"teeth":.8,"small":1.0,"wide":1.45,"round":1.45}
 viseme_timing={}
 for cue in speaker_cues:
  seq=viseme_sequences[cue["dialogue_id"]]
  total_weight=sum(weights[p] for p in seq)
  cursor=cue["start"]
  spans=[]
  for j,pose in enumerate(seq):
   end=cue["end"] if j==len(seq)-1 else cursor+(cue["end"]-cue["start"])*weights[pose]/total_weight
   spans.append({"start":cursor,"end":end,"pose":pose})
   cursor=end
  assert all(s["end"]>s["start"] for s in spans)
  assert abs(spans[-1]["end"]-cue["end"])<1e-8
  viseme_timing[cue["dialogue_id"]]=spans
 return viseme_sequences, viseme_timing
