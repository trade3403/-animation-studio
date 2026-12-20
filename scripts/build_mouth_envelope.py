import argparse,array,json,math,wave
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--audio",required=True)
p.add_argument("--cues",required=True)
p.add_argument("--out",required=True)
p.add_argument("--frame-ms",type=int,default=80)
a=p.parse_args()
if a.frame_ms<20 or a.frame_ms>200: raise SystemExit("frame-ms must be 20..200")
with wave.open(a.audio) as w:
 if w.getsampwidth()!=2 or w.getnchannels()!=1: raise SystemExit("expected mono 16-bit PCM WAV")
 rate=w.getframerate();samples=array.array("h",w.readframes(w.getnframes()))
cues=json.loads(Path(a.cues).read_text())
if not cues: raise SystemExit("empty speaker cue list")
step=max(1,round(rate*a.frame_ms/1000))
raw=[]
for start in range(0,len(samples),step):
 chunk=samples[start:start+step]
 rms=math.sqrt(sum(x*x for x in chunk)/max(1,len(chunk)))
 raw.append({"time":start/rate,"rms":rms})
peak=max((x["rms"] for x in raw),default=0)
frames=[]
for item in raw:
 t=item["time"]
 cue=next((c for c in cues if c["start"]<=t<c["end"]),None)
 energy=0 if peak==0 else min(1,item["rms"]/peak)
 active=cue is not None
 frames.append({"time":round(t,4),"speaker":cue["speaker"] if active else None,"mouth_open":bool(active and energy>=0.12),"energy":round(energy,4)})
if not any(x["mouth_open"] for x in frames): raise SystemExit("no voiced mouth-open frames detected")
Path(a.out).write_text(json.dumps({"method":"audio-rms-threshold-approximation","frame_ms":a.frame_ms,"sample_rate":rate,"peak_rms":round(peak,3),"frames":frames},ensure_ascii=False,indent=2))
print(f"PASS mouth envelope: {len(frames)} frames, {sum(x['mouth_open'] for x in frames)} open frames, {len(cues)} speaker cues")
