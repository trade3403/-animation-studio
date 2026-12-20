import math, os, subprocess, json, hashlib, time
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
out=Path("artifacts"); out.mkdir(exist_ok=True)
start=time.monotonic()
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",36)
subprocess.run(["espeak-ng","-v","en-us","-s","135","-w",str(out/"speech.wav"),"Good morning. May I see your passport, please?"],check=True)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","25","-i","-","-i",str(out/"speech.wav"),"-af","apad","-t","10","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(out/"airport.mp4")],stdin=subprocess.PIPE)
for i in range(250):
 t=i/25
 im=Image.new("RGB",(1920,1080),"#e8eff5"); d=ImageDraw.Draw(im)
 d.rectangle((80,80,1840,650),fill="#a8d8ec")
 for x in (80,660,1240,1840): d.rectangle((x,80,x+16,650),fill="#ffffff")
 x=int(200+80*t); d.rounded_rectangle((x,300,x+420,350),25,fill="white"); d.polygon([(x+180,330),(x+100,230),(x+180,230),(x+280,330)],fill="white")
 d.rectangle((0,650,1920,1080),fill="#cbd5df")
 for x,c in [(550,"#e28b47"),(1260,"#275c85")]:
  y=int(420+3*math.sin(t*3))
  d.rounded_rectangle((x-125,y+140,x+125,y+490),60,fill=c)
  d.ellipse((x-85,y-25,x+85,y+145),fill="#e8b58f")
  d.pieslice((x-90,y-45,x+90,y+115),180,360,fill="#45352e")
  for dx in (-30,30): d.ellipse((x+dx-6,y+55,x+dx+6,y+ (57 if i%80<4 else 68)),fill="#28343d")
  h=int(5+12*abs(math.sin(t*15))) if x==1260 and t<5 else 3
  d.ellipse((x-16,y+105-h,x+16,y+105+h),fill="#713d3d")
 d.rounded_rectangle((970,720,1730,930),20,fill="#f4f6f8")
 d.rectangle((0,950,1920,1080),fill="#203344")
 d.text((960,1010),"Good morning. May I see your passport, please?",font=font,anchor="mm",fill="white")
 if i in (0,125,249): im.save(out/f"preview-{i:03}.png")
 p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait()!=0: raise RuntimeError("render failed")
video=out/"airport.mp4"
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(s for s in probe["streams"] if s["codec_type"]=="video")
a=next(s for s in probe["streams"] if s["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],a["codec_name"])==(1920,1080,"25/1","h264","aac")
assert abs(float(probe["format"]["duration"])-10)<0.1
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
assert (out/"preview-000.png").read_bytes()!=(out/"preview-125.png").read_bytes()
report=dict(commit=os.getenv("GITHUB_SHA"),run_id=os.getenv("GITHUB_RUN_ID"),status="passed",duration=float(probe["format"]["duration"]),resolution="1920x1080",fps=25,bytes=video.stat().st_size,sha256=hashlib.sha256(video.read_bytes()).hexdigest(),render_and_verify_seconds=round(time.monotonic()-start,2),limitations=["Pillow smoke-test artwork, not final SVG/Remotion engine","synthetic speech; approximate mouth movement","English subtitles only"])
(out/"report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
