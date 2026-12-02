import json
import struct
import math
import numpy as np
from scipy.spatial import KDTree
import bpy
import mathutils
import UnityPy

print("--- STARTING KANADE RIG PIPELINE ---")

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

with open('temp_kanade_bundle', 'rb') as f:
    clean = deobfuscate(f.read())
env = UnityPy.load(clean)

body_smr = None
for obj in env.objects:
    if obj.type.name == 'SkinnedMeshRenderer':
        smr = obj.read()
        mesh = smr.m_Mesh.read()
        if mesh.m_Name == 'mdl_sd_117_001_body':
            body_smr = smr
            body_mesh = mesh
            break

assert body_smr is not None

# 1. Parse all 63 bones
bone_names = []
bone_parents = []
bone_positions_unity = []

for idx, b_ptr in enumerate(body_smr.m_Bones):
    t = b_ptr.read()
    go = t.m_GameObject.read()
    name = getattr(go, 'm_Name', getattr(go, 'name', f'bone_{idx}'))
    bone_names.append(name)
    
    parent_name = 'Root'
    if t.m_Father and t.m_Father.path_id != 0:
        parent_t = t.m_Father.read()
        if parent_t and parent_t.m_GameObject:
            p_go = parent_t.m_GameObject.read()
            parent_name = getattr(p_go, 'm_Name', getattr(p_go, 'name', 'Root'))
    bone_parents.append(parent_name)
    
    bp = body_mesh.m_BindPose[idx]
    inv_mat = np.array([
        [bp.e00, bp.e01, bp.e02, bp.e03],
        [bp.e10, bp.e11, bp.e12, bp.e13],
        [bp.e20, bp.e21, bp.e22, bp.e23],
        [bp.e30, bp.e31, bp.e32, bp.e33],
    ])
    world_mat = np.linalg.inv(inv_mat)
    bone_positions_unity.append(world_mat[:3, 3])

# Convert Unity bone positions to Blender coords:
# Unity (+X right, +Y up, +Z forward)
# Blender coords: bx = -ux, by = -uz, bz = uy
bone_positions_blender = {}
for i, name in enumerate(bone_names):
    ux, uy, uz = bone_positions_unity[i]
    bone_positions_blender[name] = mathutils.Vector((-ux, -uz, uy))

# 2. Extract vertex weights and indices from Unity
vd = body_mesh.m_VertexData
v_count = vd.m_VertexCount
raw_data = vd.m_DataSize

unity_verts = []
for i in range(v_count):
    p = struct.unpack_from('3f', raw_data, i * 40)
    unity_verts.append(p)
unity_verts = np.array(unity_verts)

# GLB vertex coords: gx = -ux, gy = uy, gz = uz
# Unity to GLB space:
unity_verts_glb = unity_verts.copy()
unity_verts_glb[:, 0] = -unity_verts_glb[:, 0]

s0_size = v_count * 40
s1_size = v_count * 8
s2_offset = s0_size + s1_size

unity_weights = []
unity_indices = []
for i in range(v_count):
    byte_offset = s2_offset + i * 32
    w = struct.unpack_from('4f', raw_data, byte_offset)
    idx = struct.unpack_from('4I', raw_data, byte_offset + 16)
    unity_weights.append(w)
    unity_indices.append(idx)

# KDTree for 100% exact matching
tree = KDTree(unity_verts_glb)

# 3. Setup Blender Scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# Import backup static GLB
glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
bpy.ops.import_scene.gltf(filepath=glb_path)

body = bpy.data.objects['body']
face = bpy.data.objects['face']
mouth = bpy.data.objects['mouth']

# 4. Create Armature with bones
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

# First pass: create all edit bones with heads
created_bones = {"Root": root_b}
for i, name in enumerate(bone_names):
    b = edit_bones.new(name)
    b.head = bone_positions_blender[name]
    # Default tail slightly above or along
    b.tail = b.head + mathutils.Vector((0, 0, 0.05))
    created_bones[name] = b

# Second pass: set parents and smart tails
for i, name in enumerate(bone_names):
    b = created_bones[name]
    pname = bone_parents[i]
    if pname in created_bones:
        b.parent = created_bones[pname]

# Adjust tails towards children where appropriate
for name, b in created_bones.items():
    if len(b.children) == 1:
        child_head = b.children[0].head
        if (child_head - b.head).length > 0.005:
            b.tail = child_head
    elif len(b.children) > 1:
        # Average children heads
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

# 5. Transfer exact vertex skin weights to Body
# In Blender, vertex coordinates of body are:
# (bx, by, bz) where gx = bx, gy = bz, gz = -by
body_verts_glb = []
for v in body.data.vertices:
    # convert Blender vertex to GLB space
    co = v.co
    gx = co.x
    gy = co.z
    gz = -co.y
    body_verts_glb.append((gx, gy, gz))
