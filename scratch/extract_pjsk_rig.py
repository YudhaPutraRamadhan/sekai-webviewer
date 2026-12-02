import struct
import json
import numpy as np
import UnityPy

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

# 1. Find SMR and Mesh
body_smr = None
for obj in env.objects:
    if obj.type.name == 'SkinnedMeshRenderer':
        smr = obj.read()
        mesh = smr.m_Mesh.read()
        if mesh.m_Name == 'mdl_sd_117_001_body':
            body_smr = smr
            body_mesh = mesh
            break

assert body_smr is not None, "Body SMR not found!"

# 2. Extract bones and hierarchy
bones_data = []
for idx, b_ptr in enumerate(body_smr.m_Bones):
    t = b_ptr.read()
    go = t.m_GameObject.read()
    name = getattr(go, 'm_Name', getattr(go, 'name', 'unnamed'))
    
    parent_name = 'Root'
    if t.m_Father and t.m_Father.path_id != 0:
        parent_t = t.m_Father.read()
        if parent_t and parent_t.m_GameObject:
            p_go = parent_t.m_GameObject.read()
            parent_name = getattr(p_go, 'm_Name', getattr(p_go, 'name', 'Root'))
            
    bp = body_mesh.m_BindPose[idx]
    # Unity matrix (row-major e00..e33)
    inv_mat = np.array([
        [bp.e00, bp.e01, bp.e02, bp.e03],
        [bp.e10, bp.e11, bp.e12, bp.e13],
        [bp.e20, bp.e21, bp.e22, bp.e23],
        [bp.e30, bp.e31, bp.e32, bp.e33],
    ])
    # World matrix = inv(inv_mat)
    world_mat = np.linalg.inv(inv_mat)
    
    bones_data.append({
        'index': idx,
        'name': name,
        'parent': parent_name,
        'world_pos': world_mat[:3, 3].tolist(),
        'world_mat': world_mat.tolist()
    })

print(f"Extracted {len(bones_data)} bones.")

# 3. Extract Vertex Weights & Indices from stream 2
vd = body_mesh.m_VertexData
v_count = vd.m_VertexCount
raw_data = vd.m_DataSize

# Stream 0: pos (12), norm (12), tangent (16) = 40 bytes
# Stream 1: uv (8 bytes)
# Stream 2: 4 float weights (16 bytes), 4 uint32 indices (16 bytes) = 32 bytes
s0_size = v_count * 40
s1_size = v_count * 8
s2_offset = s0_size + s1_size

skin_weights = []
skin_indices = []

for i in range(v_count):
    byte_offset = s2_offset + i * 32
    w = struct.unpack_from('4f', raw_data, byte_offset)
    idx = struct.unpack_from('4I', raw_data, byte_offset + 16)
    skin_weights.append(list(w))
    skin_indices.append(list(idx))

print(f"Extracted skinning for {len(skin_weights)} vertices.")

# Save to json
out_data = {
    'bones': bones_data,
    'skin_weights': skin_weights,
    'skin_indices': skin_indices
}

with open('scratch/kanade_rig_data.json', 'w') as f:
    json.dump(out_data, f)

print("Saved scratch/kanade_rig_data.json successfully!")
