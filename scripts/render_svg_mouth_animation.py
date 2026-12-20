import argparse,array,json,math,subprocess,wave,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg
p=argparse.ArgumentParser()
p.add_argument("--lesson",default="lessons/daily-english/airport-check-in-a1-001.json")
p.add_argument("--locale",default="zh-CN")
a=p.parse_args()
out=Path("artifacts-mouth");frames_dir=out/"frames";frames_dir.mkdir(parents=True,exist_ok=True)
subprocess.run(["python","scripts/render_lesson_audio.py","--lesson",a.lesson,"--locale",a.locale,"--out",str(out/"audio")],check=True)
subprocess.run(["python","scripts/build_speaker_cues.py",a.lesson,str(out/"audio/subtitles.srt"),str(out/"cues.json")],check=True)
subprocess.run(["python","scripts/build_expressive_cues.py","--cues",str(out/"cues.json"),"--out",str(out/"expressive.json")],check=True)
subprocess.run(["python","scripts/build_mouth_envelope.py","--audio",str(out/"audio/dialogue.wav"),"--cues",str(out/"cues.json"),"--out",str(out/"mouth.json"),"--frame-ms","40"],check=True)
env=json.loads((out/"mouth.json").read_text())
expressive=json.loads((out/"expressive.json").read_text())
events=expressive["events"]
tree=ET.parse("assets/scenes/airport-v6.svg");root=tree.getroot()
nodes={e.get("id"):e for e in root.iter() if e.get("id")}
for role in ("staff","traveler"):
 if role+"-mouth" not in nodes: raise SystemExit("missing SVG mouth path: "+role)
open_path="M40 108 Q52 108 64 105 Q52 125 40 108"
closed_path="M40 108 Q52 116 64 105"
fps=25
total_frames=math.ceil(len(env["frames"])*40/1000*fps)
# 40ms envelope frames map directly to 25fps output frames.
for idx in range(total_frames):
 t=idx/fps
 item=min(env["frames"],key=lambda x:abs(x["time"]-t))
 speaker=item["speaker"] if item["mouth_open"] else None
 active_blinks={e["target"] for e in events if e["type"]=="blink" and e["start"]<=t<e["end"]}
 active_nods={e["target"] for e in events if e["type"]=="gesture" and e["state"]=="small_nod" and e["start"]<=t<e["end"]}
 for role in ("staff","traveler"):
  nodes[role+"-mouth"].set("d",open_path if role==speaker else closed_path)
  nodes[role+"-eyes"].set("transform","translate(0 61) scale(1 .12) translate(0 -61)" if role in active_blinks else "")
  nodes[role+"-head"].set("transform",f"rotate({-5 if role in active_nods else 0} 0 130)")
 cairosvg.svg2png(bytestring=ET.tostring(root),write_to=str(frames_dir/f"frame-{idx:06}.png"),output_width=1920,output_height=1080)
audio=out/"audio/dialogue.wav";video=out/"daily-english-airport-mouth.mp4";srt=out/"audio/subtitles.srt"
subprocess.run(["ffmpeg","-y","-framerate","25","-i",str(frames_dir/"frame-%06d.png"),"-i",str(audio),"-vf","subtitles='"+str(srt.resolve()).replace(':',chr(92)+':')+"'","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",str(video)],check=True)
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(x for x in probe["streams"] if x["codec_type"]=="video");aud=next(x for x in probe["streams"] if x["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],aud["codec_name"])==(1920,1080,"25/1","h264","aac")
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
result={"lesson_id":a.lesson,"locale":a.locale,"frames":total_frames,"mouth_open_frames":sum(x["mouth_open"] for x in env["frames"]),"blink_events":sum(e["type"]=="blink" for e in events),"nod_events":sum(e["type"]=="gesture" for e in events),"duration_seconds":float(probe["format"]["duration"]),"resolution":"1920x1080","fps":25,"video_codec":"h264","audio_codec":"aac","bytes":video.stat().st_size,"sha256":hashlib.sha256(video.read_bytes()).hexdigest(),"status":"passed","method":"RMS mouth approximation plus deterministic blink and nod cues; not phoneme lip sync"}
(out/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))
