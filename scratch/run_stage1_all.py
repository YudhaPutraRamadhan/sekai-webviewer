import json
import os
import shutil
import struct
import subprocess
import numpy as np
from scipy.spatial import KDTree
import trimesh
import UnityPy

print("--- STAGE 1: BATCH RIG DATA EXTRACTION FOR ALL 26 CHARACTERS ---")

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

with open("mesh_bundles_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

mysekai_models = [d for d in manifest if "mysekai/character" in d.get("bundle_name", "")]

char_map = {
    '101': ('Ichika_Hoshino', 'Leo_need', 'Ichika Hoshino'),
    '102': ('Saki_Tenma', 'Leo_need', 'Saki Tenma'),
    '103': ('Honami_Mochizuki', 'Leo_need', 'Honami Mochizuki'),
    '104': ('Shiho_Hinomori', 'Leo_need', 'Shiho Hinomori'),
    '105': ('Minori_Hanasato', 'More_More_Jump', 'Minori Hanasato'),
    '106': ('Haruka_Kiritani', 'More_More_Jump', 'Haruka Kiritani'),
    '107': ('Airi_Momoi', 'More_More_Jump', 'Airi Momoi'),
    '108': ('Shizuku_Hinomori', 'More_More_Jump', 'Shizuku Hinomori'),
    '109': ('Kohane_Azusawa', 'Vivid_Bad_Squad', 'Kohane Azusawa'),
    '110': ('An_Shiraishi', 'Vivid_Bad_Squad', 'An Shiraishi'),
    '111': ('Akito_Shinonome', 'Vivid_Bad_Squad', 'Akito Shinonome'),
    '112': ('Toya_Aoyagi', 'Vivid_Bad_Squad', 'Toya Aoyagi'),
    '113': ('Tsukasa_Tenma', 'Wonderlands_Showtime', 'Tsukasa Tenma'),
    '114': ('Emu_Otori', 'Wonderlands_Showtime', 'Emu Otori'),
    '115': ('Nene_Kusanagi', 'Wonderlands_Showtime', 'Nene Kusanagi'),
    '116': ('Rui_Kamishiro', 'Wonderlands_Showtime', 'Rui Kamishiro'),
    '117': ('Kanade_Yoisaki', 'Nightcord_25ji', 'Kanade Yoisaki'),
    '118': ('Mafuyu_Asahina', 'Nightcord_25ji', 'Mafuyu Asahina'),
    '119': ('Ena_Shinonome', 'Nightcord_25ji', 'Ena Shinonome'),
    '120': ('Mizuki_Akiyama', 'Nightcord_25ji', 'Mizuki Akiyama'),
    '121': ('Hatsune_Miku_Original', 'Virtual_Singer', 'Hatsune Miku (Original)'),
    '127': ('Hatsune_Miku_Leo_need', 'Leo_need', 'Hatsune Miku (Leo/need)'),
    '128': ('Hatsune_Miku_MMJ', 'More_More_Jump', 'Hatsune Miku (MMJ)'),
    '129': ('Hatsune_Miku_VBS', 'Vivid_Bad_Squad', 'Hatsune Miku (VBS)'),
    '130': ('Hatsune_Miku_WxS', 'Wonderlands_Showtime', 'Hatsune Miku (WxS)'),
    '131': ('Hatsune_Miku_25ji', 'Nightcord_25ji', 'Hatsune Miku (25-ji)'),
    '133': ('Kagamine_Rin_MMJ', 'More_More_Jump', 'Kagamine Rin (MMJ)'),
    '139': ('Kagamine_Len_VBS', 'Vivid_Bad_Squad', 'Kagamine Len (VBS)'),
    '142': ('Megurine_Luka_Leo_need', 'Leo_need', 'Megurine Luka (Leo/need)'),
    '149': ('MEIKO_VBS', 'Vivid_Bad_Squad', 'MEIKO (VBS)'),
    '155': ('KAITO_WxS', 'Wonderlands_Showtime', 'KAITO (WxS)'),
}

already_done = {'117', '118', '119', '120', '131'}
os.makedirs(r"scratch\rig_data", exist_ok=True)
os.makedirs(r"scratch\temp_bundles", exist_ok=True)

processed = 0
for item in mysekai_models:
    b_name = item['bundle_name']
    char_id = b_name.split("_")[2]
    if char_id in already_done:
        continue
        
    char_code, unit, display_name = char_map[char_id]
    print(f"\n[{processed+1}/26] Processing {display_name} ({unit})...")
    
    unit_dir = os.path.join(r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI", unit)
    orig_glb = os.path.join(unit_dir, f"{char_code}.glb")
    backup_glb = os.path.join(unit_dir, f"{char_code}_static_backup.glb")
    
    # Backup static GLB
    if not os.path.exists(backup_glb):
        shutil.copy2(orig_glb, backup_glb)
        print(f"  Created backup: {backup_glb}")
        
    # Pull bundle from BlueStacks
    remote = f"/sdcard/Android/data/{item['file']}"
    local_bundle = os.path.join(r"scratch\temp_bundles", f"temp_{char_id}.bundle")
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
        
    # Parse bones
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
        
    # Extract vertex data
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
        
    tree = KDTree(unity_verts_glb)
    glb_scene = trimesh.load(backup_glb)
    body_geom = glb_scene.geometry['body']
    body_verts = body_geom.vertices
    
    dists, match_indices = tree.query(body_verts)
    print(f"  KDTree match: count={len(body_verts)}, max dist={dists.max():.6f}")
    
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
        
    out_json = os.path.join(r"scratch\rig_data", f"{char_code}_rig.json")
    payload = {
        'char_id': char_id,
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
        
    print(f"  Saved rig data: {out_json} ({len(bone_names)} bones, {len(vertex_weight_map)} verts)")
    processed += 1

print(f"\n--- STAGE 1 FINISHED: Processed {processed} characters successfully! ---")
