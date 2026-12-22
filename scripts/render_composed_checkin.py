import argparse,json,math,subprocess,hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import cairosvg
from verify_character_assets import compose, canonical, ROOT
p=argparse.ArgumentParser()
p.add_argument("--lesson",default="lessons/daily-english/airport-check-in-a1-001.json")
p.add_argument("--locale",default="zh-CN")
p.add_argument("--fps",type=int,choices=[25,30,60],default=30)
p.add_argument('--character-version', choices=['v1'], default='v1')
a=p.parse_args()
if Path(a.lesson).resolve() != (ROOT / 'lessons/daily-english/airport-check-in-a1-001.json').resolve():
 raise SystemExit('Composed renderer currently supports check-in only')
out=Path("artifacts-camera-composed");frames=out/"frames";frames.mkdir(parents=True,exist_ok=True)
subprocess.run(["python","scripts/render_lesson_audio.py","--lesson",a.lesson,"--locale",a.locale,"--out",str(out/"audio")],check=True)
subprocess.run(["python","scripts/build_speaker_cues.py",a.lesson,str(out/"audio/subtitles.srt"),str(out/"speaker-cues.json")],check=True)
subprocess.run(["python","scripts/build_arm_gesture_cues.py","--cues",str(out/"speaker-cues.json"),"--out",str(out/"arm-cues.json")],check=True)
subprocess.run(["python","scripts/build_passport_handoff.py","--cues",str(out/"arm-cues.json"),"--fps",str(a.fps),"--out",str(out/"passport-states.json")],check=True)
subprocess.run(["python","scripts/build_expressive_cues.py","--cues",str(out/"speaker-cues.json"),"--out",str(out/"expressive.json")],check=True)
subprocess.run(["python","scripts/build_mouth_envelope.py","--audio",str(out/"audio/dialogue.wav"),"--cues",str(out/"speaker-cues.json"),"--out",str(out/"mouth.json"),"--frame-ms","20"],check=True)
expressive=json.loads((out/"expressive.json").read_text())["events"]
mouth=json.loads((out/"mouth.json").read_text())["frames"]
states=json.loads((out/"passport-states.json").read_text())["frames"]
tree=ET.parse(ROOT / "assets/scenes/airport-svg-s35.svg")
original=tree.getroot()
assets={role:ET.parse(ROOT / "assets/characters" / a.character_version / f"{role}.svg").getroot() for role in ("traveler","staff")}
root=compose(original,assets)
assert canonical(original)==canonical(root), "v1 scene reconstruction mismatch"
tree=ET.ElementTree(root)
ns="{http://www.w3.org/2000/svg}"
arm=next(e for e in root.iter() if e.get("id")=="traveler-arm")
old=next(e for e in arm if e.tag==ns+"rect");old.set("opacity","0")
for child in arm: child.set("opacity","0")
trav_sleeve=ET.SubElement(arm,ns+"path",{"fill":"none","stroke":"url(#coat)","stroke-width":"38","stroke-linecap":"round","stroke-linejoin":"round"})
trav_palm=ET.SubElement(arm,ns+"circle",{"r":"17","fill":"url(#skin)"})
staff=next(e for e in root.iter() if e.get("id")=="staff")
staff_arm=ET.SubElement(staff,ns+"path",{"id":"staff-connected-arm","fill":"none","stroke":"url(#uniform)","stroke-width":"34","stroke-linecap":"round","stroke-linejoin":"round"})
staff_palm=ET.SubElement(staff,ns+"circle",{"id":"staff-palm","r":"17","fill":"url(#skin)"})
staff_grip=ET.SubElement(staff,ns+"g",{"id":"staff-finger-grip","opacity":"0"})
for d in ("M-255 264 q12 -10 23 1","M-257 273 q13 -9 24 2","M-254 282 q12 -7 22 3"):
 ET.SubElement(staff_grip,ns+"path",{"d":d,"fill":"none","stroke":"#dca17d","stroke-width":"6","stroke-linecap":"round"})
