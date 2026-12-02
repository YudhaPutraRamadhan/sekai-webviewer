import subprocess
import os
import UnityPy

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))): payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

remote = '/sdcard/Android/data/com.sega.pjsekai/files/data/efa8/5c7c1f558c501073e9696057d047e933'
local = 'temp_ena_mysekai.bundle'

print("Pulling Ena MySEKAI bundle...")
subprocess.run([ADB, 'pull', remote, local], stdout=subprocess.DEVNULL)

with open(local, 'rb') as f:
    clean = deobfuscate(f.read())

env = UnityPy.load(clean)
print("\n=== Objects in mdl_sd_119_001 ===")
for obj in env.objects:
    try:
        data = obj.read()
        name = getattr(data, 'm_Name', getattr(data, 'name', ''))
        print(f"  Type: {obj.type.name:<25} Name: {name}")
        if obj.type.name == 'Texture2D':
            print(f"    Texture size: {data.image.size}")
        elif obj.type.name == 'Mesh':
            print(f"    Vertices: {len(data.vertices)}, Submeshes: {len(data.submeshes)}")
    except Exception as e:
        print(f"  Type: {obj.type.name:<25} Error: {e}")
