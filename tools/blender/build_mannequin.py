# Blender 4.x headless builder for the Moovclip reference athlete.
# Generates a reusable stylized-realistic humanoid GLB and a first squat action.
import bpy, math, json, os
from mathutils import Vector

OUT = os.environ.get("MOOVCLIP_OUT", "assets/mannequin/moovclip-athlete.glb")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.armatures, bpy.data.actions):
    pass

def mat(name, color, rough=0.48, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metallic
    return m
skin=mat("Skin | deep warm brown",(0.20,0.075,0.045),.42)
skin_hi=mat("Muscle activation | coral orange",(0.78,0.075,0.035),.38)
shorts=mat("Shorts | matte black",(0.012,0.014,0.018),.72)
white=mat("Socks | white",(0.82,0.84,0.86),.65)
shoe=mat("Trainers | light grey",(0.48,0.52,0.56),.5)
hair=mat("Hair and beard",(0.018,0.012,0.01),.9)
eye=mat("Eyes",(0.012,0.009,0.008),.25)
floor_mat=mat("Backdrop",(0.005,0.005,0.006),.95)

def uv(name, loc, scale, material, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons:p.use_smooth=True
    return o

def capsule(name,a,b,r1,r2,material):
    a,b=Vector(a),Vector(b); d=b-a
    o=uv(name,(a+b)/2,(r1,r2,d.length/2+r1*.35),material)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    return o

# Character centered on Z-up, facing -Y; body is built from smooth anatomical volumes.
parts=[]
parts += [uv("Pelvis",(0,0,1.02),(.31,.20,.25),skin)]
parts += [uv("Torso",(0,0,1.48),(.40,.23,.48),skin)]
parts += [uv("Chest",(0,-.015,1.67),(.43,.235,.25),skin)]
parts += [uv("Neck",(0,0,1.92),(.12,.13,.17),skin)]
parts += [uv("Head",(0,-.005,2.13),(.19,.18,.255),skin)]
parts += [uv("Hair cap",(0,.005,2.29),(.195,.18,.12),hair)]
parts += [uv("Beard",(0,-.145,2.02),(.145,.065,.105),hair)]
for s in (-1,1):
    parts += [uv("Ear",(s*.19,0,2.12),(.045,.045,.07),skin)]
    parts += [uv("Eye",(s*.075,-.17,2.17),(.025,.018,.018),eye)]
    parts += [uv("Deltoid",(s*.47,0,1.73),(.17,.18,.19),skin)]
    parts += [capsule("Upper arm",(s*.49,0,1.69),(s*.57,0,1.34),.115,.12,skin)]
    parts += [uv("Biceps highlight",(s*.565,-.105,1.48),(.075,.035,.16),skin_hi)]
    parts += [capsule("Forearm",(s*.57,0,1.34),(s*.59,-.02,1.02),.085,.095,skin)]
    parts += [uv("Hand",(s*.59,-.025,.96),(.085,.06,.12),skin)]
    parts += [capsule("Thigh",(s*.18,0,.98),(s*.20,0,.55),.17,.19,skin)]
    parts += [uv("Quadriceps activation",(s*.20,-.145,.76),(.105,.035,.23),skin_hi)]
    parts += [uv("Knee",(s*.20,0,.52),(.115,.12,.12),skin)]
    parts += [capsule("Shin",(s*.20,0,.50),(s*.20,0,.14),.09,.105,skin)]
    parts += [uv("Sock",(s*.20,-.015,.105),(.105,.14,.12),white)]
    parts += [uv("Trainer",(s*.20,-.11,.055),(.12,.23,.075),shoe)]
# Shorts and glute activation panels
parts += [uv("Black training shorts",(0,0,.99),(.34,.225,.26),shorts)]
for s in (-1,1):
    parts += [uv("Glute activation",(s*.19,.16,1.07),(.13,.035,.13),skin_hi)]

# Rig with named bones. Mesh parts are rigidly parented to the closest major bone
# for a dependable first GLB; production deformation weights can replace this later.
arm_data=bpy.data.armatures.new("Moovclip_Rig")
arm=bpy.data.objects.new("Moovclip_Rig",arm_data); bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
bones=[
("root",(0,0,0),(0,0,1.0),None),
("spine",(0,0,1.0),(0,0,1.75),"root"),
("head",(0,0,1.75),(0,0,2.25),"spine"),
("upper_arm.L",(.4,0,1.72),(.57,0,1.34),"spine"),
("forearm.L",(.57,0,1.34),(.59,0,1.02),"upper_arm.L"),
("upper_arm.R",(-.4,0,1.72),(-.57,0,1.34),"spine"),
("forearm.R",(-.57,0,1.34),(-.59,0,1.02),"upper_arm.R"),
("thigh.L",(.18,0,1.0),(.20,0,.52),"root"),
("shin.L",(.20,0,.52),(.20,0,.14),"thigh.L"),
("thigh.R",(-.18,0,1.0),(-.20,0,.52),"root"),
("shin.R",(-.20,0,.52),(-.20,0,.14),"thigh.R")]
for name,h,t,parent in bones:
    b=arm_data.edit_bones.new(name); b.head=h; b.tail=t
    if parent:b.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT'); arm.select_set(False)

# Bind separate anatomical volumes rigidly to named bones while preserving their world transforms.
def bone_for(obj):
    n=obj.name.lower()
    if any(k in n for k in ("thigh","quadriceps","knee","glute","shorts")): return "thigh.L" if obj.location.x >= 0 else "thigh.R"
    if "shin" in n or "sock" in n or "trainer" in n: return "shin.L" if obj.location.x >= 0 else "shin.R"
    if any(k in n for k in ("upper arm","deltoid","biceps","forearm","hand")): return ("upper_arm.L" if obj.location.x >= 0 else "upper_arm.R") if any(k in n for k in ("upper arm","deltoid","biceps")) else ("forearm.L" if obj.location.x >= 0 else "forearm.R")
    if any(k in n for k in ("head","hair","beard","eye","ear")): return "head"
    return "spine"
for o in parts:
    world_matrix=o.matrix_world.copy()
    o.parent=arm; o.parent_type='BONE'; o.parent_bone=bone_for(o)
    o.matrix_world=world_matrix

# Add a squat cycle on leg bones as the first animation proof.
scene=bpy.context.scene; scene.frame_start=1; scene.frame_end=32
for bone_name in ("thigh.L","thigh.R","shin.L","shin.R"):
    pb=arm.pose.bones[bone_name]; pb.rotation_mode='XYZ'
    for f,ang in ((1,0),(9,math.radians(24) if "thigh" in bone_name else math.radians(-38)),(17,math.radians(34) if "thigh" in bone_name else math.radians(-52)),(25,math.radians(12) if "thigh" in bone_name else math.radians(-18)),(32,0)):
        pb.rotation_euler[0]=ang; pb.keyframe_insert(data_path="rotation_euler",frame=f)
if arm.animation_data and arm.animation_data.action: arm.animation_data.action.name="01_Squat_Cycle"

# Studio ground and camera; background color is embedded in the scene.
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.035))
ground=bpy.context.object; ground.name="Studio_Background"; ground.data.materials.append(floor_mat)
world=bpy.data.worlds.new("Moovclip Dark Studio") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world=world; world.use_nodes=True; world.node_tree.nodes["Background"].inputs[0].default_value=(.005,.005,.006,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.5
bpy.ops.object.camera_add(location=(3.0,-6.8,1.35)); cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.15))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=55; scene.camera=cam
for loc,power,size in [(( -3,-4,4),850,4),((3,1,3),650,3),((0,3,2),450,2)]:
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.data.energy=power; l.data.shape='DISK'; l.data.size=size
    l.rotation_euler=(Vector((0,0,1.2))-l.location).to_track_quat('-Z','Y').to_euler()
scene.render.engine='BLENDER_EEVEE'  # Blender 5.x enum
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
# Export character, rig, camera, lights and ground to GLB.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animations=True, export_skins=True)
# Render an eight-frame visual proof into clips/ so the repository contains a usable example.
DEMO_DIR = os.environ.get("MOOVCLIP_DEMO_OUT", "clips/mannequin-demo")
os.makedirs(DEMO_DIR, exist_ok=True)
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
for index, frame in enumerate((1,5,9,13,17,21,25,29), start=1):
    scene.frame_set(frame)
    scene.render.filepath=os.path.join(DEMO_DIR, f"{index:02d}.png")
    bpy.ops.render.render(write_still=True)
print("GLB_CREATED",OUT)
print("DEMO_FRAMES_CREATED",DEMO_DIR)
