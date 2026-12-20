import argparse,array,json,math,subprocess,wave,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg
p=argparse.ArgumentParser()
p.add_argument("--lesson",default="lessons/daily-english/airport-check-in-a1-001.json")
p.add_argument("--locale",default="zh-CN")
a=p.parse_args()
out=Path("artifacts-arm");frames=out/"frames";frames.mkdir(parents=True,exist_ok=True)
subprocess.run(["python","scripts/render_lesson_audio.py","--lesson",a.lesson,"--locale",a.locale,"--out",str(out/"audio")],check=True)
subprocess.run(["python","scripts/build_speaker_cues.py",a.lesson,str(out/"audio/subtitles.srt"),str(out/"speaker-cues.json")],check=True)
subprocess.run(["python","scripts/build_arm_gesture_cues.py","--cues",str(out/"speaker-cues.json"),"--out",str(out/"arm-cues.json")],check=True)
cues=json.loads((out/"arm-cues.json").read_text())["events"]
tree=ET.parse("assets/scenes/airport-v6.svg");root=tree.getroot()
nodes={e.get("id"):e for e in root.iter() if e.get("id")}
trav_arm=nodes["traveler-arm"]
# Add a receiving forearm/hand to the staff character; its reveal is driven by the traveler handoff cue.
ns="{http://www.w3.org/2000/svg}"
staff_arm=ET.SubElement(nodes["staff"],ns+"g",{"id":"staff-receiving-arm"})
ET.SubElement(staff_arm,ns+"path",{"d":"M-95 260 Q-130 285 -165 300 L-220 280","fill":"none","stroke":"#46788a","stroke-width":"34","stroke-linecap":"round"})
ET.SubElement(staff_arm,ns+"circle",{"cx":"-220","cy":"280","r":"17","fill":"#dca17d"})
fps=25
audio_report=json.loads((out/"audio/report.json").read_text());duration=audio_report["duration_seconds"]
total=math.ceil(duration*fps)
for i in range(total):
 t=i/fps
 active=next((e for e in cues if e["start"]<=t<e["end"]),None)
 angle=0
 if active:
  phase=(t-active["start"])/max(.001,active["end"]-active["start"])
  angle=active["rotation_degrees"]*math.sin(math.pi*phase)
 # rotate at shoulder, with bounded 22 degree movement and neutral reset outside cue
 trav_arm.set("transform",f"rotate({angle:.3f} 103 211)")
 # Staff hand reaches toward counter only during passport presentation; otherwise stays hidden.
 passport=any(e["gesture"]=="passport_present" and e["start"]<=t<e["end"] for e in cues)
 staff_arm.set("opacity","1" if passport else "0")
 # Keep passport attached to the traveler arm during presentation; staff receiving hand is shown during same interval.
 cairosvg.svg2png(bytestring=ET.tostring(root),write_to=str(frames/f"frame-{i:06}.png"),output_width=1920,output_height=1080)
audio=out/"audio/dialogue.wav";srt=out/"audio/subtitles.srt";video=out/"daily-english-airport-arm.mp4"
subtitle=str(srt.resolve()).replace(":","\\:")
subprocess.run(["ffmpeg","-y","-framerate","25","-i",str(frames/"frame-%06d.png"),"-i",str(audio),"-vf","subtitles='"+subtitle+"'","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-af","apad","-t",str(total/fps),"-c:a","aac","-movflags","+faststart",str(video)],check=True)
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(x for x in probe["streams"] if x["codec_type"]=="video");aud=next(x for x in probe["streams"] if x["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],aud["codec_name"])==(1920,1080,"25/1","h264","aac")
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
assert int(v.get("nb_frames",0))==total
assert abs(float(probe["format"]["duration"])-total/fps)<=1/fps
report={"lesson_id":a.lesson,"locale":a.locale,"frames":total,"gesture_events":len(cues),"passport_events":sum(e["gesture"]=="passport_present" for e in cues),"duration_seconds":float(probe["format"]["duration"]),"resolution":"1920x1080","fps":25,"video_codec":"h264","audio_codec":"aac","bytes":video.stat().st_size,"sha256":hashlib.sha256(video.read_bytes()).hexdigest(),"status":"passed","limitations":["Procedural arm rotation and staff hand reveal; no finger-level grip or physically simulated passport transfer. Visual acceptance pending."]}
(out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