body_verts_glb = np.array(body_verts_glb)

dists, match_indices = tree.query(body_verts_glb)
print(f"Body vertex matching: max dist = {dists.max():.6f}")

# Create vertex groups for all bones on body
v_groups = {}
for name in bone_names:
    v_groups[name] = body.vertex_groups.new(name=name)

# Assign weights
for v_idx, match_idx in enumerate(match_indices):
    weights = unity_weights[match_idx]
    indices = unity_indices[match_idx]
    for w, b_idx in zip(weights, indices):
        if w > 0.0001 and b_idx < len(bone_names):
            b_name = bone_names[b_idx]
            v_groups[b_name].add([v_idx], float(w), 'ADD')

print("Body weights assigned successfully.")

# Add Armature modifier to body
mod_body = body.modifiers.new(name="Armature", type='ARMATURE')
mod_body.object = arm_obj
body.parent = arm_obj

# 6. Attach Face and Mouth to Head bone (100% rigid)
for obj in [face, mouth]:
    vg = obj.vertex_groups.new(name="Head")
    vert_ids = [v.index for v in obj.data.vertices]
    vg.add(vert_ids, 1.0, 'REPLACE')
    mod = obj.modifiers.new(name="Armature", type='ARMATURE')
    mod.object = arm_obj
    obj.parent = arm_obj
    print(f"{obj.name} attached to Head bone.")

# 7. Create Idle Animation Action
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='POSE')

for pb in arm_obj.pose.bones:
    pb.rotation_mode = 'XYZ'

action = bpy.data.actions.new(name="Idle")
arm_obj.animation_data_create()
arm_obj.animation_data.action = action

fps = 30
duration = 3.0
total_frames = int(fps * duration) # 90 frames

# Keyframe at 0, 45, 90
for frame in [0, 45, 90]:
    bpy.context.scene.frame_set(frame)
    breath = (1.0 - math.cos((frame / total_frames) * 2 * math.pi)) * 0.5
    
    # Hips slight vertical breathing bob
    pb_hips = arm_obj.pose.bones.get('Hips')
    if pb_hips:
        pb_hips.location = mathutils.Vector((0, 0, breath * 0.004))
        pb_hips.keyframe_insert(data_path="location", frame=frame)
        
    # Spine1 gentle breathing tilt
    pb_spine1 = arm_obj.pose.bones.get('Spine1')
    if pb_spine1:
        pb_spine1.rotation_euler = mathutils.Euler((math.radians(breath * 1.5), 0, 0), 'XYZ')
        pb_spine1.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    # Head gentle nod
    pb_head = arm_obj.pose.bones.get('Head')
    if pb_head:
        pb_head.rotation_euler = mathutils.Euler((math.radians(-breath * 1.0), 0, 0), 'XYZ')
        pb_head.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    # Left Arm: relaxed at side (lowered ~52 degrees from T-pose)
    pb_arm_l = arm_obj.pose.bones.get('LeftArm')
    if pb_arm_l:
        # In Blender, LeftArm points +X. Rotate around Y down.
        pb_arm_l.rotation_euler = mathutils.Euler((math.radians(5 + breath * 0.8), math.radians(-52 + breath * 1.2), 0), 'XYZ')
        pb_arm_l.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    # Left ForeArm: slight natural inward bend
    pb_fore_l = arm_obj.pose.bones.get('LeftForeArm')
    if pb_fore_l:
        pb_fore_l.rotation_euler = mathutils.Euler((0, math.radians(-12), math.radians(10)), 'XYZ')
        pb_fore_l.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    # Right Arm: relaxed at side (lowered ~52 degrees from T-pose)
    pb_arm_r = arm_obj.pose.bones.get('RightArm')
    if pb_arm_r:
        # In Blender, RightArm points -X. Rotate around Y down.
        pb_arm_r.rotation_euler = mathutils.Euler((math.radians(5 + breath * 0.8), math.radians(52 - breath * 1.2), 0), 'XYZ')
        pb_arm_r.keyframe_insert(data_path="rotation_euler", frame=frame)
        
    # Right ForeArm: slight natural inward bend
    pb_fore_r = arm_obj.pose.bones.get('RightForeArm')
    if pb_fore_r:
        pb_fore_r.rotation_euler = mathutils.Euler((0, math.radians(12), math.radians(-10)), 'XYZ')
        pb_fore_r.keyframe_insert(data_path="rotation_euler", frame=frame)

bpy.ops.object.mode_set(mode='OBJECT')
print("Idle animation action created with 90 frames.")

# 8. Export to GLB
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
    export_yup=True
)

print("Export completed successfully to:", out_glb_path)
