from PIL import Image
import json
from pathlib import Path

glb_path = Path("web_viewer/models/MySEKAI/More_More_Jump/Minori_Hanasato.glb")
with open(glb_path, "rb") as f:
    f.read(12)
    chunk_len = int.from_bytes(f.read(4), 'little')
    f.read(4)
    json_data = json.loads(f.read(chunk_len).decode('utf-8'))
    bin_len = int.from_bytes(f.read(4), 'little')
    f.read(4)
    bin_data = f.read(bin_len)

for idx, img_info in enumerate(json_data.get('images', [])):
    bv = json_data['bufferViews'][img_info['bufferView']]
    offset = bv.get('byteOffset', 0)
    length = bv['byteLength']
    img_bytes = bin_data[offset:offset+length]
    with open(f"scratch/minori_tex_{idx}.png", "wb") as img_f:
        img_f.write(img_bytes)
    im = Image.open(f"scratch/minori_tex_{idx}.png")
    print(f"Texture {idx}: size={im.size}")

# Check materials:
for mat in json_data.get('materials', []):
    print("Material:", mat.get('name'), mat.get('pbrMetallicRoughness', {}).get('baseColorTexture'))
