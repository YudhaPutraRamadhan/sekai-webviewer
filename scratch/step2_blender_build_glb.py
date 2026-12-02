import json
import math
import bpy
import mathutils

print("--- STEP 2: REBUILD GLB WITH CLEAN SANTAI (IDLE) ONLY ---")

# Reset Blender
bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Load rig data JSON
json_path = r"D:\Project Gabut\Data Mining\scratch\kanade_full_rig_data.json"
with open(json_path, 'r') as f:
    rig_data = json.load(f)

bone_names = rig_data['bone_names']
bone_parents = rig_data['bone_parents']
bone_positions = rig_data['bone_positions_blender']
vertex_weights = rig_data['vertex_weights']

# 2. Import original backup static GLB
glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
bpy.ops.import_scene.gltf(filepath=glb_path)

body = bpy.data.objects['body']
face = bpy.data.objects['face']
mouth = bpy.data.objects['mouth']

# 3. Create Armature
arm_data = bpy.data.armatures.new("Armature")
arm_obj = bpy.data.objects.new("Armature", arm_data)
bpy.context.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='EDIT')

edit_bones = arm_obj.data.edit_bones

# Add Root bone
root_b = edit_bones.new("Root")
root_b.head = mathutils.Vector((0, 0, 0))
root_b.tail = mathutils.Vector((0, 0, 0.1))

created_bones = {"Root": root_b}
for name in bone_names:
    b = edit_bones.new(name)
    pos = bone_positions[name]
    b.head = mathutils.Vector(pos)
    b.tail = b.head + mathutils.Vector((0, 0, 0.05))
    created_bones[name] = b

# Set parents
for i, name in enumerate(bone_names):
    b = created_bones[name]
    pname = bone_parents[i]
    if pname in created_bones:
        b.parent = created_bones[pname]

# Adjust tails towards children
for name, b in created_bones.items():
    if len(b.children) == 1:
        child_head = b.children[0].head
        if (child_head - b.head).length > 0.005:
            b.tail = child_head
    elif len(b.children) > 1:
        avg_head = mathutils.Vector((0, 0, 0))
        for c in b.children:
            avg_head += c.head
        avg_head /= len(b.children)
        if (avg_head - b.head).length > 0.005:
            b.tail = avg_head

# Specific tip adjustments
if "Head" in created_bones:
    created_bones["Head"].tail = created_bones["Head"].head + mathutils.Vector((0, 0, 0.25))
if "LeftHand" in created_bones:
    created_bones["LeftHand"].tail = created_bones["LeftHand"].head + mathutils.Vector((0.05, 0, 0))
if "RightHand" in created_bones:
    created_bones["RightHand"].tail = created_bones["RightHand"].head + mathutils.Vector((-0.05, 0, 0))
if "LeftFoot_end" in created_bones:
    created_bones["LeftFoot_end"].tail = created_bones["LeftFoot_end"].head + mathutils.Vector((0, -0.04, 0))
if "RightFoot_end" in created_bones:
    created_bones["RightFoot_end"].tail = created_bones["RightFoot_end"].head + mathutils.Vector((0, -0.04, 0))

bpy.ops.object.mode_set(mode='OBJECT')
print(f"Created {len(arm_obj.data.bones)} bones in Armature.")

# 4. Assign vertex weights to body
v_groups = {}
for name in bone_names:
    v_groups[name] = body.vertex_groups.new(name=name)

bone_to_verts = {name: ([], []) for name in bone_names}
for v_idx, w_dict in enumerate(vertex_weights):
    for b_name, weight in w_dict.items():
        if b_name in bone_to_verts:
            bone_to_verts[b_name][0].append(v_idx)
            bone_to_verts[b_name][1].append(weight)

for b_name, (v_list, w_list) in bone_to_verts.items():
    if v_list:
        vg = v_groups[b_name]
        for v_i, w in zip(v_list, w_list):
            vg.add([v_i], w, 'REPLACE')

print(f"Assigned skin weights to {len(vertex_weights)} vertices on body.")

# Add Armature modifier to body
mod_body = body.modifiers.new(name="Armature", type='ARMATURE')
mod_body.object = arm_obj
body.parent = arm_obj

# 5. Face and Mouth: 100% rigid weight to Head bone
for mesh_obj in [face, mouth]:
    vg = mesh_obj.vertex_groups.new(name="Head")
    all_verts = [v.index for v in mesh_obj.data.vertices]
    vg.add(all_verts, 1.0, 'REPLACE')
    mod = mesh_obj.modifiers.new(name="Armature", type='ARMATURE')
    mod.object = arm_obj
    mesh_obj.parent = arm_obj

# 6. Build Clean Animations: Only "Idle" (Santai) and "TPose" (Rest)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='POSE')

for pb in arm_obj.pose.bones:
    pb.rotation_mode = 'XYZ'

arm_obj.animation_data_create()

