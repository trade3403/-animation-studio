import argparse, json, subprocess, wave, array, hashlib
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("--lesson",required=True)
p.add_argument("--locale",default="zh-CN")
p.add_argument("--out",default="lesson-output")
a=p.parse_args()
lesson=json.loads(Path(a.lesson).read_text())
locale=lesson["locales"].get(a.locale)
if locale is None: raise SystemExit(f"locale not found: {a.locale}")
lines=lesson["dialogue"]
ids={x["id"] for x in lines}
missing=ids-set(locale["translations"])
if missing: raise SystemExit(f"missing translations: {sorted(missing)}")
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
models={"staff":"en_US-lessac-medium","server":"en_US-lessac-medium","receptionist":"en_US-lessac-medium","traveler":"en_US-amy-medium","guest":"en_US-amy-medium"}
audio=array.array("h");timeline=[];rate=22050
for i,line in enumerate(lines):
 role=line["speaker"]
 if role not in models: raise SystemExit(f"unsupported speaker role: {role}")
 model=Path("models")/(models[role]+".onnx")
 if not model.is_file() or not Path(str(model)+".json").is_file(): raise SystemExit(f"missing Piper model: {model}")
 raw=out/f"line-{i:02}.wav"
 subprocess.run(["piper","--model",str(model),"--output_file",str(raw)],input=line["text"].encode(),check=True)
 with wave.open(str(raw)) as w:
  if w.getframerate()!=rate or w.getnchannels()!=1 or w.getsampwidth()!=2: raise SystemExit("unexpected Piper WAV format")
  samples=array.array("h",w.readframes(w.getnframes()))
 if len(samples)<rate//10 or max(map(abs,samples),default=0)<100: raise SystemExit(f"invalid or silent audio for {line['id']}")
 start=len(audio)/rate;audio.extend(samples);end=len(audio)/rate
 timeline.append((start,end,line["text"],locale["translations"][line["id"]],role))
 audio.extend([0]*int(rate*.35))
with wave.open(str(out/"dialogue.wav"),"wb") as w:
 w.setparams((1,2,rate,0,"NONE","not compressed"));w.writeframes(audio.tobytes())
def stamp(t):
 ms=round(t*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
 return f"{h:02}:{m:02}:{s:02},{ms:03}"
with (out/"subtitles.srt").open("w",encoding="utf-8") as f:
 for i,(start,end,en,zh,role) in enumerate(timeline,1):
  f.write(f"{i}\\n{stamp(start)} --> {stamp(end)}\\n{en}\\n{zh}\\n\\n")
report={"lesson_id":lesson["id"],"locale":a.locale,"dialogue_lines":len(lines),"duration_seconds":round(len(audio)/rate,3),"audio_bytes":(out/"dialogue.wav").stat().st_size,"audio_sha256":hashlib.sha256((out/"dialogue.wav").read_bytes()).hexdigest(),"subtitle_lines":len(timeline),"status":"passed"}
(out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))
