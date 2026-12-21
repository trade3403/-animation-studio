"""Integration fixture for the GLB importer; NOT anime artwork."""
import bpy
import json
import hashlib
from pathlib import Path
out=Path("character-fixture").resolve()
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(location=(0,0,0))
rig=bpy.context.object
bone=rig.data.bones[0].name
bpy.ops.mesh.primitive_uv_sphere_add(location=(0,0,0.8))
mesh=bpy.context.object
group=mesh.vertex_groups.new(name=bone)
group.add(list(range(len(mesh.data.vertices))),1.0,"REPLACE")
mod=mesh.modifiers.new("Skin","ARMATURE")
mod.object=rig
mesh.parent=rig
bpy.ops.export_scene.gltf(filepath=str(out/"fixture.glb"),export_format="GLB")
spec={"source":"generated integration fixture; not production artwork","version":"1","license":"project-generated test fixture","commercial_use_reviewed":True,"redistribution_reviewed":True,"file":"fixture.glb","sha256":hashlib.sha256((out/"fixture.glb").read_bytes()).hexdigest(),"front":[0,-1,0]}
(out/"manifest.json").write_text(json.dumps(spec))
