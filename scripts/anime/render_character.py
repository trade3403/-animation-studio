"""Import a verified, locally supplied GLB character for a real CPU portrait.
Run: blender -b --python-exit-code 1 --python scripts/anime/render_character.py -- manifest.json
No fallback mannequin; missing or unapproved assets fail closed.
"""
import bpy
import hashlib
import json
import math
import resource
import sys
import time
from pathlib import Path
from mathutils import Vector

def main():
    manifest = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    spec = json.loads(manifest.read_text())
    for key in ("source", "version", "license", "sha256", "file"):
        if not isinstance(spec.get(key), str) or not spec[key].strip():
            raise ValueError("Missing asset provenance: " + key)
    if spec.get("commercial_use_reviewed") is not True or spec.get("redistribution_reviewed") is not True:
        raise ValueError("Asset rights review required")
    asset = (manifest.parent / spec["file"]).resolve()
    if not asset.is_relative_to(manifest.parent) or asset.suffix.lower() != ".glb":
        raise ValueError("Expected local GLB within asset directory")
    if hashlib.sha256(asset.read_bytes()).hexdigest() != spec["sha256"]:
        raise ValueError("Asset digest mismatch")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(asset))
    scene = bpy.context.scene
    meshes = [o for o in scene.objects if o.type == "MESH"]
    rigs = [o for o in scene.objects if o.type == "ARMATURE"]
    if not meshes or not rigs or not any(m.type == "ARMATURE" and m.object in rigs for o in meshes for m in o.modifiers):
        raise ValueError("Expected skinned character with armature")
    bpy.context.view_layer.update()
    points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    height = hi.z - lo.z
    if not math.isfinite(height) or height <= 0:
        raise ValueError("Invalid character bounds")
    center = (lo + hi) / 2
    target = Vector((center.x, center.y, lo.z + height * .50))
    def aim(obj, point):
        obj.rotation_euler = (point - obj.location).to_track_quat("-Z", "Y").to_euler()
    # Manifest defines model-facing horizontal direction; no guessed orientation.
    facing = Vector(spec["front"])
    if spec.get("source","").endswith(("/victoria.vrm","/ren.vrm")):
        facing = -facing  # observed rear view in verified first portrait
    if abs(facing.z) > .001 or facing.length < .01:
        raise ValueError("Invalid horizontal front vector")
    facing.normalize()
    side = Vector((-facing.y, facing.x, 0))
    bpy.ops.object.camera_add(location=target + height * (facing * 1.65 + side * .18 + Vector((0,0,.06))))
    scene.camera = bpy.context.object
    aim(scene.camera, target)
    scene.camera.data.type = "ORTHO"
    scene.camera.data.ortho_scale = max(height * 1.15 * 1280 / 720, (hi.x-lo.x) * 1.15)
    scene.camera.data.clip_end = max(100, height * 10)
    scene.world = bpy.data.worlds.new("Portrait world")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.65,.73,.85,1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = .35
    for direction, power in [(facing-side*.7, 350), (facing+side, 150), (-facing, 250)]:
        bpy.ops.object.light_add(type="AREA", location=target + height*(direction + Vector((0,0,.65))))
        lamp = bpy.context.object
        lamp.data.energy = power * height**2
        lamp.data.size = height
        aim(lamp,target)
    # Use world-space bone directions to lower arms without assuming local axes.
    if spec.get("source","").endswith(("/victoria.vrm","/ren.vrm")):
        import struct
        raw=asset.read_bytes()
        n=struct.unpack_from("<I",raw,12)[0]
        gltf=json.loads(raw[20:20+n])
        human={b["bone"]:gltf["nodes"][b["node"]]["name"] for b in gltf["extensions"]["VRM"]["humanoid"]["humanBones"]}
        def pose_direction(role, direction):
            name=human[role]
            rig=next(r for r in rigs if name in r.pose.bones)
            pb=rig.pose.bones[name]
            bpy.context.view_layer.update()
            child_role=role.replace("UpperArm","LowerArm")
            child=rig.pose.bones[human[child_role]]
            current=(rig.matrix_world.to_3x3() @ (child.head-pb.head)).normalized()
            desired=Vector(direction).normalized()
            q=current.rotation_difference(desired)
            basis=(rig.matrix_world @ pb.matrix).to_quaternion()
            pb.rotation_mode="QUATERNION"
            pb.rotation_quaternion=pb.rotation_quaternion @ (basis.inverted() @ q @ basis)
            bpy.context.view_layer.update()
        for role in ("leftUpperArm","rightUpperArm"):
            name=human[role]
            rig=next(r for r in rigs if name in r.pose.bones)
            pb=rig.pose.bones[name]
            child=rig.pose.bones[human[role.replace("UpperArm","LowerArm")]]
            lateral=(rig.matrix_world.to_3x3() @ (child.head-pb.head)).normalized()
            pose_direction(role,lateral*.20+Vector((0,0,-1)))
    # Reframe from evaluated skinned vertices, not stale import bounds.
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    inv = scene.camera.matrix_world.inverted()
    projected = []
    for obj in meshes:
        evaluated = obj.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        try:
            projected.extend(inv @ evaluated.matrix_world @ v.co for v in mesh.vertices)
        finally:
            evaluated.to_mesh_clear()
    xmin,xmax = min(p.x for p in projected),max(p.x for p in projected)
    ymin,ymax = min(p.y for p in projected),max(p.y for p in projected)
    scene.camera.location += scene.camera.matrix_world.to_3x3() @ Vector(((xmin+xmax)/2,(ymin+ymax)/2,0))
    scene.camera.data.ortho_scale = max((xmax-xmin)*1.25,(ymax-ymin)*1280/720*1.25)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.65
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    out = Path("artifacts-character").resolve()
    out.mkdir(exist_ok=True)
    image = out / "portrait.png"
    # Render alpha silhouette to measure actual visible character, excluding invisible mesh bounds.
    if spec.get("source","").endswith(("/victoria.vrm","/ren.vrm")):
        scene.render.film_transparent = True
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.resolution_percentage = 25
        scene.cycles.samples = 4
        probe = out/"framing-probe.png"
        scene.render.filepath = str(probe)
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(str(probe),check_existing=False)
        w,h = img.size
        pixels = list(img.pixels)
        visible = [(i%w,i//w) for i in range(w*h) if pixels[4*i+3]>.5]
        if not visible:
            raise ValueError("Empty character silhouette")
        x0,x1=min(x for x,y in visible),max(x for x,y in visible)
        y0,y1=min(y for x,y in visible),max(y for x,y in visible)
        scale=scene.camera.data.ortho_scale
        scene.camera.location += scene.camera.matrix_world.to_3x3() @ Vector((((x0+x1+1)/2/w-.5)*scale,((y0+y1+1)/2/h-.5)*scale*720/1280,0))
        scene.camera.data.ortho_scale *= max((x1-x0+1)/w/.80,(y1-y0+1)/h/.78)
        bpy.data.images.remove(img)
        scene.render.film_transparent = False
        scene.render.image_settings.color_mode = "RGB"
        scene.render.resolution_percentage = 100
        scene.cycles.samples = 32
    # Controlled textured lighting candidate; retain imported alpha and texture links.
    lighting_report = {"mode":"original","materials_adjusted":0}
    if spec.get("source","").endswith(("/victoria.vrm","/ren.vrm")):
        scene.world.node_tree.nodes["Background"].inputs[1].default_value = .12
        lamps = [o for o in scene.objects if o.type=="LIGHT"]
        for lamp, power, size in zip(lamps,(105,32,85),(.65,1.2,.45)):
            lamp.data.energy = power*height**2
            lamp.data.size = height*size
        materials = {m for obj in meshes for m in obj.data.materials if m and m.use_nodes}
        for mat in materials:
            tree = mat.node_tree
            for node in list(tree.nodes):
                if node.type != "BSDF_PRINCIPLED":
                    continue
                node.inputs["Roughness"].default_value = .85
                node.inputs["Specular IOR Level"].default_value = .18
                color = node.inputs["Base Color"]
                if color.is_linked:
                    source = color.links[0].from_socket
                    adjust = tree.nodes.new("ShaderNodeHueSaturation")
                    adjust.inputs["Saturation"].default_value = 1.18
                    adjust.inputs["Value"].default_value = .92
                    tree.links.new(source,adjust.inputs["Color"])
                    tree.links.new(adjust.outputs["Color"],color)
                lighting_report["materials_adjusted"] += 1
        # Convert imported unlit emission leaves while preserving surrounding alpha/mix graph.
        # Quantized normal/light dot product gives CPU-compatible two-band cel shading.
        lighting_report["graphs"] = []
        converted = 0
        for mat in sorted(materials,key=lambda m:m.name):
            tree=mat.node_tree
            lighting_report["graphs"].append({"material":mat.name,"nodes":[n.type for n in tree.nodes]})
            for node in list(tree.nodes):
                if node.type != "EMISSION":
                    continue
                color=node.inputs["Color"]
                source=color.links[0].from_socket if color.is_linked else None
                normal=tree.nodes.new("ShaderNodeNewGeometry")
                dot=tree.nodes.new("ShaderNodeVectorMath")
                dot.operation="DOT_PRODUCT"
                tree.links.new(normal.outputs["Normal"],dot.inputs[0])
                dot.inputs[1].default_value=tuple((facing-side*.7+Vector((0,0,.65))).normalized())
                ramp=tree.nodes.new("ShaderNodeValToRGB")
                ramp.color_ramp.interpolation="CONSTANT"
                ramp.color_ramp.elements[0].position=0
                facial = "SKIN" in mat.name and "Face" in mat.name
                eye_detail = any(k in mat.name for k in ("Eye","Brow","Eyelash","Mouth"))
                ramp.color_ramp.elements[0].color=(.88,.80,.82,1) if facial else ((1,1,1,1) if eye_detail else (.56,.60,.72,1))
                ramp.color_ramp.elements[1].position=.38
                ramp.color_ramp.elements[1].color=(1,1,1,1)
                tree.links.new(dot.outputs["Value"],ramp.inputs[0])
                mix=tree.nodes.new("ShaderNodeMixRGB")
                mix.blend_type="MULTIPLY"
                mix.inputs[0].default_value=1
                if source is not None:
                    tree.links.new(source,mix.inputs[1])
                else:
                    mix.inputs[1].default_value=tuple(color.default_value)
                tree.links.new(ramp.outputs["Color"],mix.inputs[2])
                tree.links.new(mix.outputs[0],color)
                converted+=1
        lighting_report["cel_emission_converted"]=converted
        lighting_report["mode"]="two-band normal-based textured cel candidate"
        print(json.dumps(lighting_report,ensure_ascii=False))
        if converted==0:
            raise ValueError("No emission material converted; inspect logged node graphs")
        scene.view_settings.exposure = -.25
    (out/"lighting.json").write_text(json.dumps(lighting_report,indent=2))
    if spec.get("source","").endswith(("/victoria.vrm","/ren.vrm")):
        # Alpha-derived outer contour: preserve transparent hair cutouts, composite over neutral background.
        scene.render.film_transparent = True
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        layers = tree.nodes.new("CompositorNodeRLayers")
        dilate = tree.nodes.new("CompositorNodeDilateErode")
        dilate.distance = 2
        tree.links.new(layers.outputs["Alpha"],dilate.inputs[0])
        ink = tree.nodes.new("CompositorNodeSetAlpha")
        ink.inputs["Image"].default_value = (.035,.025,.045,1)
        tree.links.new(dilate.outputs[0],ink.inputs["Alpha"])
        bg = tree.nodes.new("CompositorNodeAlphaOver")
        bg.inputs[1].default_value = (.24,.28,.34,1)
        tree.links.new(ink.outputs[0],bg.inputs[2])
        over = tree.nodes.new("CompositorNodeAlphaOver")
        tree.links.new(bg.outputs[0],over.inputs[1])
        tree.links.new(layers.outputs["Image"],over.inputs[2])
        output = tree.nodes.new("CompositorNodeComposite")
        tree.links.new(over.outputs[0],output.inputs[0])
        (out/"outline.json").write_text(json.dumps({"method":"alpha silhouette dilation","radius_px":2,"face_shadow":"soft warm band","eye_detail":"unshaded","visual_acceptance":False},indent=2))
    scene.render.filepath = str(image)
    start = time.monotonic()
    bpy.ops.render.render(write_still=True)
    report = {"asset_sha256":spec["sha256"],"license":spec["license"],"source":spec["source"],"version":spec["version"],"blender":bpy.app.version_string,"device":"CPU","resolution":[1280,720],"render_seconds":time.monotonic()-start,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"image_bytes":image.stat().st_size,"image_sha256":hashlib.sha256(image.read_bytes()).hexdigest(),"mesh_count":len(meshes),"bone_count":sum(len(r.data.bones) for r in rigs),"visual_acceptance":False,"material_policy":"preserve imported materials; toon quality requires review"}
    (out/"report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
    if "--motion-preview" in sys.argv:
        from mathutils import Quaternion
        if not spec.get("source","").endswith(("/victoria.vrm","/ren.vrm")):
            raise ValueError("Motion preview requires mapped VRM candidate")
        scene.render.fps = 30
        scene.frame_start, scene.frame_end = 1, 90
        roles = {"head": (0,0,1), "chest": (1,0,0), "rightUpperArm": (1,0,0)}
        for role, axis in roles.items():
            name = human[role]
            rig = next(r for r in rigs if name in r.pose.bones)
            pb = rig.pose.bones[name]
            pb.rotation_mode = "QUATERNION"
            base = pb.rotation_quaternion.copy()
            local_axis = (rig.matrix_world @ pb.matrix).to_quaternion().inverted() @ Vector(axis)
            for frame in range(1,91):
                phase = 2*math.pi*(frame-1)/89
                angle = math.radians(18 if role=="head" else (12 if role=="rightUpperArm" else 2.5))*math.sin(phase)
                pb.rotation_quaternion = base @ Quaternion(local_axis,angle)
                pb.keyframe_insert(data_path="rotation_quaternion",frame=frame)
        # Verify evaluated pose changes, not just stochastic render noise.
        samples = []
        for frame in (1,23,45,67,90):
            scene.frame_set(frame)
            bpy.context.view_layer.update()
            sample = {}
            for role in roles:
                name=human[role]
                rig=next(r for r in rigs if name in r.pose.bones)
                sample[role]=list((rig.matrix_world @ rig.pose.bones[name].matrix).to_quaternion())
            samples.append(sample)
        for role in roles:
            assert max(Quaternion(samples[0][role]).rotation_difference(Quaternion(s[role])).angle for s in samples)>math.radians(1), role
        (out/"pose-samples.json").write_text(json.dumps(samples,indent=2))
        if "--save-rig" in sys.argv:
            scene.frame_set(1)
            bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[sys.argv.index("--save-rig")+1]).resolve()))
            return
        frames = out/"frames"
        frames.mkdir(exist_ok=True)
        scene.render.filepath = str(frames/"frame-")
        scene.cycles.samples = 16
        start = time.monotonic()
        bpy.ops.render.render(animation=True)
        files = sorted(frames.glob("frame-*.png"))
        hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
        assert len(files)==90 and len(set(hashes))>30
        (out/"motion.json").write_text(json.dumps({"fps":30,"frames":90,"seconds":3,"native_render":True,"unique_frames":len(set(hashes)),"frame_sha256":hashes,"render_seconds":time.monotonic()-start,"visual_acceptance":False},indent=2))

if __name__ == "__main__":
    main()
