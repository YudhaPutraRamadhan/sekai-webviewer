import json, struct, trimesh, numpy as np
from scipy.spatial import KDTree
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

for obj in env.objects:
    if obj.type.name == 'SkinnedMeshRenderer':
        smr = obj.read()
        mesh = smr.m_Mesh.read()
        if mesh.m_Name == 'mdl_sd_117_001_body':
            body_smr = smr
            body_mesh = mesh
            break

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

tree = KDTree(unity_verts_glb)

glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
glb_scene = trimesh.load(glb_path)
body_geom = glb_scene.geometry['body']
body_verts = body_geom.vertices

dists, match_indices = tree.query(body_verts)
print(f"Max dist: {dists.max()}")
print(f"Number of dist > 0.001: {(dists > 0.001).sum()}")

# Let's check stream 2 skin weights unpacking:
s0_size = v_count * 40
s1_size = v_count * 8
s2_offset = s0_size + s1_size

unity_weights = []
unity_indices = []
for i in range(v_count):
    byte_offset = s2_offset + i * 32
    idx = struct.unpack_from('4I', raw_data, byte_offset)
    w = struct.unpack_from('4f', raw_data, byte_offset + 16)
    unity_weights.append(w)
    unity_indices.append(idx)

# Check sum of weights for all matched vertices
bad_weight_sums = 0
unweighted_verts = []
for v_idx, match_idx in enumerate(match_indices):
    w = unity_weights[match_idx]
    s = sum(w)
    if abs(s - 1.0) > 0.01:
        bad_weight_sums += 1
        unweighted_verts.append((v_idx, match_idx, s, w, unity_indices[match_idx]))

print(f"Bad weight sums: {bad_weight_sums} out of {len(match_indices)}")
if unweighted_verts:
    print(f"First 5 bad weights: {unweighted_verts[:5]}")