trav_grip=ET.SubElement(arm,ns+"g",{"id":"traveler-finger-grip","opacity":"0"})
for d in ("M285 241 q12 -10 22 0","M286 250 q13 -8 23 2","M282 259 q12 -6 22 4"):
 ET.SubElement(trav_grip,ns+"path",{"d":d,"fill":"none","stroke":"#dca17d","stroke-width":"6","stroke-linecap":"round"})
prop=ET.SubElement(root,ns+"g",{"id":"passport-prop"})
ET.SubElement(prop,ns+"rect",{"x":"0","y":"0","width":"48","height":"64","rx":"5","fill":"#7d4149","stroke":"#f0d7a6","stroke-width":"3"})
ET.SubElement(prop,ns+"rect",{"x":"8","y":"9","width":"32","height":"3","fill":"#f0d7a6"})
ET.SubElement(prop,ns+"circle",{"cx":"24","cy":"34","r":"8","fill":"none","stroke":"#f0d7a6","stroke-width":"2"})
# Foreground grip strokes must render above the shared passport, not behind it.
arm.remove(trav_grip)
staff.remove(staff_grip)
root.append(trav_grip)
root.append(staff_grip)
assert list(root).index(prop)<list(root).index(trav_grip)<list(root).index(staff_grip)
fps=a.fps
with __import__("wave").open(str(out/"audio/dialogue.wav")) as wav:
 audio_duration=wav.getnframes()/wav.getframerate()
total=math.ceil(audio_duration*fps)
if not states or len(states)>total: raise SystemExit("invalid passport state timeline")
states.extend([states[-1]]*(total-len(states)))
handoffs=[e for e in json.loads((out/"arm-cues.json").read_text())["events"] if e["gesture"]=="passport_present"]
nodes={e.get("id"):e for e in root.iter() if e.get("id")}
counts={"mouth":0,"blink":0,"nod":0,"arm":0}
arm_events=json.loads((out/"arm-cues.json").read_text())["events"]
positions=[]
boarding=ET.SubElement(root,ns+"g",{"id":"boarding-pass","opacity":"0"})
ET.SubElement(boarding,ns+"rect",{"width":"100","height":"40","rx":"4","fill":"#fffaf0","stroke":"#31576a","stroke-width":"2"})
ET.SubElement(boarding,ns+"rect",{"width":"22","height":"40","fill":"#82b7c5"})
ET.SubElement(boarding,ns+"path",{"d":"M32 10 H88 M32 20 H76 M32 30 H88","stroke":"#31576a","stroke-width":"3"})
root.remove(boarding)
root.insert(list(root).index(trav_grip),boarding)
boarding_frames=0
boarding_errors=[]
boarding_phases=[]
boarding_review=set()
boarding_release=.40
boarding_positions=[]
contact_errors=[]
traveler_errors=[]
reach_errors=[]
def elbow(s,h,l1,l2,side):
 dx,dy=h[0]-s[0],h[1]-s[1]
 d=math.hypot(dx,dy)
 if not abs(l1-l2)<d<l1+l2: raise ValueError(f'unreachable palm: {d}')
 a=(l1*l1-l2*l2+d*d)/(2*d)
 k=math.sqrt(max(0,l1*l1-a*a))*side
 e=(s[0]+(a*dx-k*dy)/d,s[1]+(a*dy+k*dx)/d)
 reach_errors.extend([abs(math.dist(s,e)-l1),abs(math.dist(e,h)-l2)])
 return e
palm_tracks={"traveler":[],"staff":[]}
first_contact=next(i for i,s in enumerate(states) if s["owner"]=="in_transfer")
release=next(i for i,s in enumerate(states) if s["owner"]=="staff")
def smoothstep(q):
 q=max(0,min(1,q))
 return q*q*(3-2*q)
def mix(a,b,q):
 return tuple(x+(y-x)*q for x,y in zip(a,b))
