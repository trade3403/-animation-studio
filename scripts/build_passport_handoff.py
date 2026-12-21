import argparse,json,math
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--cues",required=True)
p.add_argument("--fps",type=int,default=25)
p.add_argument("--out",required=True)
a=p.parse_args()
if a.fps<10 or a.fps>60: raise SystemExit("fps must be 10..60")
events=json.loads(Path(a.cues).read_text())["events"]
handoffs=[e for e in events if e["gesture"]=="passport_present"]
if len(handoffs)!=1: raise SystemExit("expected exactly one passport presentation cue")
end=max(e["end"] for e in events)
frames=[]
for i in range(math.ceil(end*a.fps)):
 t=i/a.fps
 active=next((e for e in handoffs if e["start"]<=t<e["end"]),None)
 if active:
  p=(t-active["start"])/max(.001,active["end"]-active["start"])
  if p<0.2: owner="traveler"
  elif p<0.8: owner="in_transfer"
  else: owner="staff"
  grip="traveler" if owner=="traveler" else ("both" if owner=="in_transfer" else "staff")
 else:
  prior=[e for e in handoffs if e["end"]<=t]
  owner="staff" if prior else "traveler"
  grip=owner
 frames.append({"frame":i,"time":round(t,4),"owner":owner,"grip":grip,"passport_visible":True})
owners={"traveler","in_transfer","staff"}
if any(x["owner"] not in owners for x in frames): raise SystemExit("invalid prop owner")
if any(x["grip"] not in ("traveler","both","staff") for x in frames): raise SystemExit("invalid grip")
if any(x["frame"]!=i for i,x in enumerate(frames)): raise SystemExit("non-contiguous frame sequence")
Path(a.out).write_text(json.dumps({"fps":a.fps,"frames":frames,"handoff_events":len(handoffs),"method":"cue-timed discrete prop ownership and grip states"},indent=2))
print(f"PASS passport handoff: {len(frames)} frames, {len(handoffs)} handoff cues, ownership states valid")
