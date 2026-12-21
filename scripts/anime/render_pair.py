"""Compose verified prepared Blender scenes; no image compositing of characters."""
import bpy,sys,math,json,hashlib,time
from pathlib import Path
from mathutils import Vector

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
    def place(objects,offset):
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
        for rig in rigs:
            action=rig.animation_data.action if rig.animation_data else None
            if action:
                for curve in action.fcurves:
                    for k in curve.keyframe_points:
                        for v in (k.co,k.handle_left,k.handle_right):
                            v.x=1+(v.x-1)*149/89
                    curve.update()
        return rigs,hi.z-lo.z
    r1,h1=place(first,-.65)
    r2,h2=place(second,.65)
    assert set(r1).isdisjoint(r2)
    height=max(h1,h2)
    target=Vector((0,0,height/2))
    scene.camera.location=target+Vector((0,4,.05))
    scene.camera.rotation_euler=(target-scene.camera.location).to_track_quat("-Z","Y").to_euler()
    scene.camera.data.ortho_scale=max(3.2,height*1280/720*1.25)
    scene.render.fps=30
    scene.frame_start,scene.frame_end=1,150
    scene.cycles.samples=16
    out=Path("artifacts-pair").resolve()
    out.mkdir(exist_ok=True)
    frames=out/"frames"
    frames.mkdir(exist_ok=True)
    samples=[]
    for frame in (1,38,75,112,150):
        scene.frame_set(frame)
        samples.append([[list(b.rotation_quaternion) for r in rigs for b in r.pose.bones] for rigs in (r1,r2)])
    assert all(any(s[i]!=samples[0][i] for s in samples[1:]) for i in (0,1))
    assert all(o in first or o in second or o.hide_render for o in scene.objects if o.type=="MESH")
    (out/"composition.json").write_text(json.dumps({"excluded_meshes":excluded,"visible_meshes":[o.name for o in scene.objects if o.type=="MESH" and not o.hide_render]},indent=2))
    scene.render.filepath=str(frames/"frame-")
    start=time.monotonic()
    bpy.ops.render.render(animation=True)
    files=sorted(frames.glob("frame-*.png"))
    hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
    assert len(files)==150 and len(set(hashes))>50
    (out/"pair.json").write_text(json.dumps({"characters":2,"bones":[sum(len(r.data.bones) for r in rigs) for rigs in (r1,r2)],"fps":30,"frames":150,"native_render":True,"unique_frames":len(set(hashes)),"render_seconds":time.monotonic()-start,"visual_acceptance":False},indent=2))
if __name__=="__main__":
    main()
