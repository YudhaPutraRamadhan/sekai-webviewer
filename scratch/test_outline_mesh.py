import struct
import json

path = 'web_viewer/models/MySEKAI/Nightcord_25ji/Kanade_Yoisaki.glb'
with open(path, 'rb') as f:
    f.read(12)
    chunk_len, _ = struct.unpack('<II', f.read(8))
    gltf = json.loads(f.read(chunk_len).decode('utf-8'))

for i, m in enumerate(gltf.get('meshes', [])):
    print(f"Mesh {i}: {m.get('name')} primitives={len(m.get('primitives', []))}")
for i, n in enumerate(gltf.get('nodes', [])):
    print(f"Node {i}: {n.get('name')} mesh_idx={n.get('mesh')}")
