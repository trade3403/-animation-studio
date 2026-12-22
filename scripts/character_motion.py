"""Reusable v1 character facial and breathing motion, independent of props."""
import math

def animate_characters(t,fps,torso,body_samples,mouth,expressive,mouth_level,speaker_cues,viseme_timing,lesson_lines,expression_level,brows,expression_tracks,mouth_shapes,nodes,counts):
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
 return offsets
