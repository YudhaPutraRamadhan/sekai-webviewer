import json
import struct
import numpy as np
from scipy.spatial import KDTree
import trimesh
import UnityPy

print("--- STEP 1: PREPARING RIG DATA WITH OFFICIAL PJSK WEIGHTS (ALIGNED) ---")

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
    bone_positions_blender[name] = [-float(ux), -float(uz), float(uy)]

# 2. Extract vertex weights and indices from Unity with 16-byte stream alignment
vd = body_mesh.m_VertexData
v_count = vd.m_VertexCount
raw_data = vd.m_DataSize

unity_verts = []
for i in range(v_count):
    p = struct.unpack_from('3f', raw_data, i * 40)
    unity_verts.append(p)
unity_verts = np.array(unity_verts)

# GLB vertex coords: gx = -ux, gy = uy, gz = uz
unity_verts_glb = unity_verts.copy()
unity_verts_glb[:, 0] = -unity_verts_glb[:, 0]

s0_raw = v_count * 40
s0_aligned = (s0_raw + 15) & ~15
s1_raw = v_count * 8
s1_aligned = (s1_raw + 15) & ~15
s2_offset = s0_aligned + s1_aligned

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

# Load backup static GLB to get the exact vertex list
glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
glb_scene = trimesh.load(glb_path)
body_geom = glb_scene.geometry['body']
body_verts = body_geom.vertices # shape (3944, 3)

dists, match_indices = tree.query(body_verts)
print(f"Body vertex matching: max dist = {dists.max():.6f}, count = {len(body_verts)}")

# Per-vertex weight mapping: list of dicts {bone_name: weight}
vertex_weight_map = []
for v_idx, match_idx in enumerate(match_indices):
    weights = unity_weights[match_idx]
    indices = unity_indices[match_idx]
    w_dict = {}
    for w, b_idx in zip(weights, indices):
        if w > 0.0001 and b_idx < len(bone_names):
            b_name = bone_names[b_idx]
            w_dict[b_name] = round(float(w), 5)
    vertex_weight_map.append(w_dict)

payload = {
    'bone_names': bone_names,
    'bone_parents': bone_parents,
    'bone_positions_blender': bone_positions_blender,
    'vertex_weights': vertex_weight_map
}

with open('scratch/kanade_full_rig_data.json', 'w') as f:
    json.dump(payload, f)

print(f"Saved scratch/kanade_full_rig_data.json with {len(bone_names)} bones and {len(vertex_weight_map)} vertices!")
