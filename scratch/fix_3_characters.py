import os
import shutil
import struct
import subprocess
import json
import numpy as np
from scipy.spatial import KDTree
import trimesh
import UnityPy

print("--- FIXING RIG DATA FOR ICHIKA (101), RUI (116), MEIKO (149) ---")

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

target_chars = {
    '101': ('Ichika_Hoshino', 'Leo_need', 'Ichika Hoshino'),
    '116': ('Rui_Kamishiro', 'Wonderlands_Showtime', 'Rui Kamishiro'),
    '149': ('MEIKO_VBS', 'Vivid_Bad_Squad', 'MEIKO (VBS)'),
}

with open("mesh_bundles_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

for item in manifest:
    if "mysekai/character" not in item.get("bundle_name", ""):
        continue
    cid = item['bundle_name'].split("_")[2]
    if cid not in target_chars:
        continue
        
    char_code, unit, display_name = target_chars[cid]
    print(f"\nProcessing {display_name} ({unit})...")
    
    unit_dir = os.path.join(r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI", unit)
    orig_glb = os.path.join(unit_dir, f"{char_code}.glb")
    backup_glb = os.path.join(unit_dir, f"{char_code}_static_backup.glb")
    
    remote = f"/sdcard/Android/data/{item['file']}"
    local_bundle = os.path.join(r"scratch\temp_bundles", f"temp_{cid}.bundle")
    subprocess.run([ADB, "pull", remote, local_bundle], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    if not os.path.exists(local_bundle) or os.path.getsize(local_bundle) == 0:
        print(f"  ERROR: Could not pull {remote}")
        continue
        
    with open(local_bundle, "rb") as f:
        clean = deobfuscate(f.read())
    try:
        os.remove(local_bundle)
    except:
        pass
        
    env = UnityPy.load(clean)
    body_smr = None
    body_mesh = None
    for obj in env.objects:
        if obj.type.name == 'SkinnedMeshRenderer':
            smr = obj.read()
            m = smr.m_Mesh.read()
            if 'body' in m.m_Name.lower():
                body_smr = smr
                body_mesh = m
                break
                
    if body_smr is None:
        print(f"  ERROR: Body SMR not found for {char_code}")
        continue
        
    bone_names = []
    bone_parents = []
    bone_positions_unity = []
    
    for idx, b_ptr in enumerate(body_smr.m_Bones):
        t = b_ptr.read()
        go = t.m_GameObject.read()
        b_n = getattr(go, 'm_Name', getattr(go, 'name', f'bone_{idx}'))
        bone_names.append(b_n)
        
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
    for i, b_n in enumerate(bone_names):
        ux, uy, uz = bone_positions_unity[i]
        bone_positions_blender[b_n] = [-float(ux), -float(uz), float(uy)]
        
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
    
    # DYNAMIC STRIDES
    stream_strides = {}
    for ch in vd.m_Channels:
        if ch.dimension > 0:
            st = ch.stream
            fmt_size = 4 if ch.format in (0, 10) else 1
            end_offset = ch.offset + ch.dimension * fmt_size
            stream_strides[st] = max(stream_strides.get(st, 0), end_offset)
            
    print(f"  Stream strides for {char_code}: {stream_strides}")
    s0_raw = v_count * stream_strides[0]
    s0_aligned = (s0_raw + 15) & ~15
    s1_raw = v_count * stream_strides[1]
    s1_aligned = (s1_raw + 15) & ~15
    s2_offset = s0_aligned + s1_aligned
    
    unity_weights = []
    unity_indices = []
    for i in range(v_count):
        byte_offset = s2_offset + i * stream_strides[2]
        w = struct.unpack_from('4f', raw_data, byte_offset)
        idx = struct.unpack_from('4I', raw_data, byte_offset + 16)
        unity_weights.append(w)
        unity_indices.append(idx)
        
    tree = KDTree(unity_verts_glb)
    glb_scene = trimesh.load(backup_glb)
    body_geom = glb_scene.geometry['body']
    body_verts = body_geom.vertices
    
    dists, match_indices = tree.query(body_verts)
    print(f"  KDTree match: count={len(body_verts)}, max dist={dists.max():.6f}")
    
    vertex_weight_map = []
    empty_count = 0
    for v_idx, match_idx in enumerate(match_indices):
        weights = unity_weights[match_idx]
        indices = unity_indices[match_idx]
        w_dict = {}
        for w, b_idx in zip(weights, indices):
            if w > 0.0001 and b_idx < len(bone_names):
                b_n = bone_names[b_idx]
                w_dict[b_n] = round(float(w), 5)
        if len(w_dict) == 0:
            empty_count += 1
        vertex_weight_map.append(w_dict)
        
    print(f"  Empty weights in mapped vertices: {empty_count} / {len(vertex_weight_map)}")
    
    out_json = os.path.join(r"scratch\rig_data", f"{char_code}_rig.json")
    payload = {
        'char_id': cid,
        'char_code': char_code,
        'unit': unit,
        'display_name': display_name,
        'backup_glb': backup_glb,
        'target_glb': orig_glb,
        'bone_names': bone_names,
        'bone_parents': bone_parents,
        'bone_positions_blender': bone_positions_blender,
        'vertex_weights': vertex_weight_map
    }
    with open(out_json, 'w') as f:
        json.dump(payload, f)
        
    print(f"  Updated rig data: {out_json}")

print("\n--- STAGE 1 RE-EXTRACTION FINISHED ---")
