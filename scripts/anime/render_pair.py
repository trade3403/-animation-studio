"""Compose verified prepared Blender scenes; no image compositing of characters."""
import bpy,sys,math,json,hashlib,time
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve()))
    scene=bpy.context.scene
    def character_members(objects):
        objects=set(objects)
        rigs={o for o in objects if o.type=="ARMATURE"}
        meshes={o for o in objects if o.type=="MESH" and not o.hide_render and any(m.type=="ARMATURE" and m.object in rigs for m in o.modifiers)}
        keep=rigs|meshes
        for o in list(keep):
            parent=o.parent
            while parent is not None and parent in objects:
                keep.add(parent)
                parent=parent.parent
        assert rigs and meshes
        return keep
    first=character_members(scene.objects)
    excluded=[]
    for o in list(scene.objects):
        if o.type=="MESH" and o not in first:
            excluded.append(o.name)
            o.hide_render=True
    with bpy.data.libraries.load(str(Path(args[1]).resolve()),link=False) as (src,dst):
        dst.objects=src.objects
    loaded=[o for o in dst.objects if o]
    second=character_members(loaded)
    excluded.extend(o.name for o in loaded if o.type=="MESH" and o not in second)
    print("Excluded non-character meshes:",excluded)
    for o in second:
        scene.collection.objects.link(o)
    def place(objects,offset,yaw):
        members=set(objects)
        rigs=[o for o in objects if o.type=="ARMATURE"]
        meshes=[o for o in objects if o.type=="MESH"]
        assert rigs and meshes
        bpy.context.view_layer.update()
        pts=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
        lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)))
        hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
        shift=Vector((offset-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z))
        for o in objects:
            if o.parent not in members:
                o.location+=shift
        bpy.context.view_layer.update()
        pivot=Vector((offset,0,0))
        turn=Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(yaw),4,"Z") @ Matrix.Translation(-pivot)
        for o in objects:
            if o.parent not in members:
                o.matrix_world=turn @ o.matrix_world
        bpy.context.view_layer.update()
        for rig in rigs:
            action=rig.animation_data.action if rig.animation_data else None
            if action:
                for curve in action.fcurves:
                    for k in curve.keyframe_points:
                        for v in (k.co,k.handle_left,k.handle_right):
                            v.x=1+(v.x-1)*149/89
                    curve.update()
        return rigs,hi.z-lo.z
    r1,h1=place(first,-.65,-28)
    r2,h2=place(second,.65,28)
    assert set(r1).isdisjoint(r2)
    height=max(h1,h2)
    target=Vector((0,0,height*.76))
    scene.camera.location=target+Vector((0,4,.05))
    scene.camera.rotation_euler=(target-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera.data.ortho_scale=max(2.05,height*1.16)
    # Upper-body two-shot; retain enough horizontal space for both actors.
    scene.camera.data.clip_end=100
    scene.render.fps=30
    scene.frame_start,scene.frame_end=1,150
    scene.cycles.samples=16
    out=Path("artifacts-pair").resolve()
    out.mkdir(exist_ok=True)
    frames=out/"frames"
    frames.mkdir(exist_ok=True)
    # Alternating speaker/listener gestures on the shared timeline.
    for index,rigs in enumerate((r1,r2)):
        for rig in rigs:
            for role,amplitude in (("J_Bip_C_Head",10),("J_Bip_R_UpperArm",8)):
                pb=rig.pose.bones.get(role)
                if pb is None:
                    continue
                scene.frame_set(1)
                base=pb.rotation_quaternion.copy()
                axis=(rig.matrix_world @ pb.matrix).to_quaternion().inverted() @ Vector((1,0,0))
                for frame in range(1,151):
                    t=(frame-1)/149
                    active=math.sin(math.pi*max(0,min(1,2*t-index)))**2
                    angle=math.radians(amplitude)*active*math.sin(4*math.pi*t)
                    pb.rotation_mode="QUATERNION"
                    pb.rotation_quaternion=base @ Quaternion(axis,angle)
                    pb.keyframe_insert(data_path="rotation_quaternion",frame=frame)
    (out/"conversation.json").write_text(json.dumps({"body_yaw_degrees":[-28,28],"speaker_windows":[[1,75],[76,150]],"audio":False,"eye_contact_verified":False},indent=2))
    # Track the other character's head using the calibrated model-forward +Y axis.
    def find_bone(rigs,name):
        for rig in rigs:
            if name in rig.pose.bones:
                return rig,rig.pose.bones[name]
        raise ValueError("Missing required gaze bone: "+name)
    gaze=[]
    for frame in range(1,151):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        for index,rigs in enumerate((r1,r2)):
            other=(r2,r1)[index]
            target_rig,target_head=find_bone(other,"J_Bip_C_Head")
            target=target_rig.matrix_world @ target_head.head
            for name in ("J_Adj_L_FaceEye","J_Adj_R_FaceEye"):
                rig,pb=find_bone(rigs,name)
                pb.rotation_mode="QUATERNION"
                pb.rotation_quaternion=Quaternion()
                bpy.context.view_layer.update()
                basis=(rig.matrix_world @ pb.matrix).to_quaternion()
                head_rig,head=find_bone(rigs,"J_Bip_C_Head")
                rest_forward=head_rig.matrix_world.to_quaternion() @ Vector((0,1,0))
                # Model forward is an approximation; record rather than claim visual eye contact.
                direction=(target-rig.matrix_world @ pb.head).normalized()
                delta=rest_forward.rotation_difference(direction)
                angle=min(delta.angle,math.radians(18))
                correction=Quaternion(delta.axis,angle)
                pb.rotation_quaternion=basis.inverted() @ correction @ basis
                pb.keyframe_insert(data_path="rotation_quaternion",frame=frame)
                if frame in (1,38,75,112,150):
                    gaze.append({"frame":frame,"character":index,"bone":name,"requested_degrees":math.degrees(delta.angle),"applied_degrees":math.degrees(angle)})
    assert len(gaze)==20 and all(0<=g["applied_degrees"]<=18.001 for g in gaze)
    (out/"gaze.json").write_text(json.dumps({"samples":gaze,"visual_eye_contact_verified":False},indent=2))
    # Animate native eyelid morphs, not eye scaling or image overlays.
    import struct
    def vrm_blink_bindings(path,preset='blink'):
        data=Path(path).read_bytes()
        size,kind=struct.unpack_from("<II",data,12)
        assert kind==0x4e4f534a
        doc=json.loads(data[20:20+size])
        groups=doc["extensions"]["VRM"]["blendShapeMaster"]["blendShapeGroups"]
        selected=[g for g in groups if g.get("presetName","").lower()==preset]
        if not selected and preset=="blink":
            selected=[g for g in groups if g.get("presetName","").lower() in ("blink_l","blink_r")]
        assert selected,"VRM expression missing: "+preset
        result=[]
        for group in selected:
            for bind in group["binds"]:
                mesh=doc["meshes"][bind["mesh"]]
                idx=bind["index"]
                names=mesh.get("extras",{}).get("targetNames",[])
                result.append((mesh.get("name",""),idx,names[idx] if idx<len(names) else "target_"+str(idx),bind.get("weight",100)/100))
        print("VRM blink bindings:",result)
        assert result
        return result
    blink_report=[]
    for index,objects in enumerate((first,second)):
        source=Path("character-candidate" if index==0 else "male-candidate")
        manifest=json.loads((source/"manifest.json").read_text())
        bindings=vrm_blink_bindings(source/manifest["file"])
        targets=[]
        seen=set()
        for obj in sorted(objects,key=lambda o:o.name):
            if obj.type!="MESH" or not obj.data.shape_keys:
                continue
            keys=obj.data.shape_keys
            if keys in seen:
                continue
            seen.add(keys)
            print("Native morph inventory:",index,obj.name,[k.name for k in keys.key_blocks])
            for mesh_name,idx,target_name,weight in bindings:
                # Match source mesh identity; appended Blender names may have numeric suffixes.
                names={obj.name,obj.data.name}
                names|={n.rsplit(".",1)[0] for n in names if n.rsplit(".",1)[-1].isdigit()}
                if mesh_name not in names:
                    continue
                key=keys.key_blocks.get(target_name) or keys.key_blocks.get("target_"+str(idx))
                if key is None or key==keys.reference_key:
                    raise ValueError("Missing mapped blink target "+str((mesh_name,idx,target_name)))
                targets.append((obj,key,weight))
        if not targets:
            raise ValueError("No native blink morph found for character "+str(index)+"; inspect Native morph inventory and VRM expression mapping before selecting a morph")
        centers=(34,113) if index==0 else (58,135)
        for obj,key,weight in targets:
            for frame in range(1,151):
                distance=min(abs(frame-center) for center in centers)
                key.value=weight*max(0.0,1.0-distance/3.0)
                key.keyframe_insert(data_path="value",frame=frame)
            for frame,expected in ((1,0.0),(centers[0],weight),(centers[0]+3,0.0)):
                scene.frame_set(frame)
                assert abs(key.value-expected)<.001,(obj.name,key.name,frame,key.value)
            blink_report.append({"character":index,"mesh":obj.name,"morph":key.name,"centers":centers})
    (out/"blink.json").write_text(json.dumps({"native_shape_keys":True,"targets":blink_report,"visual_acceptance":False},indent=2))
    emotion_report=[]
    for index,objects in enumerate((first,second)):
        source=Path("character-candidate" if index==0 else "male-candidate")
        manifest=json.loads((source/"manifest.json").read_text())
        bindings=vrm_blink_bindings(source/manifest["file"],"joy")
        for mesh_name,idx,target_name,weight in bindings:
            matches=[]
            for obj in objects:
                if obj.type!="MESH" or not obj.data.shape_keys:
                    continue
                names={obj.name,obj.data.name}
                names|={n.rsplit(".",1)[0] for n in names if n.rsplit(".",1)[-1].isdigit()}
                if mesh_name in names:
                    key=obj.data.shape_keys.key_blocks.get(target_name) or obj.data.shape_keys.key_blocks.get("target_"+str(idx))
                    if key is not None:
                        matches.append((obj,key))
            assert len(matches)==1,(mesh_name,idx,len(matches))
            obj,key=matches[0]
            assert not any(b["character"]==index and b["morph"]==key.name for b in blink_report),"Joy overlaps blink target"
            center=50 if index==0 else 110
            for frame in range(1,151):
                key.value=.35*weight*max(0,1-abs(frame-center)/25)
                key.keyframe_insert(data_path="value",frame=frame)
            scene.frame_set(center)
            assert abs(key.value-.35*weight)<.001
            emotion_report.append({"character":index,"mesh":obj.name,"morph":key.name,"preset":"joy","peak":.35*weight})
    assert {r["character"] for r in emotion_report}=={0,1}
    (out/"emotion.json").write_text(json.dumps({"targets":emotion_report,"visual_acceptance":False},indent=2))
    # Calibration sequence only: verify each native vowel morph independently.
    import wave,array
    speech_dir=Path("speech")
    speech_driven=(speech_dir/"speech.json").exists()
    envelopes={}
    if speech_driven:
        timeline=json.loads((speech_dir/"speech.json").read_text())["lines"]
        for index,line in enumerate(timeline):
            with wave.open(str(speech_dir/(line["role"]+".wav"))) as w:
                assert w.getsampwidth()==2 and w.getnchannels()==1
                rate=w.getframerate()
                pcm=array.array("h",w.readframes(w.getnframes()))
            values=[]
            for frame in range(1,151):
                t=(frame-1)/30
                lo=max(0,round((t-line["start"])*rate))
                hi=min(len(pcm),round((t+1/30-line["start"])*rate))
                segment=pcm[lo:hi] if hi>lo and t>=line["start"] and t<line["end"] else []
                rms=math.sqrt(sum(s*s for s in segment)/len(segment)) if segment else 0
                values.append(min(.85,max(0,(rms-180)/3500)))
            assert max(values)>.1
            envelopes[index]=values
        assert all(not(a>0 and b>0) for a,b in zip(envelopes[0],envelopes[1]))
    aligned_path=Path("alignment/tracks.json")
    aligned=aligned_path.exists()
    if aligned:
        assert speech_driven,"Aligned tracks require corresponding speech"
        data=json.loads(aligned_path.read_text())
        assert data["alignment_method"]=="forced_alignment" and data["fps"]==30
        tracks=data["tracks"]
        assert len(tracks)==2 and all(len(t)==150 for t in tracks)
        for t in tracks:
            assert all(set(w)==set("aiueo") and all(math.isfinite(v) and 0<=v<=1 for v in w.values()) and sum(w.values())<=1.000001 for w in t)
        assert all(not(sum(a.values())>0 and sum(b.values())>0) for a,b in zip(*tracks))
    visemes=[]
    for index,objects in enumerate((first,second)):
        source=Path("character-candidate" if index==0 else "male-candidate")
        manifest=json.loads((source/"manifest.json").read_text())
        channels={}
        for vowel in ("a","i","u","e","o"):
            bindings=vrm_blink_bindings(source/manifest["file"],vowel)
            for mesh_name,idx,target_name,weight in bindings:
                matches=[]
                for obj in objects:
                    if obj.type!="MESH" or not obj.data.shape_keys:
                        continue
                    names={obj.name,obj.data.name}
                    names|={n.rsplit(".",1)[0] for n in names if n.rsplit(".",1)[-1].isdigit()}
                    if mesh_name in names:
                        key=obj.data.shape_keys.key_blocks.get(target_name) or obj.data.shape_keys.key_blocks.get("target_"+str(idx))
                        if key is not None and key!=obj.data.shape_keys.reference_key:
                            matches.append((obj,key))
                assert len(matches)==1,(vowel,mesh_name,idx,len(matches))
                obj,key=matches[0]
                assert not any(b["character"]==index and b["morph"]==key.name for b in blink_report+emotion_report)
                channel=channels.setdefault((obj.name,key.name),(key,{}))
                channel[1][vowel]=weight
                visemes.append({"character":index,"vowel":vowel,"mesh":obj.name,"morph":key.name,"weight":weight})
        for key,weights in channels.values():
            expected={}
            for frame in range(1,151):
                value=max([0.0]+[.65*weight*max(0,1-abs(frame-(8+15*n+75*index))/6) for n,vowel in enumerate(("a","i","u","e","o")) for weight in [weights.get(vowel,0)]])
                if aligned:
                    value=min(1,sum(tracks[index][frame-1][v]*w for v,w in weights.items()))
                elif speech_driven:
                    value=envelopes[index][frame-1]*weights.get("a",0)
                key.value=value
                key.keyframe_insert(data_path="value",frame=frame)
                expected[frame]=value
            for frame in (1,8,23,38,53,68,75,83,98,113,128,143,150):
                scene.frame_set(frame)
                assert abs(key.value-expected[frame])<.001
    assert {(v["character"],v["vowel"]) for v in visemes}=={(i,v) for i in (0,1) for v in ("a","i","u","e","o")}
    (out/"visemes.json").write_text(json.dumps({"targets":visemes,"mode":"forced-aligned phoneme visemes" if aligned else ("PCM amplitude baseline" if speech_driven else "vowel calibration only"),"phoneme_alignment":aligned,"visual_acceptance":False},indent=2))
    samples=[]
    for frame in (1,38,75,112,150):
        scene.frame_set(frame)
        samples.append([[list(b.rotation_quaternion) for r in rigs for b in r.pose.bones] for rigs in (r1,r2)])
    assert all(any(s[i]!=samples[0][i] for s in samples[1:]) for i in (0,1))
    assert all(o in first or o in second or o.hide_render for o in scene.objects if o.type=="MESH")
    (out/"camera.json").write_text(json.dumps({"shot":"upper-body two-shot candidate","target":list(target),"ortho_scale":scene.camera.data.ortho_scale,"visual_acceptance":False},indent=2))
    (out/"composition.json").write_text(json.dumps({"excluded_meshes":excluded,"visible_meshes":[o.name for o in scene.objects if o.type=="MESH" and not o.hide_render]},indent=2))
    # Airport environment blockout behind actors, deliberately not final artwork.
    environment=[]
    def panel(name,location,dimensions,color):
        bpy.ops.mesh.primitive_cube_add(size=1,location=location)
        obj=bpy.context.object
        obj.name="Airport_"+name
        obj.dimensions=dimensions
        mat=bpy.data.materials.new(obj.name)
        mat.use_nodes=True
        nodes=mat.node_tree.nodes
        nodes.clear()
        em=nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value=(*color,1)
        output=nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(em.outputs[0],output.inputs["Surface"])
        obj.data.materials.append(mat)
        environment.append(obj.name)
        return obj
    panel("terminal_wall",(0,-2.5,height*.9),(8,.12,height*3),(.28,.38,.48))
    panel("window_band",(0,-2.39,height*1.05),(7,.05,height*.85),(.48,.67,.79))
    for index,x in enumerate((-2.4,-1.2,0,1.2,2.4)):
        panel(f"window_mullion_{index:02d}",(x,-2.32,height*1.05),(.055,.05,height*.85),(.16,.23,.32))
    panel("counter_back",(0,-.95,height*.36),(2.7,.55,height*.72),(.15,.25,.36))
    panel("counter_top",(0,-.95,height*.74),(2.8,.64,.07),(.65,.72,.76))
    # Equipment remains behind the actors; all pieces are reusable scene geometry.
    panel("monitor_base",(-.48,-.95,height*.77),(.28,.22,.035),(.12,.16,.21))
    panel("monitor_stand",(-.48,-.95,height*.84),(.055,.055,height*.13),(.12,.16,.21))
    panel("monitor_body",(-.48,-.95,height*.99),(.46,.09,.29),(.09,.13,.19))
    panel("monitor_screen",(-.48,-.897,height*.99),(.40,.012,.23),(.25,.48,.60))
    panel("keyboard",(-.48,-.70,height*.77),(.34,.13,.025),(.12,.17,.22))
    panel("flight_board",(0,-2.24,height*1.39),(2.3,.09,.34),(.06,.12,.21))
    def sign(name,body,location,size):
        bpy.ops.object.text_add(location=location,rotation=(math.pi/2,0,math.pi))
        obj=bpy.context.object
        obj.name="Airport_"+name
        obj.data.body=body
        obj.data.align_x="CENTER"
        obj.data.align_y="CENTER"
        obj.data.size=size
        mat=bpy.data.materials.new(obj.name)
        mat.use_nodes=True
        nodes=mat.node_tree.nodes
        nodes.clear()
        em=nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value=(.9,.95,1,1)
        output=nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(em.outputs[0],output.inputs["Surface"])
        obj.data.materials.append(mat)
        environment.append(obj.name)
    sign("checkin_label","CHECK-IN  01",(0,-2.18,height*1.43),.14)
    sign("departure_label","DEPARTURES",(0,-2.18,height*1.33),.075)
    (out/"environment.json").write_text(json.dumps({"scene":"airport_checkin_blockout","objects":environment,"visual_acceptance":False},indent=2))
    assert len(environment)==17
    assert len(set(environment))==17, environment
    assert all(scene.objects.get(name) is not None for name in environment), environment
    scene.render.filepath=str(frames/"frame-")
    start=time.monotonic()
    bpy.ops.render.render(animation=True)
    files=sorted(frames.glob("frame-*.png"))
    hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
    assert len(files)==150 and len(set(hashes))>50
    (out/"pair.json").write_text(json.dumps({"characters":2,"bones":[sum(len(r.data.bones) for r in rigs) for rigs in (r1,r2)],"fps":30,"frames":150,"native_render":True,"unique_frames":len(set(hashes)),"render_seconds":time.monotonic()-start,"visual_acceptance":False},indent=2))
if __name__=="__main__":
    main()
