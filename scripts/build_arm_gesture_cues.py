import argparse,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--cues",required=True)
p.add_argument("--out",required=True)
a=p.parse_args()
cues=json.loads(Path(a.cues).read_text())
events=[]
for c in cues:
 start,end=float(c["start"]),float(c["end"])
 if end<=start: raise SystemExit("invalid speaker cue duration")
 speaker=c["speaker"]
 target="traveler" if speaker in ("traveler","guest") else "staff"
 # Brief, restrained gesture during the middle of each turn.
 if end-start>=0.8:
  gs=start+(end-start)*0.35
  ge=min(end,gs+0.42)
  kind="passport_present" if speaker in ("traveler","guest") and c["dialogue_id"] in ("d2","d4") else "small_hand_gesture"
  angle=18 if kind=="passport_present" else 10
  events.append({"type":"arm_gesture","target":target,"gesture":kind,"start":round(gs,3),"end":round(ge,3),"rotation_degrees":angle})
events.sort(key=lambda x:(x["start"],x["target"]))
if not events: raise SystemExit("no eligible gesture events")
if any(abs(x["rotation_degrees"])>22 for x in events): raise SystemExit("arm rotation exceeds safe limit")
Path(a.out).write_text(json.dumps({"events":events},ensure_ascii=False,indent=2))
print(f"PASS arm gestures: {len(events)} events")
