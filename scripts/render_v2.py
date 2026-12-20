import math, os, subprocess, json, hashlib, time, wave, array
from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
out=Path("artifacts-v2");out.mkdir(exist_ok=True)
start=time.monotonic()
lines=[("staff","Good morning. May I see your passport, please?","早上好，请出示您的护照。"),("traveler","Sure. Here you are.","当然，给您。")]
segments=[]
for i,(role,en,zh) in enumerate(lines):
 p=out/f"line-{i}.wav"
 subprocess.run(["espeak-ng","-v","en-us"+("+m3" if role=="staff" else "+f3"),"-s","135","-w",str(p),en],check=True)
 with wave.open(str(p)) as w:
  rate=w.getframerate(); samples=array.array("h",w.readframes(w.getnframes()))
 segments.append((role,en,zh,samples))
audio=array.array("h"); timeline=[]
for role,en,zh,samples in segments:
 begin=len(audio)/rate;audio.extend(samples);end=len(audio)/rate
 timeline.append((begin,end,role,en,zh));audio.extend([0]*int(rate*.5))
duration=math.ceil(len(audio)/rate*25)/25
with wave.open(str(out/"speech.wav"),"wb") as w:
 w.setparams((1,2,rate,0,"NONE","not compressed"));w.writeframes(audio.tobytes())
ET.register_namespace("","http://www.w3.org/2000/svg")
root=ET.parse("assets/scenes/airport-v2.svg").getroot()
nodes={e.get("id"):e for e in root.iter() if e.get("id")}
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",42)
zhfont=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",34)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","25","-i","-","-i",str(out/"speech.wav"),"-af","apad","-t",str(duration),"-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(out/"airport-v2.mp4")],stdin=subprocess.PIPE)
for i in range(round(duration*25)):
 t=i/25
 active=next((s for s in timeline if s[0]<=t<s[1]),None)
 current=next((s for s in reversed(timeline) if t>=s[0]),timeline[0])
 for role in ("staff","traveler"):
  speaking=active is not None and active[2]==role
  amp=max((abs(x) for x in audio[int(t*rate):int((t+.04)*rate)]),default=0)
  h=min(12,amp/1500) if speaking else 0
  nodes[role+"-mouth"].set("d",f"M-15 108 Q0 {108+h} 17 107 Q0 {120+h} -15 108" if speaking else "M-15 108 Q0 120 17 107")
  nodes[role+"-eyes"].set("transform","translate(0 58) scale(1 .12) translate(0 -58)" if (i+(30 if role=="staff" else 0))%91<3 else "")
  nodes[role+"-head"].set("transform",f"rotate({math.sin(t*2)*1.6 if speaking else 0} 0 130)")
 nodes["plane"].set("transform",f"translate({140+t*14} 390)")
 nodes["traveler-arm"].set("transform",f"rotate({-4*math.sin(t*2)} 103 211)")
 im=Image.open(BytesIO(cairosvg.svg2png(bytestring=ET.tostring(root),output_width=1920,output_height=1080))).convert("RGB")
 d=ImageDraw.Draw(im);d.rounded_rectangle((100,910,1820,1060),20,fill="#203744")
 d.text((960,950),current[3],font=font,anchor="mm",fill="white")
 d.text((960,1010),current[4],font=zhfont,anchor="mm",fill="#f4d6a2")
 if i in (0,round(duration*25)//2,round(duration*25)-1):im.save(out/f"preview-{i:03}.png")
 p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait()!=0:raise RuntimeError("ffmpeg failed")
video=out/"airport-v2.mp4"
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(s for s in probe["streams"] if s["codec_type"]=="video");a=next(s for s in probe["streams"] if s["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],a["codec_name"])==(1920,1080,"25/1","h264","aac")
assert abs(float(probe["format"]["duration"])-duration)<.15
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
assert len({hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob("preview-*.png")})==3
report=dict(commit=os.getenv("GITHUB_SHA"),run_id=os.getenv("GITHUB_RUN_ID"),status="passed",duration=float(probe["format"]["duration"]),bytes=video.stat().st_size,sha256=hashlib.sha256(video.read_bytes()).hexdigest(),render_and_verify_seconds=round(time.monotonic()-start,2),limitations=["Amplitude-driven mouth movement, not phoneme alignment","Synthetic eSpeak voices","Visual acceptance pending"])
(out/"report.json").write_text(json.dumps(report,indent=2));print(json.dumps(report))
