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

OUT_DIR = r"output/2D_Assets/Stamps"
os.makedirs(OUT_DIR, exist_ok=True)

print("Starting stamp extraction...")
count = 0

for sid in range(1, 1000):
    bname = f"stamp/stamp{sid:04d}"
    h = hashlib.md5(bname.encode()).hexdigest()
    if h in files_map:
        remote = files_map[h]
        temp_file = f"temp_stamp_{sid}"
        subprocess.run([ADB, 'pull', remote, temp_file], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(temp_file):
            try:
                with open(temp_file, 'rb') as fp:
                    clean = deobfuscate(fp.read())
                env = UnityPy.load(clean)
                for obj in env.objects:
                    if obj.type.name in ('Texture2D', 'Sprite'):
                        data = obj.read()
                        save_name = f"stamp_{sid:04d}.png"
                        data.image.save(os.path.join(OUT_DIR, save_name))
                        count += 1
                        break
            except Exception:
                pass
            finally:
                if os.path.exists(temp_file):
                    os.remove(temp_file)

print(f"Finished: {count} stamps extracted into {OUT_DIR}")
