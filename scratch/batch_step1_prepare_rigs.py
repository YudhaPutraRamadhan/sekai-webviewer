import json
import struct
import numpy as np
from scipy.spatial import KDTree
import trimesh
import UnityPy

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

characters = [
    {
        'id': '118',
        'name': 'Mafuyu_Asahina',
        'bundle': 'temp_mafuyu.bundle',
        'mesh_name': 'mdl_sd_118_001_body',
        'glb': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Mafuyu_Asahina_static_backup.glb",
        'out_json': r"D:\Project Gabut\Data Mining\scratch\mafuyu_full_rig_data.json"
    },
    {
        'id': '119',
        'name': 'Ena_Shinonome',
        'bundle': 'temp_ena.bundle',
        'mesh_name': 'mdl_sd_119_001_body',
        'glb': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Ena_Shinonome_static_backup.glb",
        'out_json': r"D:\Project Gabut\Data Mining\scratch\ena_full_rig_data.json"
    },
    {
        'id': '120',
        'name': 'Mizuki_Akiyama',
        'bundle': 'temp_mizuki.bundle',
        'mesh_name': 'mdl_sd_120_001_body',
        'glb': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Mizuki_Akiyama_static_backup.glb",
        'out_json': r"D:\Project Gabut\Data Mining\scratch\mizuki_full_rig_data.json"
    },
    {
        'id': '131',
        'name': 'Hatsune_Miku_25ji',
        'bundle': 'temp_miku25.bundle',
        'mesh_name': 'mdl_sd_131_001_body',
        'glb': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Hatsune_Miku_25ji_static_backup.glb",
        'out_json': r"D:\Project Gabut\Data Mining\scratch\miku25_full_rig_data.json"
    }
]

for char_info in characters:
    name = char_info['name']
    print(f"\n==================== PROCESSING {name} ====================")
    with open(char_info['bundle'], 'rb') as f:
        clean = deobfuscate(f.read())
    env = UnityPy.load(clean)
    
    body_smr = None
    body_mesh = None
    for obj in env.objects:
        if obj.type.name == 'SkinnedMeshRenderer':
            smr = obj.read()
            m = smr.m_Mesh.read()
            if m.m_Name == char_info['mesh_name']:
                body_smr = smr
                body_mesh = m
                break
                
    assert body_smr is not None, f"Body SMR not found for {name}"
    
    # 1. Parse bones
    bone_names = []
    bone_parents = []
    bone_positions_unity = []
    
    for idx, b_ptr in enumerate(body_smr.m_Bones):
        t = b_ptr.read()
        go = t.m_GameObject.read()
        b_name = getattr(go, 'm_Name', getattr(go, 'name', f'bone_{idx}'))
        bone_names.append(b_name)
        
        p_name = 'Root'
        if t.m_Father and t.m_Father.path_id != 0:
            p_t = t.m_Father.read()
            if p_t and p_t.m_GameObject:
                p_go = p_t.m_GameObject.read()
                p_name = getattr(p_go, 'm_Name', getattr(p_go, 'name', 'Root'))
        bone_parents.append(p_name)
        
        bp = body_mesh.m_BindPose[idx]
        inv_mat = np.array([
            [bp.e00, bp.e01, bp.e02, bp.e03],
            [bp.e10, bp.e11, bp.e12, bp.e13],
            [bp.e20, bp.e21, bp.e22, bp.e23],
            [bp.e30, bp.e31, bp.e32, bp.e33],
        ])
        world_mat = np.linalg.inv(inv_mat)
        bone_positions_unity.append(world_mat[:3, 3])
        
    bone_positions_blender = {}
    for i, b_name in enumerate(bone_names):
        ux, uy, uz = bone_positions_unity[i]
        bone_positions_blender[b_name] = [-float(ux), -float(uz), float(uy)]
        
    # 2. Extract vertex data
    vd = body_mesh.m_VertexData
    v_count = vd.m_VertexCount
    raw_data = vd.m_DataSize
    
    unity_verts = []
    for i in range(v_count):
        p = struct.unpack_from('3f', raw_data, i * 40)
        unity_verts.append(p)
    unity_verts = np.array(unity_verts)
    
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
        
    # 3. Match with backup static GLB
    tree = KDTree(unity_verts_glb)
    glb_scene = trimesh.load(char_info['glb'])
    body_geom = glb_scene.geometry['body']
    body_verts = body_geom.vertices
    
    dists, match_indices = tree.query(body_verts)
    print(f"{name}: Body verts = {len(body_verts)}, KDTree max dist = {dists.max():.6f}")
    
    vertex_weight_map = []
    for v_idx, match_idx in enumerate(match_indices):
        weights = unity_weights[match_idx]
        indices = unity_indices[match_idx]
        w_dict = {}
        for w, b_idx in zip(weights, indices):
            if w > 0.0001 and b_idx < len(bone_names):
                b_n = bone_names[b_idx]
                w_dict[b_n] = round(float(w), 5)
        vertex_weight_map.append(w_dict)
        
    payload = {
        'character_name': name,
        'bone_names': bone_names,
        'bone_parents': bone_parents,
        'bone_positions_blender': bone_positions_blender,
        'vertex_weights': vertex_weight_map
    }
    
    with open(char_info['out_json'], 'w') as f:
        json.dump(payload, f)
        
    print(f"Successfully saved {char_info['out_json']} ({len(bone_names)} bones, {len(vertex_weight_map)} vertices)")
