import os
import hashlib
import subprocess
import time
import UnityPy

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    xor_len = min(128, len(payload))
    for i in range(xor_len): payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

with open('files_list.txt', 'r', encoding='utf-8') as f:
    files_map = {line.strip().split('/')[-1]: line.strip() for line in f if line.strip()}

BASE_OUT = r"output/2D_Assets/Cards"
os.makedirs(BASE_OUT, exist_ok=True)

UNITS = {
    'Leo_need': [
        (1, 'Ichika_Hoshino'),
        (2, 'Saki_Tenma'),
        (3, 'Honami_Mochizuki'),
        (4, 'Shiho_Hinomori')
    ],
    'More_More_Jump': [
        (5, 'Minori_Hanasato'),
        (6, 'Haruka_Kiritani'),
        (7, 'Airi_Momoi'),
        (8, 'Shizuku_Hinomori')
    ],
    'Vivid_Bad_Squad': [
        (9, 'Kohane_Azusawa'),
        (10, 'An_Shiraishi'),
        (11, 'Akito_Shinonome'),
        (12, 'Toya_Aoyagi')
    ],
    'Wonderlands_Showtime': [
        (13, 'Tsukasa_Tenma'),
        (14, 'Emu_Otori'),
        (15, 'Nene_Kusanagi'),
        (16, 'Rui_Kamishiro')
    ],
    'Virtual_Singer': [
        (21, 'Hatsune_Miku'),
        (22, 'Kagamine_Rin'),
        (23, 'Kagamine_Len'),
        (24, 'Megurine_Luka'),
        (25, 'MEIKO'),
        (26, 'KAITO')
    ]
}

print("==================================================")
print("   PROJECT SEKAI: ALL UNITS CARD EXTRACTION")
print("==================================================")

t_start = time.time()
grand_total = 0

for unit_name, chars in UNITS.items():
    print(f"\n>>> Processing Unit: [{unit_name}] <<<")
    unit_count = 0
    
    for idx_c, (cid, cname) in enumerate(chars, 1):
        char_dir = os.path.join(BASE_OUT, unit_name, cname, "Cards")
        os.makedirs(char_dir, exist_ok=True)
        print(f"  ({idx_c}/{len(chars)}) {cname} (ID: {cid:02d})...", end="", flush=True)
        
        char_cards = 0
        for card_idx in range(1, 150):
            bname = f"character/member/res{cid:03d}_no{card_idx:03d}"
            h = hashlib.md5(bname.encode()).hexdigest()
            
            if h in files_map:
                remote = files_map[h]
                temp_dl = "temp_card_unit_dl"
                
                # Check if card already exists on disk
                # (e.g. card_001_card_normal.png)
                test_exist = os.path.join(char_dir, f"card_{card_idx:03d}_card_normal.png")
                if os.path.exists(test_exist):
                    char_cards += 1
                    continue
                
                subprocess.run([ADB, 'pull', remote, temp_dl], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if os.path.exists(temp_dl):
                    try:
                        with open(temp_dl, 'rb') as fp:
                            raw = fp.read()
                        clean = deobfuscate(raw)
                        env = UnityPy.load(clean)
                        for obj in env.objects:
                            if obj.type.name in ('Texture2D', 'Sprite'):
                                d = obj.read()
                                tname = getattr(d, 'm_Name', getattr(d, 'name', 'card'))
                                out_fn = f"card_{card_idx:03d}_{tname}.png"
                                d.image.save(os.path.join(char_dir, out_fn))
                                char_cards += 1
                    except Exception:
                        pass
                    finally:
                        if os.path.exists(temp_dl):
                            os.remove(temp_dl)
                            
        print(f" Done! Extracted {char_cards} illustrations.")
        unit_count += char_cards
        grand_total += char_cards
        
    print(f"--> Finished [{unit_name}]: {unit_count} illustrations saved.")

t_end = time.time()
print("\n==================================================")
print(f"ALL EXTRACTIONS COMPLETE in {t_end - t_start:.1f}s!")
print(f"Grand Total: {grand_total} card illustrations across all units!")
print("==================================================")
