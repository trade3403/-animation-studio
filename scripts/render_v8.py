import math, os, subprocess, json, hashlib, time, wave, array
from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
out=Path("artifacts-v8");out.mkdir(exist_ok=True)
start=time.monotonic()
lines=[("staff","Good morning. May I see your passport, please?","早上好，请出示您的护照。"),("traveler","Sure. Here you are.","当然，给您。"),("staff","Do you have any luggage to check in?","您有需要托运的行李吗？"),("traveler","Yes, just one suitcase.","是的，只有一个行李箱。"),("staff","Here is your boarding pass. Have a nice flight!","这是您的登机牌，祝您旅途愉快！"),("traveler","Thank you very much!","非常感谢！")]
segments=[]
for i,(role,en,zh) in enumerate(lines):
 p=out/f"line-{i}.wav"
 voice="en_US-lessac-medium" if role=="staff" else "en_US-amy-medium"
 model=Path("models")/(voice+".onnx")
 assert model.is_file() and Path(str(model)+".json").is_file()
 raw=out/f"raw-{i}.wav"
 subprocess.run(["piper","--model",str(model),"--output_file",str(raw)],input=en.encode("utf-8"),check=True)
 subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(raw),"-ar","22050","-ac","1","-c:a","pcm_s16le",str(p)],check=True)
 with wave.open(str(p)) as w:
  rate=w.getframerate(); samples=array.array("h",w.readframes(w.getnframes()))
 assert rate==22050 and len(samples)>2205 and max(abs(x) for x in samples)>100
 segments.append((role,en,zh,samples))
audio=array.array("h",[0]*int(rate*2.5)); timeline=[]
for role,en,zh,samples in segments:
 begin=len(audio)/rate;audio.extend(samples);end=len(audio)/rate
 timeline.append((begin,end,role,en,zh));audio.extend([0]*int(rate*.5))
duration=math.ceil(len(audio)/rate*25)/25
with wave.open(str(out/"speech.wav"),"wb") as w:
 w.setparams((1,2,rate,0,"NONE","not compressed"));w.writeframes(audio.tobytes())
ET.register_namespace("","http://www.w3.org/2000/svg")
root=ET.parse("assets/scenes/airport-v6.svg").getroot()
nodes={e.get("id"):e for e in root.iter() if e.get("id")}
ns="{http://www.w3.org/2000/svg}"
trav=nodes["traveler"]
leg=next(e for e in trav if e.get("d","").startswith("M-80 365"))
shoe=next(e for e in trav if e.get("d","").startswith("M-92 604"))
idx=list(trav).index(leg)
trav.remove(leg);trav.remove(shoe)
legs=[]
for x in (-48,58):
 g=ET.Element(ns+"g")
 ET.SubElement(g,ns+"path",{"d":f"M{x-33} 365 L{x+33} 365 L{x+28} 610 L{x-28} 610Z","fill":"#354c60"})
 ET.SubElement(g,ns+"path",{"d":f"M{x-28} 604 H{x+28} L{x+48} 637 H{x-35}Z","fill":"#273943"})
 lower=ET.SubElement(g,ns+"g")
 for child in list(g)[:-1]: g.remove(child);lower.append(child)
 lower[0].set("d",f"M{x-29} 485 H{x+29} L{x+28} 610 H{x-28}Z")
 ET.SubElement(g,ns+"path",{"d":f"M{x-33} 365 H{x+33} L{x+29} 492 H{x-29}Z","fill":"#354c60"})
 trav.insert(idx,g);legs.append(g)
luggage=next(e for e in root if e.get("transform")=="translate(300 780)")
passport=next(e for e in nodes["traveler-arm"] if e.tag==ns+"rect")
nodes["traveler-arm"].remove(passport)
root.append(passport)
staffarm=ET.SubElement(root,ns+"path",{"fill":"none","stroke":"#325a70","stroke-width":"48","stroke-linecap":"round","stroke-linejoin":"round"})
hand=ET.SubElement(root,ns+"circle",{"r":"19","fill":"#dca17d"})
def elbow(sx,sy,hx,hy,a,b):
 dx,dy=hx-sx,hy-sy
 d=math.hypot(dx,dy)
 assert abs(a-b)<d<a+b
 q=(a*a-b*b+d*d)/(2*d)
 k=math.sqrt(max(0,a*a-q*q))
 return sx+q*dx/d-k*dy/d,sy+q*dy/d+k*dx/d
