import bpy, math, json, time, hashlib, resource
from pathlib import Path
from mathutils import Vector

out=Path("artifacts-anime");out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=64
# Ubuntu Blender 4.0.2 is built without OpenImageDenoiser.
scene.cycles.use_denoising=False
scene.render.resolution_x=960
scene.render.resolution_y=540
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new("Airport daylight")
scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.55,.68,.85,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=.35
def mat(name,color,toon=False):
 m=bpy.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes;n.clear()
 o=n.new("ShaderNodeOutputMaterial")
 s=n.new("ShaderNodeBsdfToon" if toon else "ShaderNodeBsdfDiffuse")
 s.inputs["Color"].default_value=(*color,1)
 if toon:
  s.inputs["Size"].default_value=.65
  s.inputs["Smooth"].default_value=.08
 m.node_tree.links.new(s.outputs[0],o.inputs["Surface"])
 return m
blue=mat("Toon uniform",(.08,.24,.43),True)
skin=mat("Toon skin",(.86,.53,.34),True)
hair=mat("Toon hair",(.09,.045,.025),True)
floor=mat("Floor",(.55,.62,.67))
wall=mat("Wall",(.78,.84,.91))
desk=mat("Desk",(.25,.47,.55),True)
def cube(name,loc,scale,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=name;o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(material)
 mod=o.modifiers.new("Soft edges","BEVEL");mod.width=.045;mod.segments=3
 if hasattr(o.data,"use_auto_smooth"):
  o.data.use_auto_smooth=True
  o.modifiers.new("Normals","WEIGHTED_NORMAL")
 return o
def sphere(name,loc,scale,material):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(material)
 for p in o.data.polygons:p.use_smooth=True
 return o
cube("Floor",(0,0,-.12),(16,12,.2),floor)
cube("Terminal wall",(0,3,2.5),(16,.2,5),wall)
for x in range(-6,7,2):
 cube("Window mullion",(x,2.8,2.5),(.08,.12,4.8),desk)
cube("Check-in desk",(0,.2,.6),(3.6,.8,1.2),desk)
# Original procedural lighting mannequin, explicitly not production character art.
body=sphere("Test torso",(0,.9,1.55),(.43,.25,.63),blue)
head=sphere("Test head",(0,.9,2.32),(.29,.25,.36),skin)
cap=sphere("Test hair volume",(0,.95,2.48),(.30,.26,.24),hair)
for x in (-.10,.10):
 sphere("Test eye",(x,.675,2.36),(.035,.018,.045),hair)
def aim(o,p):
 o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=(4,-7,3.1))
cam=bpy.context.object;aim(cam,(0,.6,1.5));cam.data.lens=48;scene.camera=cam
for name,loc,power,size in [("Key",(-3,-4,6),900,4),("Fill",(4,-1,4),450,3),("Rim",(0,2,5),650,3)]:
 bpy.ops.object.light_add(type="AREA",location=loc)
 o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape="DISK";o.data.size=size;aim(o,(0,.8,1.5))
scene.render.image_settings.file_format="PNG"
scene.render.filepath=str((out/"preview.png").resolve())
start=time.monotonic()
bpy.ops.render.render(write_still=True)
elapsed=time.monotonic()-start
assert (out/"preview.png").stat().st_size>1000
bpy.ops.wm.save_as_mainfile(filepath=str((out/"preview.blend").resolve()))
report={"blender":bpy.app.version_string,"engine":scene.render.engine,"device":scene.cycles.device,"resolution":[960,540],"samples":scene.cycles.samples,"denoising":scene.cycles.use_denoising,"render_seconds":elapsed,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"image_sha256":hashlib.sha256((out/"preview.png").read_bytes()).hexdigest(),"image_bytes":(out/"preview.png").stat().st_size,"scope":"procedural lighting mannequin only; no licensed anime character, rig or motion yet","visual_acceptance":False}
(out/"report.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
