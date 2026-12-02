import os
import hashlib
import subprocess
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

BASE_OUT = r"output/2D_Assets/Cards/Nightcord_25ji"
os.makedirs(BASE_OUT, exist_ok=True)

NIGHTCORD = [
    (17, 'Kanade_Yoisaki'),
    (18, 'Mafuyu_Asahina'),
    (19, 'Ena_Shinonome'),
    (20, 'Mizuki_Akiyama')
]

print("==================================================")
print("   EXTRACTING NIGHTCORD AT 25:00 CARD ASSETS")
print("==================================================")

total_extracted = 0

for cid, cname in NIGHTCORD:
    char_folder = os.path.join(BASE_OUT, cname, "Cards")
    os.makedirs(char_folder, exist_ok=True)
    
    print(f"\n[*] Processing {cname} (ID: {cid:03d})...")
    
    for card_idx in range(1, 150):
        bname = f"character/member/res{cid:03d}_no{card_idx:03d}"
        h = hashlib.md5(bname.encode()).hexdigest()
        
        if h in files_map:
            remote = files_map[h]
            temp_local = "temp_card_dl"
            subprocess.run([ADB, 'pull', remote, temp_local], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            if os.path.exists(temp_local):
                try:
                    with open(temp_local, 'rb') as fp:
                        clean = deobfuscate(fp.read())
                    env = UnityPy.load(clean)
                    
                    for obj in env.objects:
                        if obj.type.name in ('Texture2D', 'Sprite'):
                            d = obj.read()
                            tname = getattr(d, 'm_Name', getattr(d, 'name', 'card'))
                            out_filename = f"card_{card_idx:03d}_{tname}.png"
                            out_filepath = os.path.join(char_folder, out_filename)
                            d.image.save(out_filepath)
                            total_extracted += 1
                            print(f"    [+] Saved: {out_filename} ({d.image.size[0]}x{d.image.size[1]})")
                except Exception as e:
                    print(f"    [-] Error parsing card {card_idx}: {e}")
                finally:
                    if os.path.exists(temp_local):
                        os.remove(temp_local)

print(f"\n==================================================")
print(f"SUCCESS: Total {total_extracted} Nightcord card illustrations extracted!")
print(f"Output directory: {BASE_OUT}")
print(f"==================================================")
