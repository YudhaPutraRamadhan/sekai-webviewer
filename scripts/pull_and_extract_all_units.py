import os
import subprocess
import UnityPy

STAGING_DIR = "temp_staging"
OUTPUT_BASE = r"output/all_units_3d"
ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"

os.makedirs(STAGING_DIR, exist_ok=True)
os.makedirs(OUTPUT_BASE, exist_ok=True)

# Character ID mapping to Unit & Name
CHAR_INFO = {
    '01': ('Leo_need', 'Ichika_Hoshino'),
    '02': ('Leo_need', 'Saki_Tenma'),
    '03': ('Leo_need', 'Honami_Mochizuki'),
    '04': ('Leo_need', 'Shiho_Hinomori'),
    
    '05': ('More_More_Jump', 'Minori_Hanasato'),
    '06': ('More_More_Jump', 'Haruka_Kiritani'),
    '07': ('More_More_Jump', 'Airi_Momoi'),
    '08': ('More_More_Jump', 'Shizuku_Hinomori'),
    
    '09': ('Vivid_Bad_Squad', 'Kohane_Azusawa'),
    '10': ('Vivid_Bad_Squad', 'An_Shiraishi'),
    '11': ('Vivid_Bad_Squad', 'Akito_Shinonome'),
    '12': ('Vivid_Bad_Squad', 'Toya_Aoyagi'),
    
    '13': ('Wonderlands_Showtime', 'Tsukasa_Tenma'),
    '14': ('Wonderlands_Showtime', 'Emu_Otori'),
    '15': ('Wonderlands_Showtime', 'Nene_Kusanagi'),
    '16': ('Wonderlands_Showtime', 'Rui_Kamishiro'),
    
    '17': ('Nightcord_25ji', 'Kanade_Yoisaki'),
    '18': ('Nightcord_25ji', 'Mafuyu_Asahina'),
    '19': ('Nightcord_25ji', 'Ena_Shinonome'),
    '20': ('Nightcord_25ji', 'Mizuki_Akiyama'),
    
    '21': ('Virtual_Singer', 'Hatsune_Miku'),
    '22': ('Virtual_Singer', 'Kagamine_Rin'),
    '23': ('Virtual_Singer', 'Kagamine_Len'),
    '24': ('Virtual_Singer', 'Megurine_Luka'),
    '25': ('Virtual_Singer', 'MEIKO'),
    '26': ('Virtual_Singer', 'KAITO'),
}

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    xor_len = min(128, len(payload))
    for i in range(xor_len): payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

# Query recent files
print("[*] Mencari file yang baru diunduh di BlueStacks...")
cmd = [ADB, 'shell', 'find', '/sdcard/Android/data/com.sega.pjsekai/files/data/', '-type', 'f', '-mmin', '-45']
res = subprocess.run(cmd, capture_output=True, text=True)
files = [line.strip() for line in res.stdout.splitlines() if line.strip() and not line.endswith('AssetBundleInfo')]

print(f"[*] Ditemukan {len(files)} file baru di BlueStacks. Memulai download & ekstraksi...\n")

total_meshes = 0
total_textures = 0
processed_bundles = []

for f in files:
    fname = os.path.basename(f)
    local_path = os.path.join(STAGING_DIR, fname)
    if not os.path.exists(local_path):
        subprocess.run([ADB, 'pull', f, local_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    try:
        with open(local_path, 'rb') as fp:
            raw = fp.read()
        env = UnityPy.load(deobfuscate(raw))
        
        bname = None
        for obj in env.objects:
            if obj.type.name == 'AssetBundle':
                bname = obj.read().m_AssetBundleName
                break
                
        if not bname:
            continue
            
        parts = bname.split('/')
        target_folder = None
        
        # Route to clean folder
        if 'face' in bname:
            # e.g. live_pv/model/characterv2/face/01/0001
            # or live_pv/model/character/face/01/0001
            for p in parts:
                if p in CHAR_INFO:
                    unit, name = CHAR_INFO[p]
                    var_id = parts[-1]
                    target_folder = os.path.join(OUTPUT_BASE, unit, name, f"Face_Hair_{var_id}")
                    break
            if not target_folder:
                target_folder = os.path.join(OUTPUT_BASE, "Face_Other", parts[-1])
                
        elif 'body' in bname:
            # e.g. live_pv/model/characterv2/body/99/0816/ladies_m
            # or live_pv/model/characterv2/body/01/...
            costume_id = parts[-2] if len(parts) >= 2 else 'costume'
            size_type = parts[-1]
            target_folder = os.path.join(OUTPUT_BASE, "Costumes_Body", f"Costume_{costume_id}_{size_type}")
            
        elif 'head_optional' in bname:
            cid = parts[-2][:2] if len(parts) >= 2 else '00'
            unit, name = CHAR_INFO.get(cid, ("Accessories_Head", f"Char_{cid}"))
            acc_id = parts[-1]
            target_folder = os.path.join(OUTPUT_BASE, unit, name, f"Accessory_{acc_id}")
            
        else:
            target_folder = os.path.join(OUTPUT_BASE, "Miscellaneous", "_".join(parts[2:]))
            
        os.makedirs(target_folder, exist_ok=True)
        
        m_list = []
        t_list = []
        
        for obj in env.objects:
            if obj.type.name == 'Mesh':
                m = obj.read()
                m_name = getattr(m, 'm_Name', f'mesh_{obj.path_id}')
                out_m = os.path.join(target_folder, f"{m_name}.obj")
                with open(out_m, 'w', encoding='utf-8') as mf:
                    mf.write(m.export())
                m_list.append(f"{m_name}.obj")
                total_meshes += 1
            elif obj.type.name == 'Texture2D':
                tex = obj.read()
                t_name = getattr(tex, 'm_Name', f'tex_{obj.path_id}')
                out_t = os.path.join(target_folder, f"{t_name}.png")
                tex.image.save(out_t)
                t_list.append(f"{t_name}.png")
                total_textures += 1
                
        if m_list or t_list:
            print(f"[+] {bname} -> {target_folder} ({len(m_list)} Meshes, {len(t_list)} Tekstur)")
            processed_bundles.append(bname)
            
    except Exception as e:
        print(f"[!] Gagal proses {fname}: {e}")

print("\n" + "=" * 60)
print(f"   EKSTRAKSI SELURUH UNIT SELESAI!")
print("=" * 60)
print(f"Total Bundle 3D Diekstrak : {len(processed_bundles)}")
print(f"Total File .obj (Mesh)    : {total_meshes}")
print(f"Total File .png (Tekstur) : {total_textures}")
print(f"Lokasi Output             : {os.path.abspath(OUTPUT_BASE)}")
print("=" * 60)
