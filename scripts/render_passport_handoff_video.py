import argparse,json,math,subprocess,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg
p=argparse.ArgumentParser()
p.add_argument("--lesson",default="lessons/daily-english/airport-check-in-a1-001.json")
p.add_argument("--locale",default="zh-CN")
a=p.parse_args()
out=Path("artifacts-passport");frames=out/"frames";frames.mkdir(parents=True,exist_ok=True)
subprocess.run(["python","scripts/render_lesson_audio.py","--lesson",a.lesson,"--locale",a.locale,"--out",str(out/"audio")],check=True)
subprocess.run(["python","scripts/build_speaker_cues.py",a.lesson,str(out/"audio/subtitles.srt"),str(out/"speaker-cues.json")],check=True)
subprocess.run(["python","scripts/build_arm_gesture_cues.py","--cues",str(out/"speaker-cues.json"),"--out",str(out/"arm-cues.json")],check=True)
subprocess.run(["python","scripts/build_passport_handoff.py","--cues",str(out/"arm-cues.json"),"--fps","25","--out",str(out/"passport-states.json")],check=True)
states=json.loads((out/"passport-states.json").read_text())["frames"]
audio_report=json.loads((out/"audio/report.json").read_text())
audio_duration=float(audio_report["duration_seconds"])
fps=25
total=math.ceil(audio_duration*fps)
if not states: raise SystemExit("empty passport ownership timeline")
tree=ET.parse("assets/scenes/airport-v6.svg");root=tree.getroot()
ns="{http://www.w3.org/2000/svg}"
trav=next(e for e in root.iter() if e.get("id")=="traveler")
arm=next(e for e in root.iter() if e.get("id")=="traveler-arm")
original=next(e for e in arm if e.tag==ns+"rect")
original.set("opacity","0")
staff=next(e for e in root.iter() if e.get("id")=="staff")
receiving=ET.SubElement(staff,ns+"g",{"id":"staff-grip"})
ET.SubElement(receiving,ns+"path",{"d":"M-250 270 q18 -15 34 0 m-30 8 q18 -12 34 2","fill":"none","stroke":"#dca17d","stroke-width":"7","stroke-linecap":"round"})
prop=ET.SubElement(root,ns+"g",{"id":"passport-prop"})
ET.SubElement(prop,ns+"rect",{"x":"0","y":"0","width":"48","height":"64","rx":"5","fill":"#7d4149","stroke":"#f0d7a6","stroke-width":"3"})
ET.SubElement(prop,ns+"rect",{"x":"8","y":"9","width":"32","height":"3","fill":"#f0d7a6"})
ET.SubElement(prop,ns+"circle",{"cx":"24","cy":"34","r":"8","fill":"none","stroke":"#f0d7a6","stroke-width":"2"})
for i in range(total):
 state=states[min(i,len(states)-1)]
 owner=state["owner"]
 if owner not in ("traveler","in_transfer","staff"): raise SystemExit("invalid owner")
 if owner=="traveler": x,y=825,555
 elif owner=="in_transfer":
  # Smoothly move the single passport prop between the two hand positions.
  handoff=next((e for e in json.loads((out/"arm-cues.json").read_text())["events"] if e["gesture"]=="passport_present" and e["start"]<=state["time"]<=e["end"]),None)
  if handoff:
   q=max(0,min(1,(state["time"]-handoff["start"])/(handoff["end"]-handoff["start"])))
   q=q*q*(3-2*q);x=825+(1015-825)*q;y=555+(600-555)*q
  else: x,y=920,578
 else: x,y=1015,600
 prop.set("transform",f"translate({x:.2f} {y:.2f})")
 receiving.set("opacity","1" if owner in ("in_transfer","staff") else "0")
 cairosvg.svg2png(bytestring=ET.tostring(root),write_to=str(frames/f"frame-{i:06}.png"),output_width=1920,output_height=1080)
audio=out/"audio/dialogue.wav";srt=out/"audio/subtitles.srt";video=out/"daily-english-airport-passport.mp4"
subprocess.run(["ffmpeg","-y","-framerate","25","-i",str(frames/"frame-%06d.png"),"-i",str(audio),"-vf","subtitles='"+str(srt.resolve()).replace(':',chr(92)+':')+"'","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-af","apad","-t",str(total/fps),"-c:a","aac","-movflags","+faststart",str(video)],check=True)
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(x for x in probe["streams"] if x["codec_type"]=="video");aud=next(x for x in probe["streams"] if x["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],aud["codec_name"])==(1920,1080,"25/1","h264","aac")
assert int(v.get("nb_frames",0))==total
assert abs(float(probe["format"]["duration"])-audio_duration)<=1/fps
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
result={"lesson_id":a.lesson,"frames":total,"passport_owner_states":sorted({x["owner"] for x in states}),"handoff_frames":sum(x["owner"]=="in_transfer" for x in states),"audio_duration_seconds":audio_duration,"duration_seconds":float(probe["format"]["duration"]),"resolution":"1920x1080","fps":25,"video_codec":"h264","audio_codec":"aac","bytes":video.stat().st_size,"sha256":hashlib.sha256(video.read_bytes()).hexdigest(),"status":"passed","limitations":["Stylized single-prop interpolation and simplified grip marks; no physically simulated fingers. Visual review pending."]}
(out/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
