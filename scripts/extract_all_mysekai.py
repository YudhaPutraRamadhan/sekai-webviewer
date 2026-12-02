import subprocess
import os
import io
import json
import trimesh
from PIL import Image
import UnityPy

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
UnityPy.config.FALLBACK_UNITY_VERSION = "2020.3.34f1"
XOR_MASK = b"\xff\xff\xff\xff\xff\x00\x00\x00"

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

# Load manifest
with open("mesh_bundles_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

mysekai_models = [d for d in manifest if "mysekai/character" in d.get("bundle_name", "")]

char_map = {
    '101': ('Ichika_Hoshino', 'Leo_need', 'Ichika Hoshino', '🎸', False),
    '102': ('Saki_Tenma', 'Leo_need', 'Saki Tenma', '🎹', False),
    '103': ('Honami_Mochizuki', 'Leo_need', 'Honami Mochizuki', '🥁', False),
    '104': ('Shiho_Hinomori', 'Leo_need', 'Shiho Hinomori', '🎸', False),
    '105': ('Minori_Hanasato', 'More_More_Jump', 'Minori Hanasato', '🍀', False),
    '106': ('Haruka_Kiritani', 'More_More_Jump', 'Haruka Kiritani', '🐧', False),
    '107': ('Airi_Momoi', 'More_More_Jump', 'Airi Momoi', '💖', False),
    '108': ('Shizuku_Hinomori', 'More_More_Jump', 'Shizuku Hinomori', '💧', False),
    '109': ('Kohane_Azusawa', 'Vivid_Bad_Squad', 'Kohane Azusawa', '🐹', False),
    '110': ('An_Shiraishi', 'Vivid_Bad_Squad', 'An Shiraishi', '🎧', False),
    '111': ('Akito_Shinonome', 'Vivid_Bad_Squad', 'Akito Shinonome', '🥞', False),
    '112': ('Toya_Aoyagi', 'Vivid_Bad_Squad', 'Toya Aoyagi', '☕', False),
    '113': ('Tsukasa_Tenma', 'Wonderlands_Showtime', 'Tsukasa Tenma', '🌟', False),
    '114': ('Emu_Otori', 'Wonderlands_Showtime', 'Emu Otori', '🍬', False),
    '115': ('Nene_Kusanagi', 'Wonderlands_Showtime', 'Nene Kusanagi', '🎮', False),
    '116': ('Rui_Kamishiro', 'Wonderlands_Showtime', 'Rui Kamishiro', '🎈', False),
    '117': ('Kanade_Yoisaki', 'Nightcord_25ji', 'Kanade Yoisaki', '🎼', False),
    '118': ('Mafuyu_Asahina', 'Nightcord_25ji', 'Mafuyu Asahina', '❄️', False),
    '119': ('Ena_Shinonome', 'Nightcord_25ji', 'Ena Shinonome', '🎨', False),
    '120': ('Mizuki_Akiyama', 'Nightcord_25ji', 'Mizuki Akiyama', '🎀', False),
    '121': ('Hatsune_Miku_Original', 'Virtual_Singer', 'Hatsune Miku (Original)', '🎵', True),
    '127': ('Hatsune_Miku_Leo_need', 'Leo_need', 'Hatsune Miku (Leo/need)', '🎸', True),
    '128': ('Hatsune_Miku_MMJ', 'More_More_Jump', 'Hatsune Miku (MMJ)', '🍀', True),
    '129': ('Hatsune_Miku_VBS', 'Vivid_Bad_Squad', 'Hatsune Miku (VBS)', '🎧', True),
    '130': ('Hatsune_Miku_WxS', 'Wonderlands_Showtime', 'Hatsune Miku (WxS)', '🎪', True),
    '131': ('Hatsune_Miku_25ji', 'Nightcord_25ji', 'Hatsune Miku (25-ji)', '🌙', True),
    '133': ('Kagamine_Rin_MMJ', 'More_More_Jump', 'Kagamine Rin (MMJ)', '🍊', True),
    '139': ('Kagamine_Len_VBS', 'Vivid_Bad_Squad', 'Kagamine Len (VBS)', '🍌', True),
    '142': ('Megurine_Luka_Leo_need', 'Leo_need', 'Megurine Luka (Leo/need)', '🐟', True),
    '149': ('MEIKO_VBS', 'Vivid_Bad_Squad', 'MEIKO (VBS)', '🍷', True),
    '155': ('KAITO_WxS', 'Wonderlands_Showtime', 'KAITO (WxS)', '🍨', True),
}

catalog_units = {}

print(f"Total MySEKAI models to process: {len(mysekai_models)}")

for idx, item in enumerate(mysekai_models):
    b_name = item["bundle_name"]
    char_id = b_name.split("_")[2]
    info = char_map.get(char_id, (f"char_{char_id}", "Others", f"Character {char_id}", "⭐", False))
    char_code, unit, display_name, icon, is_vs = info
    
    unit_dir_out = os.path.join("output", "3D_Assets", "MySEKAI", unit)
    unit_dir_web = os.path.join("web_viewer", "models", "MySEKAI", unit)
    os.makedirs(unit_dir_out, exist_ok=True)
    os.makedirs(unit_dir_web, exist_ok=True)
    
    out_glb_name = f"{char_code}.glb"
    out_file_out = os.path.join(unit_dir_out, out_glb_name)
    out_file_web = os.path.join(unit_dir_web, out_glb_name)
    
    print(f"[{idx+1}/{len(mysekai_models)}] Processing {display_name} ({unit})...")
    
    # Pull bundle from BlueStacks
    remote = f"/sdcard/Android/data/{item['file']}"
    temp_bundle = f"temp_{char_id}.bundle"
    res = subprocess.run([ADB, "pull", remote, temp_bundle], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    if not os.path.exists(temp_bundle) or os.path.getsize(temp_bundle) == 0:
        print(f"  Warning: Could not pull {remote}")
        continue
    
    with open(temp_bundle, "rb") as f:
        clean = deobfuscate(f.read())
    try:
        os.remove(temp_bundle)
    except:
        pass
    
    try:
        env = UnityPy.load(clean)
        raw_meshes = {}
        mesh_objs = {}
        textures = {}
        
        for obj in env.objects:
            if obj.type.name == "Mesh":
                data = obj.read()
                raw_meshes[data.m_Name] = data.export()
                mesh_objs[data.m_Name] = data
            elif obj.type.name == "Texture2D":
                data = obj.read()
                textures[data.m_Name] = data.image
        
        body_keys = [k for k in raw_meshes.keys() if "body" in k]
        face_keys = [k for k in raw_meshes.keys() if "face" in k]
        
        if not body_keys or not face_keys:
            print(f"  Warning: Missing body or face mesh for {char_code}")
            continue
        
        body_mesh = trimesh.load(io.StringIO(raw_meshes[body_keys[0]]), file_type="obj")
        face_mesh = trimesh.load(io.StringIO(raw_meshes[face_keys[0]]), file_type="obj")
        
        face_data = mesh_objs[face_keys[0]]
        total_tris = len(face_mesh.faces)
        
        if len(face_data.m_SubMeshes) > 1:
            sm0_count = face_data.m_SubMeshes[0].indexCount // 3
            eye_mesh = face_mesh.submesh([list(range(sm0_count))], append=True)
            mouth_mesh = face_mesh.submesh([list(range(sm0_count, total_tris))], append=True)
        else:
            eye_mesh = face_mesh
            mouth_mesh = None
        
        _ = body_mesh.vertex_normals
        _ = eye_mesh.vertex_normals
        if mouth_mesh is not None:
            _ = mouth_mesh.vertex_normals
        
        body_tex_candidates = [v for k, v in textures.items() if "body" in k and "mask" not in k]
        eye_tex_candidates = [v for k, v in textures.items() if "eye" in k and "mask" not in k]
        mouth_tex_candidates = [v for k, v in textures.items() if "mouth" in k and "mask" not in k]
        
        body_tex = body_tex_candidates[0] if body_tex_candidates else list(textures.values())[0]
        eye_tex = eye_tex_candidates[0] if eye_tex_candidates else body_tex
        mouth_tex = mouth_tex_candidates[0] if mouth_tex_candidates else eye_tex
        
        body_mesh.visual.material = trimesh.visual.material.PBRMaterial(name="mat_body", baseColorTexture=body_tex, roughnessFactor=0.9, metallicFactor=0.0, alphaMode="OPAQUE")
        eye_mesh.visual.material = trimesh.visual.material.PBRMaterial(name="mat_face_skin", baseColorTexture=eye_tex, roughnessFactor=0.9, metallicFactor=0.0, alphaMode="OPAQUE")
        if mouth_mesh is not None:
            mouth_mesh.visual.material = trimesh.visual.material.PBRMaterial(name="mat_mouth", baseColorTexture=mouth_tex, roughnessFactor=0.9, metallicFactor=0.0, alphaMode="OPAQUE")
        
        scene_dict = {
            "body": body_mesh,
            "face": eye_mesh
        }
        if mouth_mesh is not None:
            scene_dict["mouth"] = mouth_mesh
            
        scene = trimesh.Scene(scene_dict)
        
        glb_bytes = scene.export(file_type="glb")
        with open(out_file_out, "wb") as f: f.write(glb_bytes)
        with open(out_file_web, "wb") as f: f.write(glb_bytes)
        
        rel_path = f"models/MySEKAI/{unit}/{out_glb_name}".replace("\\", "/")
        
        total_verts = len(body_mesh.vertices) + len(eye_mesh.vertices)
        if mouth_mesh is not None:
            total_verts += len(mouth_mesh.vertices)
            
        if unit not in catalog_units:
            catalog_units[unit] = []
        catalog_units[unit].append({
            "id": char_id,
            "name": display_name,
            "code": char_code,
            "icon": icon,
            "is_vs": is_vs,
            "file": rel_path,
            "vertices": total_verts
        })
        
        print(f"  -> Successfully assembled {out_glb_name} ({len(glb_bytes):,} bytes)")
        
    except Exception as e:
        print(f"  Error processing {char_code}: {e}")

# Save JSON catalog for MySEKAI
catalog_path = os.path.join("web_viewer", "mysekai_catalog.json")
with open(catalog_path, "w", encoding="utf-8") as f:
    json.dump(catalog_units, f, indent=2)

total_models = sum(len(v) for v in catalog_units.values())
print(f"\nFinished! Extracted {total_models} MySEKAI models across {len(catalog_units)} units.")