def reset_pose():
    for pb in arm_obj.pose.bones:
        pb.location = mathutils.Vector((0, 0, 0))
        pb.rotation_euler = mathutils.Euler((0, 0, 0), 'XYZ')
        pb.scale = mathutils.Vector((1, 1, 1))

# --- ACTION 1: IDLE (Santai / Nafas Alami) ---
reset_pose()
act_idle = bpy.data.actions.new(name="Idle")
slot_idle = act_idle.slots.new(name="Armature", id_type='OBJECT')
arm_obj.animation_data.action = act_idle

fps = 30
total_frames = 90 # 3.0s
for frame in [0, 15, 30, 45, 60, 75, 90]:
    bpy.context.scene.frame_set(frame)
    breath = (1.0 - math.cos((frame / total_frames) * 2 * math.pi)) * 0.5
    
    pb_hips = arm_obj.pose.bones.get('Hips')
    if pb_hips:
        pb_hips.location = mathutils.Vector((0, 0, breath * 0.0025))
        pb_hips.keyframe_insert(data_path="location", frame=frame)
        
    pb_spine1 = arm_obj.pose.bones.get('Spine1')
    if pb_spine1:
        pb_spine1.rotation_euler = mathutils.Euler((math.radians(breath * 1.0), 0, 0), 'XYZ')
        pb_spine1.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    pb_head = arm_obj.pose.bones.get('Head')
    if pb_head:
        pb_head.rotation_euler = mathutils.Euler((math.radians(-breath * 0.7), 0, 0), 'XYZ')
        pb_head.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    pb_arm_l = arm_obj.pose.bones.get('LeftArm')
    if pb_arm_l:
        pb_arm_l.rotation_euler = mathutils.Euler((math.radians(-52 + breath * 1.5), 0, math.radians(-4)), 'XYZ')
        pb_arm_l.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    pb_fore_l = arm_obj.pose.bones.get('LeftForeArm')
    if pb_fore_l:
        pb_fore_l.rotation_euler = mathutils.Euler((math.radians(-14 + breath * 0.6), 0, math.radians(-8)), 'XYZ')
        pb_fore_l.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    pb_arm_r = arm_obj.pose.bones.get('RightArm')
    if pb_arm_r:
        pb_arm_r.rotation_euler = mathutils.Euler((math.radians(-52 + breath * 1.5), 0, math.radians(4)), 'XYZ')
        pb_arm_r.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    pb_fore_r = arm_obj.pose.bones.get('RightForeArm')
    if pb_fore_r:
        pb_fore_r.rotation_euler = mathutils.Euler((math.radians(-14 + breath * 0.6), 0, math.radians(8)), 'XYZ')
        pb_fore_r.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    for hair_b in ['EX_B_hair_N_01', 'EX_B_hair_L_01', 'EX_B_hair_R_01', 'EX_CS_hair_L_01', 'EX_CS_hair_R_01']:
        pb_hair = arm_obj.pose.bones.get(hair_b)
        if pb_hair:
            pb_hair.rotation_euler = mathutils.Euler((math.radians(-breath * 1.8), 0, 0), 'XYZ')
            pb_hair.keyframe_insert(data_path="rotation_euler", frame=frame)

# Push to NLA Track
track_idle = arm_obj.animation_data.nla_tracks.new()
track_idle.name = "Track_Idle"
strip_idle = track_idle.strips.new("Idle", 0, act_idle)
strip_idle.action_slot = slot_idle


# --- ACTION 2: TPOSE (T-Pose Original) ---
reset_pose()
act_tpose = bpy.data.actions.new(name="TPose")
slot_tpose = act_tpose.slots.new(name="Armature", id_type='OBJECT')
arm_obj.animation_data.action = act_tpose
bpy.context.scene.frame_set(0)
for pb in arm_obj.pose.bones:
    pb.location = mathutils.Vector((0, 0, 0))
    pb.rotation_euler = mathutils.Euler((0, 0, 0), 'XYZ')
    pb.keyframe_insert(data_path="rotation_euler", frame=0)

track_tpose = arm_obj.animation_data.nla_tracks.new()
track_tpose.name = "Track_TPose"
strip_tpose = track_tpose.strips.new("TPose", 0, act_tpose)
strip_tpose.action_slot = slot_tpose

# Set default active action to Idle
arm_obj.animation_data.action = act_idle
bpy.ops.object.mode_set(mode='OBJECT')
print("Clean actions (Idle & TPose) successfully keyframed!")

# 7. Export to final GLB
out_glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki.glb"

bpy.ops.object.select_all(action='DESELECT')
arm_obj.select_set(True)
body.select_set(True)
face.select_set(True)
mouth.select_set(True)
bpy.context.view_layer.objects.active = arm_obj

bpy.ops.export_scene.gltf(
    filepath=out_glb_path,
    export_format='GLB',
    use_selection=True,
    export_animations=True,
    export_skins=True,
    export_morph=True,
    export_all_influences=False,
    export_def_bones=True
)

print(f"Successfully exported clean GLB to: {out_glb_path}")
