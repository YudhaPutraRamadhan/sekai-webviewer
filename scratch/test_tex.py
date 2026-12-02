import json, subprocess, UnityPy

with open('mesh_bundles_manifest.json', 'r', encoding='utf-8') as f:
    manifest = json.load(f)

item = [d for d in manifest if 'mysekai/character' in d.get('bundle_name', '') and '117' in d.get('bundle_name', '')][0]
print("Bundle name:", item['bundle_name'])

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
XOR_MASK = b"\xff\xff\xff\xff\xff\x00\x00\x00"

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    mask_len = len(XOR_MASK)
    for i in range(len(payload)):
        payload[i] ^= XOR_MASK[i % mask_len]
    return bytes(payload)

remote = f"/sdcard/Android/data/{item['file']}"
proc = subprocess.run([ADB, "exec-out", f"cat '{remote}'"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
env = UnityPy.load(deobfuscate(proc.stdout))
for obj in env.objects:
    if obj.type.name == "Texture2D":
        d = obj.read()
        print("Texture:", d.m_Name, d.image.size)