speaker_cues=json.loads((out/"speaker-cues.json").read_text())
# eSpeak IPA provides phoneme identity, not timestamps. Equal-duration allocation
# within each actual dialogue cue is explicitly an approximation.
import unicodedata
def phoneme_visemes(text):
 ipa=subprocess.check_output(["espeak-ng","-q","--ipa","-v","en-us",text],text=True)
 result=[]
 for ch in unicodedata.normalize("NFD",ipa):
  if ch in "pbm": result.append("closed")
  elif ch in "fv": result.append("teeth")
  elif ch in "uwʊoɔ": result.append("round")
  elif ch in "æɑaʌəɐɒ": result.append("wide")
  elif ch in "iɪeɛj": result.append("small")
  elif ch.isalpha(): result.append("small")
 if not result: raise ValueError("empty phoneme sequence")
 return result
lesson_lines={d["id"]:d["text"] for d in json.loads(Path(a.lesson).read_text())["dialogue"]}
viseme_sequences={e["dialogue_id"]:phoneme_visemes(lesson_lines[e["dialogue_id"]]) for e in speaker_cues}
# Allocate phonemes by relative pose duration, not equal slots.
weights={"closed":.65,"teeth":.8,"small":1.0,"wide":1.45,"round":1.45}
viseme_timing={}
for cue in speaker_cues:
 seq=viseme_sequences[cue["dialogue_id"]]
 total_weight=sum(weights[p] for p in seq)
 cursor=cue["start"]
 spans=[]
 for j,pose in enumerate(seq):
  end=cue["end"] if j==len(seq)-1 else cursor+(cue["end"]-cue["start"])*weights[pose]/total_weight
  spans.append({"start":cursor,"end":end,"pose":pose})
  cursor=end
 assert all(s["end"]>s["start"] for s in spans)
 assert abs(spans[-1]["end"]-cue["end"])<1e-8
 viseme_timing[cue["dialogue_id"]]=spans
expression_tracks={"staff":[],"traveler":[]}
expression_level={"staff":0.0,"traveler":0.0}
brows={}
for role in expression_tracks:
 head=nodes[role+"-head"]
 brow=next(e for e in head.iter() if e.get("d")=="M35 49Q48 41 59 49")
 brows[role]=brow
(out/"viseme-cues.json").write_text(json.dumps({"method":"weighted IPA cue allocation; not forced alignment","sequences":viseme_sequences,"timing":viseme_timing},indent=2))
boarding_cue=next(e for e in speaker_cues if e["dialogue_id"]=="d7")
boarding_start=boarding_cue["start"]+.15
boarding_end=boarding_cue["end"]
assert boarding_end>boarding_start
camera_x=960.0
camera_samples=[]
body_samples={"traveler":[],"staff":[]}
mouth_shapes={"closed":0,"small":0,"wide":0,"round":0,"teeth":0}
mouth_level={"staff":0.0,"traveler":0.0}
body_nodes={role:[e for e in nodes[role] if e.tag==ns+"path"] for role in ("traveler","staff")}
# Only torso silhouette moves; fixed legs and world-space palms remain stable.
torso={role:next(e for e in body_nodes[role] if e.get("fill")==("url(#coat)" if role=="traveler" else "url(#uniform)")) for role in body_nodes}
parallax_samples=[]
plane=nodes["plane"]
plane_base=plane.get("transform","")
layer_tracks={name:[] for name in ("cloud","window","mid","near","aircraft")}
review=out/"review";review.mkdir(exist_ok=True)
review_indices={min(total-1,round((e["start"]+e["end"])*fps/2)) for e in speaker_cues}

