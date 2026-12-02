from PIL import Image
import json
from pathlib import Path
import struct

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

# Find face texture image in glb
for img_info in json_data.get('images', []):
    print("Image:", img_info.get('name'), img_info.get('mimeType'))
    bv = json_data['bufferViews'][img_info['bufferView']]
    offset = bv['byteOffset']
    length = bv['byteLength']
    img_bytes = bin_data[offset:offset+length]
    print(f"  size: {len(img_bytes)} bytes")
    # let's save to scratch
    with open(f"scratch/minori_{img_info.get('name', 'img')}.png", "wb") as img_f:
        img_f.write(img_bytes)

print("Saved GLB textures to scratch!")