hand.set("r","17")
fingers=ET.SubElement(root,ns+"path",{"fill":"none","stroke":"#a96e55","stroke-width":"2","stroke-linecap":"round"})
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",42)
zhfont=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",34)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","25","-i","-","-i",str(out/"speech.wav"),"-af","apad","-t",str(duration),"-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(out/"airport-v8.mp4")],stdin=subprocess.PIPE)
for i in range(round(duration*25)):
 t=i/25
 active=next((s for s in timeline if s[0]<=t<s[1]),None)
 current=next((s for s in reversed(timeline) if t>=s[0]),timeline[0])
 for role in ("staff","traveler"):
  speaking=active is not None and active[2]==role
  amp=max((abs(x) for x in audio[int(t*rate):int((t+.04)*rate)]),default=0)
  h=min(12,amp/1500) if speaking else 0
  nodes[role+"-mouth"].set("d",f"M40 108 Q52 {108+h} 64 105 Q52 {116+h} 40 108" if speaking else "M40 108 Q52 116 64 105")
  nodes[role+"-eyes"].set("transform","translate(0 58) scale(1 .12) translate(0 -58)" if (i+(30 if role=="staff" else 0))%91<3 else "")
  nodes[role+"-head"].set("transform",f"rotate({math.sin(t*2)*1.6 if speaking else 0} 0 130)")
 nodes["plane"].set("transform",f"translate({140+t*14} 390)")
 walk=1-ease(t/2.5)
 dx=80-300*walk
 bob=abs(math.sin(t*9))*9 if t<2.5 else 0
 trav.set("transform",f"translate({520+dx} {320-bob})")
 luggage.set("transform",f"translate({300+dx} 780)")
 for j,g in enumerate(legs):
  g.set("transform",f"rotate({math.sin(t*9+j*math.pi)*12 if t<2.5 else 0} {(-48,58)[j]} 365)")
  g[0].set("transform",f"rotate({max(0,math.sin(t*9+j*math.pi))*-24 if t<2.5 else 0} {(-48,58)[j]} 485)")
 transfer=timeline[1][0]
 reach=ease((t-transfer)/.8)
 retreat=ease((t-transfer-1.3)/.8)
 angle=-18*reach+18*retreat
 nodes["traveler-arm"].set("transform",f"rotate({angle} 103 211)")
 # The document follows the traveler hand until the transfer, then the staff hand.
 theta=math.radians(angle)
 px=520+dx+103+188*math.cos(theta)-9*math.sin(theta)
 py=320-bob+211+188*math.sin(theta)+9*math.cos(theta)
 sx,sy=1135,550
 hx=1100+(px-1100)*reach*(1-retreat)
 hy=700+(py-700)*reach*(1-retreat)
 dist=math.hypot(hx-sx,hy-sy)
 if dist>299:
  hx=sx+(hx-sx)*299/dist;hy=sy+(hy-sy)*299/dist
 ex,ey=elbow(sx,sy,hx,hy,150,150)
 assert abs(math.hypot(ex-sx,ey-sy)-150)<.001
 assert abs(math.hypot(hx-ex,hy-ey)-150)<.001
 staffarm.set("d",f"M{sx} {sy} L{ex} {ey} L{hx} {hy}")
 fingers.set("d",f"M{hx-9} {hy-5} l12 3 M{hx-10} {hy+1} l12 3 M{hx-9} {hy+7} l10 2")
 hand.set("cx",str(hx));hand.set("cy",str(hy))
 if t>=transfer+.8: px,py=hx,hy
 passport.set("x",str(px));passport.set("y",str(py));passport.set("transform",f"rotate(12 {px} {py})")
 im=Image.open(BytesIO(cairosvg.svg2png(bytestring=ET.tostring(root),output_width=1920,output_height=1080))).convert("RGB")
 # Smooth speaker-focused camera, with a wide opening and closing.
 zoom=1.0
 cx=960
 if active and t>=2.5:
  progress=min(ease((t-active[0])/.45),ease((active[1]-t)/.45))
  zoom=1+.14*progress
  cx=960+(100 if active[2]=="staff" else -100)*progress
 w=1920/zoom;h=1080/zoom
 left=max(0,min(1920-w,cx-w/2));top=max(0,min(1080-h,510-h/2))
 im=im.crop((round(left),round(top),round(left+w),round(top+h))).resize((1920,1080),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(im)
 d.rounded_rectangle((70,45,410,105),18,fill="#203744")
 d.text((240,75),"AIRPORT  /  A1",font=font,anchor="mm",fill="#ffffff")
 d.rounded_rectangle((100,910,1820,1060),20,fill="#203744")
 d.rounded_rectangle((120,925,130,1045),5,fill="#e6b77d")
 d.text((960,950),current[3] if t>=2.5 else "At the airport",font=font,anchor="mm",fill="white")
 d.text((960,1010),current[4] if t>=2.5 else "在机场",font=zhfont,anchor="mm",fill="#f4d6a2")
 if i in (0,round(duration*25)//2,round(duration*25)-1):im.save(out/f"preview-{i:03}.png")
 p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait()!=0:raise RuntimeError("ffmpeg failed")
video=out/"airport-v8.mp4"
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(s for s in probe["streams"] if s["codec_type"]=="video");a=next(s for s in probe["streams"] if s["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],a["codec_name"])==(1920,1080,"25/1","h264","aac")
assert abs(float(probe["format"]["duration"])-duration)<.15
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
assert len({hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob("preview-*.png")})==3
report=dict(tts="Piper lessac-medium and amy-medium",camera="speaker-focused eased zoom",motion="hip, knee and fixed-length staff arm IK",commit=os.getenv("GITHUB_SHA"),run_id=os.getenv("GITHUB_RUN_ID"),status="passed",duration=float(probe["format"]["duration"]),bytes=video.stat().st_size,sha256=hashlib.sha256(video.read_bytes()).hexdigest(),render_and_verify_seconds=round(time.monotonic()-start,2),limitations=["Amplitude-driven mouth movement, not phoneme alignment","Piper neural voices; listening quality and model license review pending","Procedural walk and passport transfer; visual acceptance pending"])
(out/"report.json").write_text(json.dumps(report,indent=2));print(json.dumps(report))
