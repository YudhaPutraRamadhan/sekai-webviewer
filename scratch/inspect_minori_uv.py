import json
from pathlib import Path
import struct

# Read GLB and parse vertex UVs for 'face' mesh
glb_path = Path("web_viewer/models/MySEKAI/More_More_Jump/Minori_Hanasato.glb")

with open(glb_path, "rb") as f:
    magic = f.read(4)
    version = int.from_bytes(f.read(4), 'little')
    length = int.from_bytes(f.read(4), 'little')
    chunk_len = int.from_bytes(f.read(4), 'little')
    chunk_type = f.read(4)
    json_data = json.loads(f.read(chunk_len).decode('utf-8'))
    
    bin_len = int.from_bytes(f.read(4), 'little')
    bin_type = f.read(4)
    bin_data = f.read(bin_len)

# Find face mesh primitive
for mesh in json_data['meshes']:
    if mesh.get('name') == 'face':
        print("Found face mesh:", mesh)
        prim = mesh['primitives'][0]
        texcoord_idx = prim['attributes']['TEXCOORD_0']
        accessor = json_data['accessors'][texcoord_idx]
        bufferview = json_data['bufferViews'][accessor['bufferView']]
        offset = bufferview.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        count = accessor['count']
        
        # Read uvs
        uvs = []
        for i in range(min(count, 50)):
            u, v = struct.unpack_from('<ff', bin_data, offset + i * 8)
            uvs.append((u, v))
            
        min_u = min(u for u, v in uvs)
        max_u = max(u for u, v in uvs)
        min_v = min(v for u, v in uvs)
        max_v = max(v for u, v in uvs)
        print(f"Face mesh UV bounds: u in [{min_u:.4f}, {max_u:.4f}], v in [{min_v:.4f}, {max_v:.4f}]")
        print("Sample UVs:", uvs[:5])