transfer_review={i for i,s in enumerate(states) if s["owner"]=="in_transfer"}
transfer_review.update([max(0,min(transfer_review)-1),min(total-1,max(transfer_review)+1)])
review_indices.update(transfer_review)
for i,state in enumerate(states):
 t=i/fps
 offsets={role:1.8*math.sin(2*math.pi*t/3.8+phase) for role,phase in (("traveler",0),("staff",1.1))}
 for role,dy in offsets.items():
  torso[role].set("transform",f"translate(0 {dy:.4f})")
  body_samples[role].append(dy)
 m=mouth[min(int(t*50),len(mouth)-1)]
 for role in ("staff","traveler"):
  speaking=m["mouth_open"] and m["speaker"]==role
  blink=any(e["type"]=="blink" and e["target"]==role and e["start"]<=t<e["end"] for e in expressive)
  nod=any(e["type"]=="gesture" and e["target"]==role and e["start"]<=t<e["end"] for e in expressive)
  target_level=min(1.0,m["energy"]*1.8) if m["speaker"]==role and speaking else 0.0
  mouth_level[role]+=(target_level-mouth_level[role])*(1-math.exp(-1/(fps*.045)))
  level=mouth_level[role] if m["speaker"]==role else 0.0
  shape="closed" if level<.06 else "small" if level<.28 else "round" if level>.72 else "wide"
  active_cue=next((e for e in speaker_cues if e["speaker"]==role and e["start"]<=t<e["end"]),None)
  if active_cue and level>=.06:
   spans=viseme_timing[active_cue["dialogue_id"]]
   shape=next((s["pose"] for s in spans if s["start"]<=t<s["end"]),spans[-1]["pose"])
  expression_target=1.0 if active_cue and lesson_lines[active_cue["dialogue_id"]].endswith("?") else .35 if active_cue else 0.0
  expression_level[role]+=(expression_target-expression_level[role])*(1-math.exp(-1/(fps*.18)))
  lift=3.5*expression_level[role]
  brows[role].set("transform",f"translate(0 {-lift:.3f})")
  expression_tracks[role].append(lift)
  mouth_shapes[shape]+=1
  half=7 if shape=="round" else 12
  depth=3 if shape=="teeth" else 2+14*level
  node=nodes[role+"-mouth"]
  node.set("d",f"M{52-half} 108 Q52 {106-depth*.18:.3f} {52+half} 105 Q52 {109+depth:.3f} {52-half} 108" if shape!="closed" else "M40 108 Q52 116 64 105")
  node.set("fill","#713c40" if shape!="closed" else "none")
  nodes[role+"-eyes"].set("transform","translate(0 61) scale(1 .12) translate(0 -61)" if blink else "")
  nodes[role+"-head"].set("transform",f"translate(0 {offsets[role]:.4f}) rotate({-2.5*math.sin(t*7) if nod else .5*math.sin(t*2):.3f} 0 130)")
  counts["mouth"]+=int(speaking);counts["blink"]+=int(blink);counts["nod"]+=int(nod)
 e=next((e for e in arm_events if e["target"]=="traveler" and e["start"]<=t<e["end"]),None)
 angle=0 if e is None else e["rotation_degrees"]*math.sin(math.pi*(t-e["start"])/(e["end"]-e["start"]))
 arm.set("transform","")
 counts["arm"]+=int(abs(angle)>.01)
 owner=state["owner"]
 if owner=="traveler": x,y=850,555
 elif owner=="in_transfer":
  e=next((e for e in handoffs if e["start"]<=state["time"]<=e["end"]),None)
  q=0.5 if e is None else max(0,min(1,(state["time"]-e["start"])/(e["end"]-e["start"])))
  q=max(0,min(1,(q-.2)/.6))
  q=q*q*(3-2*q);x=850+105*q;y=555+45*q
 else: x,y=955,600
 held=owner in ("traveler","in_transfer")
 tx,ty=(x-520,y+32-320) if held else (240+20*math.sin(math.radians(angle)),290-40*math.sin(math.radians(angle)))
 if not held:
  tx,ty=mix((435,312),(tx,ty),smoothstep((i-release)/(fps*.48)))
 if t>=boarding_start-.48:
  q=smoothstep((t-boarding_start)/(boarding_end-boarding_start))
  bx,by=955-85*q,600-20*q
  tx,ty=mix((tx,ty),(bx-520,by+20-320),smoothstep((t-boarding_start+.48)/.48))
 palm_tracks["traveler"].append((tx,ty))
 ts=(103,211+offsets["traveler"])
 te=elbow(ts,(tx,ty),195,160,1)
 trav_sleeve.set("d",f"M103 {ts[1]:.4f} L{te[0]:.3f} {te[1]:.3f} L{tx:.3f} {ty:.3f}")
 trav_palm.set("cx",f"{tx:.3f}");trav_palm.set("cy",f"{ty:.3f}")
 trav_grip.set("transform",f"translate({tx+520-295:.3f} {ty+320-250:.3f})")
 if held:
  traveler_errors.append(math.hypot(float(trav_palm.get("cx"))+520-x,float(trav_palm.get("cy"))+320-y-32))
 # Staff shoulder is fixed in character-local coordinates. Palm follows the prop edge.
 contact=owner in ("in_transfer","staff")
 hx,hy=(x+48-1250,y+32-320) if contact else (-110,335)
 if not contact:
  hx,hy=mix((-110,335),(-352,267),smoothstep((i-first_contact+fps*.48)/(fps*.48)))
 if t>=boarding_start-.48:
  q=smoothstep((t-boarding_start)/(boarding_end-boarding_start))
  bx,by=955-85*q,600-20*q
  hx,hy=mix((hx,hy),(bx+100-1250,by+20-320),smoothstep((t-boarding_start+.48)/.48))
  if t>=boarding_end:
   hx,hy=mix((hx,hy),(-110,335),smoothstep((t-boarding_end)/boarding_release))
 palm_tracks["staff"].append((hx,hy))
 ss=(-95,260+offsets["staff"])
 ex,ey=elbow(ss,(hx,hy),180,140,-1)
 staff_arm.set("d",f"M-95 {ss[1]:.4f} L{ex:.3f} {ey:.3f} L{hx:.3f} {hy:.3f}")
 staff_palm.set("cx",f"{hx:.3f}");staff_palm.set("cy",f"{hy:.3f}")
 staff_grip.set("transform",f"translate({hx+1250+245:.3f} {hy+320-273:.3f})")
 if contact and t<boarding_start-.48:
  contact_errors.append(math.hypot(float(staff_palm.get("cx"))+1250-(x+48),float(staff_palm.get("cy"))+320-(y+32)))
 prop.set("transform",f"translate({x:.2f} {y:.2f})")
 trav_grip.set("opacity","1" if owner in ("traveler","in_transfer") else "0")
 staff_grip.set("opacity","1" if owner in ("in_transfer","staff") else "0")
 positions.append((x,y,owner))
 if t>=boarding_start:
  q=smoothstep((t-boarding_start)/(boarding_end-boarding_start))
  bx,by=955-85*q,600-20*q
  boarding.set("opacity","1")
  boarding.set("transform",f"translate({bx:.3f} {by:.3f})")
  boarding_positions.append((bx,by))
  boarding_frames+=1
  prop.set("opacity","0")
  staff_grip.set("opacity",f"{1-smoothstep((t-boarding_end)/.12):.3f}")
  phase="shared" if t<boarding_end else "release" if t<boarding_end+boarding_release else "traveler"
  boarding_phases.append(phase)
  if abs(t-boarding_start)<.12 or abs(t-boarding_end)<.15 or abs(t-boarding_end-boarding_release)<.08:
   boarding_review.add(i)
   review_indices.add(i)
  trav_grip.set("opacity","1")
  boarding_errors.append(math.hypot(tx+520-bx,ty+320-by-20))
  if t<boarding_end: boarding_errors.append(math.hypot(hx+1250-bx-100,hy+320-by-20))
 cue=next((e for e in speaker_cues if e["start"]<=t<e["end"]),None)
 target=840 if cue and cue["speaker"]=="traveler" else 1080 if cue and cue["speaker"]=="staff" else 960
 camera_x+=(target-camera_x)*(1-.88**(25/fps))
 width=1840; height=1035
 left=max(0,min(1920-width,camera_x-width/2))
 root.set("viewBox",f"{left:.3f} 0 {width} {height}")
 camera_samples.append(left)
 # Distant aircraft moves less in screen space than the character plane.
 far_offset=left*.72
 plane.set("transform",f"translate({far_offset+1.5*t:.3f} 0) {plane_base}")
 offsets_layer={"cloud":.90*left,"window":.50*left,"mid":.25*left,"near":-.15*left,"aircraft":1.5*t}
 for name,value in offsets_layer.items(): layer_tracks[name].append(value)
 nodes["cloud-layer"].set("transform",f"translate({offsets_layer['cloud']:.3f} 0)")
 nodes["window-layer"].set("transform",f"translate({offsets_layer['window']:.3f} 0)")
 nodes["mid-travelers"].set("transform",f"translate({offsets_layer['mid']:.3f} 0)")
 nodes["foreground-luggage"].set("transform",f"translate({300+offsets_layer['near']:.3f} 780)")
 for name,x,y,direction in (("extra-a",170,635,1),("extra-b",1690,625,-1)):
  dx=direction*24*math.sin(t*.22)
  swing=10*math.sin(t*4)*math.cos(t*.22)
  nodes[name].set("transform",f"translate({x+dx:.3f} {y})")
  nodes[name+"-leg-a"].set("transform",f"rotate({swing:.3f} -9 70)")
  nodes[name+"-leg-b"].set("transform",f"rotate({-swing:.3f} 9 70)")
 parallax_samples.append(far_offset)
 png=frames/f"frame-{i:06}.png"
 cairosvg.svg2png(bytestring=ET.tostring(root),write_to=str(png),output_width=1920,output_height=1080)
 if i in review_indices:
  (review/png.name).write_bytes(png.read_bytes())
