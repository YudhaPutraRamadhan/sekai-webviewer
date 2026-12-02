import struct, json

with open(r"d:\Project Gabut\Data Mining\scratch\test_multi_export.glb", "rb") as f:
    magic, version, length = struct.unpack("<4sII", f.read(12))
    chunk_len, chunk_type = struct.unpack("<II", f.read(8))
    gltf_json = json.loads(f.read(chunk_len))

anims = gltf_json.get('animations', [])
print(f"Total animations in GLB: {len(anims)}")
for a in anims:
    print(f" - Animation name: {a.get('name')}")
