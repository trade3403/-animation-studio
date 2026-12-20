import json,sys
from pathlib import Path
def sec(v):
 h,m,s=v.split(":");ss,ms=s.split(",");return int(h)*3600+int(m)*60+int(ss)+int(ms)/1000
lesson=json.loads(Path(sys.argv[1]).read_text())
srt=Path(sys.argv[2]).read_text(encoding="utf-8")
blocks=[b for b in srt.strip().split("\n\n") if b.strip()]
if len(blocks)!=len(lesson["dialogue"]): raise SystemExit("subtitle/dialogue count mismatch")
cues=[]
for line,block in zip(lesson["dialogue"],blocks):
 rows=block.splitlines()
 if len(rows)<4: raise SystemExit("invalid SRT block")
 a,b=rows[1].split(" --> ");start,end=sec(a),sec(b)
 if end<=start: raise SystemExit("invalid cue duration")
 speaker=line["speaker"]
 cues.append({"dialogue_id":line["id"],"speaker":speaker,"start":start,"end":end,"camera_focus":"traveler" if speaker in ("traveler","guest") else "staff","gesture":"speaking"})
Path(sys.argv[3]).write_text(json.dumps(cues,ensure_ascii=False,indent=2))
print(f"PASS speaker cues: {len(cues)}")
