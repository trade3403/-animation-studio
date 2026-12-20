import argparse,json,subprocess
from pathlib import Path
import cairosvg
p=argparse.ArgumentParser()
p.add_argument("--lesson",default="lessons/daily-english/airport-check-in-a1-001.json")
p.add_argument("--locale",default="zh-CN")
a=p.parse_args()
lesson=json.loads(Path(a.lesson).read_text())
out=Path("artifacts-daily");out.mkdir(exist_ok=True)
subprocess.run(["python","scripts/render_lesson_audio.py","--lesson",a.lesson,"--locale",a.locale,"--out",str(out/"audio")],check=True)
svg=Path("assets/scenes/airport-v6.svg")
if "airport" not in lesson["id"]: raise SystemExit("This prototype renderer currently supports the airport scene only.")
cairosvg.svg2png(url=str(svg),write_to=str(out/"scene.png"),output_width=1920,output_height=1080)
report=json.loads((out/"audio/report.json").read_text())
duration=report["duration_seconds"]
audio=out/"audio/dialogue.wav"
video=out/"daily-english-airport-a1.mp4"
subtitle=out/"audio/subtitles.srt"
if not subtitle.is_file() or subtitle.stat().st_size == 0:
    raise SystemExit("missing or empty subtitle file: " + str(subtitle))
subtitle_path=str(subtitle.resolve()).replace(chr(92),chr(92)*2).replace(":",chr(92)+":")
vf="zoompan=z='min(zoom+0.0004,1.06)':d=1:s=1920x1080:fps=25,subtitles='" + subtitle_path + "'"
subprocess.run(["ffmpeg","-y","-loop","1","-framerate","25","-i",str(out/"scene.png"),"-i",str(audio),"-vf",vf,"-t",str(duration),"-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",str(video)],check=True)
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(x for x in probe["streams"] if x["codec_type"]=="video")
aud=next(x for x in probe["streams"] if x["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],aud["codec_name"])==(1920,1080,"25/1","h264","aac")
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
result={"lesson_id":lesson["id"],"locale":a.locale,"duration_seconds":float(probe["format"]["duration"]),"resolution":"1920x1080","fps":25,"video_codec":v["codec_name"],"audio_codec":aud["codec_name"],"dialogue_lines":len(lesson["dialogue"]),"subtitle_lines":len(lesson["dialogue"]),"bytes":video.stat().st_size,"status":"passed","visual_limitations":["This integration prototype uses one illustrated scene with a slow camera move; character actions are not yet synchronized to each dialogue line."]}
(out/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False))