# Assert single shared prop and continuous bounded position path.
assert len(positions)==total and all(0<=x<=1920 and 0<=y<=1080 for x,y,_ in positions)
assert all(positions[i][2] in ("traveler","in_transfer","staff") for i in range(total))
rank={"traveler":0,"in_transfer":1,"staff":2}
assert all(rank[b[2]]>=rank[a[2]] for a,b in zip(positions,positions[1:]))
assert all(b[0]>=a[0]-1e-6 for a,b in zip(positions,positions[1:]))
assert positions[0][2]=="traveler" and positions[-1][2]=="staff"
assert sum(e["gesture"]=="passport_present" for e in arm_events)==1
print("PASS single forward passport transfer without ownership reset")
audio=out/"audio/dialogue.wav";srt=out/"audio/subtitles.srt";video=out/"daily-english-airport-camera.mp4"
subprocess.run(["ffmpeg","-y","-framerate",str(fps),"-i",str(frames/"frame-%06d.png"),"-i",str(audio),"-vf","subtitles='"+str(srt.resolve()).replace(':',chr(92)+':')+"'","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-af","apad","-t",str(total/fps),"-c:a","aac","-movflags","+faststart",str(video)],check=True)
probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
v=next(x for x in probe["streams"] if x["codec_type"]=="video");aud=next(x for x in probe["streams"] if x["codec_type"]=="audio")
assert (v["width"],v["height"],v["r_frame_rate"],v["codec_name"],aud["codec_name"])==(1920,1080,f"{fps}/1","h264","aac")
assert int(v.get("nb_frames",0))==total
assert abs(float(probe["format"]["duration"])-audio_duration)<=1/fps
assert float(aud["duration"])>=audio_duration-1/fps
subprocess.run(["ffmpeg","-v","error","-i",str(video),"-f","null","-"],check=True)
assert all(v>0 for v in counts.values()), counts
assert max(camera_samples)-min(camera_samples)>40
assert all(0<=x<=80 for x in camera_samples)
assert all(abs(b-a)<=30 for a,b in zip(camera_samples,camera_samples[1:]))
assert contact_errors and max(contact_errors)<.01
assert traveler_errors and max(traveler_errors)<.01
max_steps={role:max(math.dist(a,b) for a,b in zip(track,track[1:])) for role,track in palm_tracks.items()}
assert all(step<=65 for step in max_steps.values()),max_steps
assert reach_errors and max(reach_errors)<1e-6
assert all((review/f"frame-{i:06}.png").is_file() for i in transfer_review)
assert boarding_frames>0 and all(b[0]<=a[0] for a,b in zip(boarding_positions,boarding_positions[1:]))
assert boarding_errors and max(boarding_errors)<.01
assert len(parallax_samples)==total
assert max(parallax_samples)-min(parallax_samples)>25
assert all(abs(p-.72*x)<1e-6 for p,x in zip(parallax_samples,camera_samples))
body_ranges={role:max(track)-min(track) for role,track in body_samples.items()}
assert all(len(track)==total and max(abs(b-a) for a,b in zip(track,track[1:]))<.2 for track in body_samples.values())
assert all(3<r<=3.6+1e-9 for r in body_ranges.values())
assert all(len(v)==total and all(abs(b-a)<30 for a,b in zip(v,v[1:])) for v in layer_tracks.values())
layer_ranges={k:max(v)-min(v) for k,v in layer_tracks.items()}
assert all(v>0 for v in layer_ranges.values())
assert boarding_phases and boarding_phases[0]=="shared" and boarding_phases[-1]=="traveler"
phase_rank={"shared":0,"release":1,"traveler":2}
assert all(phase_rank[b]>=phase_rank[a] for a,b in zip(boarding_phases,boarding_phases[1:]))
assert all(p in boarding_phases for p in phase_rank)
assert boarding_review and all((review/f"frame-{i:06}.png").is_file() for i in boarding_review)
assert sum(mouth_shapes.values())==2*total and mouth_shapes["closed"]>0 and sum(mouth_shapes[k]>0 for k in ("small","wide","round"))>=2
assert all(len(v)==total and max(v)>0 and all(0<=x<=3.5 for x in v) for v in expression_tracks.values())
report={"expression_brow_range":{k:max(v)-min(v) for k,v in expression_tracks.items()},"mouth_shape_frames":mouth_shapes,"mouth_method":"weighted IPA cue allocation with RMS gating; not forced alignment","boarding_phase_frames":{p:boarding_phases.count(p) for p in phase_rank},"boarding_review_frames":len(boarding_review),"environment_layer_ranges":layer_ranges,"breathing_range_svg_units":body_ranges,"far_layer_offset_range":max(parallax_samples)-min(parallax_samples),"far_layer_relative_camera_motion":.28,"boarding_contact_max_error":max(boarding_errors),"boarding_pass_visible_frames":boarding_frames,"transfer_review_frames":len(transfer_review),"max_arm_segment_error":max(reach_errors),"max_palm_step_svg_units":max_steps,"traveler_contact_frames":len(traveler_errors),"traveler_anchor_error_max":max(traveler_errors),"staff_contact_frames":len(contact_errors),"staff_anchor_error_max":max(contact_errors),"camera_pan_range":max(camera_samples)-min(camera_samples),"review_keyframes":len(review_indices),"animation_frame_counts":counts,"frames":total,"traveler_grip_frames":sum(x[2] in ("traveler","in_transfer") for x in positions),"staff_grip_frames":sum(x[2] in ("staff","in_transfer") for x in positions),"handoff_frames":sum(x[2]=="in_transfer" for x in positions),"audio_duration_seconds":audio_duration,"duration_seconds":float(probe["format"]["duration"]),"resolution":"1920x1080","fps":fps,"video_codec":"h264","audio_codec":"aac","bytes":video.stat().st_size,"sha256":hashlib.sha256(video.read_bytes()).hexdigest(),"status":"passed","limitations":["Stylized finger-line grip overlays, not anatomical finger articulation or physical contact simulation. Visual review pending."]}
report["character_version"]=a.character_version
report["character_source"]="independent SVG assets"
(out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
