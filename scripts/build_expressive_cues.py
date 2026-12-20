import argparse,json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--cues",required=True)
p.add_argument("--out",required=True)
p.add_argument("--blink-interval",type=float,default=3.6)
a=p.parse_args()
if a.blink_interval<1: raise SystemExit("blink interval must be >= 1 second")
cues=json.loads(Path(a.cues).read_text())
if not cues: raise SystemExit("empty speaker cues")
events=[]
last_end=0.0
for cue in cues:
 start=float(cue["start"]);end=float(cue["end"])
 if start<last_end or end<=start: raise SystemExit("speaker cues must be ordered and have positive duration")
 speaker=cue["speaker"]
 if speaker not in ("staff","traveler","server","guest","receptionist"): raise SystemExit("unknown speaker")
 focus="traveler" if speaker in ("traveler","guest") else "staff"
 events.append({"type":"expression","target":focus,"start":start,"end":end,"state":"speaking"})
 # A short natural acknowledgement nod near the end of a spoken turn.
 nod_start=max(start,end-0.28)
 if end-start>=0.55:
  events.append({"type":"gesture","target":focus,"start":round(nod_start,3),"end":round(min(end,nod_start+0.24),3),"state":"small_nod"})
 last_end=end
duration=last_end
t=0.7
while t<duration:
 active=next((c for c in cues if c["start"]<=t<=c["end"]),None)
 target="traveler" if active and active["speaker"] in ("traveler","guest") else "staff"
 events.append({"type":"blink","target":target,"start":round(t,3),"end":round(t+0.14,3),"state":"blink"})
 t+=a.blink_interval
events.sort(key=lambda x:(x["start"],x["type"]))
result={"duration":duration,"blink_interval":a.blink_interval,"events":events,"method":"deterministic dialogue-timed expression and gesture cues"}
Path(a.out).write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(f"PASS expressive cues: {len(events)} events for {len(cues)} dialogue turns")
