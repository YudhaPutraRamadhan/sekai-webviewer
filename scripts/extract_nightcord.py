import os
import UnityPy

output_base = r"output/nightcord_25ji"
os.makedirs(output_base, exist_ok=True)

CHAR_MAP = {
    '17': 'Kanade_Yoisaki',
    '18': 'Mafuyu_Asahina',
    '19': 'Ena_Shinonome',
    '20': 'Mizuki_Akiyama',
    '99': 'Shared_Costume'
}

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    xor_len = min(128, len(payload))
    for i in range(xor_len): payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

temp_dir = 'temp_nightcord'
files = [f for f in os.listdir(temp_dir) if os.path.isfile(os.path.join(temp_dir, f)) and not f.startswith('*')]

print(f"Extracting {len(files)} Nightcord bundles...")

total_meshes = 0
total_textures = 0

for fname in files:
    fpath = os.path.join(temp_dir, fname)
    with open(fpath, 'rb') as fp:
        raw = fp.read()
    
    try:
        env = UnityPy.load(deobfuscate(raw))
        bname = None
        for obj in env.objects:
            if obj.type.name == 'AssetBundle':
                bname = obj.read().m_AssetBundleName
                break
        
        if not bname:
            continue
            
        parts = bname.split('/')
        # classify folder
        if 'face' in bname and len(parts) >= 4:
            cid = parts[3]
            cname = CHAR_MAP.get(cid, f"Char_{cid}")
            variant = parts[4] if len(parts) > 4 else 'default'
            target_folder = os.path.join(output_base, cname, f"Face_Hair_{variant}")
        elif 'body' in bname and len(parts) >= 5:
            cid = parts[3]
            cname = CHAR_MAP.get(cid, f"Char_{cid}")
            costume_id = parts[4]
            size_name = parts[5] if len(parts) > 5 else 'body'
            target_folder = os.path.join(output_base, "Costumes_Body", f"Costume_{costume_id}_{size_name}")
        else:
            clean_name = "_".join(parts[2:])
            target_folder = os.path.join(output_base, "Miscellaneous", clean_name)
            
        os.makedirs(target_folder, exist_ok=True)
        
        exported_m = []
        exported_t = []
        
        for obj in env.objects:
            if obj.type.name == 'Mesh':
                m = obj.read()
                m_name = getattr(m, 'm_Name', f'mesh_{obj.path_id}')
                out_m = os.path.join(target_folder, f"{m_name}.obj")
                with open(out_m, 'w', encoding='utf-8') as mf:
                    mf.write(m.export())
                exported_m.append(f"{m_name}.obj")
                total_meshes += 1
            elif obj.type.name == 'Texture2D':
                tex = obj.read()
                t_name = getattr(tex, 'm_Name', f'tex_{obj.path_id}')
                out_t = os.path.join(target_folder, f"{t_name}.png")
                tex.image.save(out_t)
                exported_t.append(f"{t_name}.png")
                total_textures += 1
                
        print(f"[OK] {bname} -> {target_folder} ({len(exported_m)} Meshes, {len(exported_t)} Textures)")
    except Exception as e:
        print(f"[ERR] {fname}: {e}")

print("=" * 60)
print(f"Selesai! Total Mesh: {total_meshes}, Total Tekstur: {total_textures}")
print(f"Folder: {os.path.abspath(output_base)}")
