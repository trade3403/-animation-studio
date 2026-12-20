import argparse,json,subprocess,hashlib
from pathlib import Path
import cairosvg
p=argparse.ArgumentParser()
p.add_argument("--lesson",default="lessons/daily-english/airport-check-in-a1-001.json")
p.add_argument("--locale",default="zh-CN")
a=p.parse_args()
lesson=json.loads(Path(a.lesson).read_text())
out=Path("artifacts-speaker-render");out.mkdir(exist_ok=True)
subprocess.run(["python","scripts/render_lesson_audio.py","--lesson",a.lesson,"--locale",a.locale,"--out",str(out/"audio")],check=True)
subprocess.run(["python","scripts/build_speaker_cues.py",a.lesson,str(out/"audio/subtitles.srt"),str(out/"scene-cues.json")],check=True)
cues=json.loads((out/"scene-cues.json").read_text())
if len(cues)!=len(lesson["dialogue"]): raise SystemExit("cue count does not match dialogue")
if "airport" not in lesson["id"]: raise SystemExit("airport scene adapter only")
cairosvg.svg2png(url="assets/scenes/airport-v6.svg",write_to=str(out/"scene.png"),output_width=1920,output_height=1080)
filters=["zoompan=z='min(zoom+0.0004,1.06)':d=1:s=1920x1080:fps=25"]
for cue in cues:
 if cue["camera_focus"] not in ("staff","traveler"): raise SystemExit("unknown camera focus")
 start,end=cue["start"],cue["end"]
 label=cue["speaker"].upper().replace("'","")
 enable="between(t,"+str(start)+","+str(end)+")"
 filters.append("drawbox=x=70:y=45:w=410:h=66:color=0x203744@0.94:t=fill:enable='"+enable+"'")
 filters.append("drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='"+label+"  /  SPEAKING':fontcolor=white:fontsize=26:x=95:y=64:enable='"+enable+"'")
filters.append("subtitles='"+str((out/'audio/subtitles.srt').resolve()).replace(':',chr(92)+':')+"'")
audio=out/"audio/dialogue.wav";video=out/"daily-english-airport-speaker-cues.mp4"
duration=json.loads((out/"audio/report.json").read_text())["duration_seconds"]
subprocess.run(["ffmpeg","-y","-loop","1","-framerate","25","-i",str(out/"scene.png"),"-i",str(audio),"-vf",",".join(filters),"-t",str(duration),"-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",str(video)],check=True)
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(x for x in probe["streams"] if x["codec_type"]=="video");aud=next(x for x in probe["streams"] if x["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],aud["codec_name"])==(1920,1080,"25/1","h264","aac")
assert abs(float(probe["format"]["duration"])-duration)<.25
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
result={"lesson_id":lesson["id"],"locale":a.locale,"duration_seconds":float(probe["format"]["duration"]),"resolution":"1920x1080","fps":25,"video_codec":"h264","audio_codec":"aac","dialogue_lines":len(lesson["dialogue"]),"subtitle_lines":len(cues),"speaker_cues":len(cues),"bytes":video.stat().st_size,"sha256":hashlib.sha256(video.read_bytes()).hexdigest(),"status":"passed","limitations":["Speaker labels are synchronized; characters remain in a single scene and do not yet perform distinct body gestures or true camera cuts."]}
(out/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False))
