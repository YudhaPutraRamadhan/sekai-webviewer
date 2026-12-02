from pathlib import Path
import json

# Check the GLB files
models_dir = Path("web_viewer/models/MySEKAI/Nightcord_25ji")
for glb in models_dir.glob("*.glb"):
    print("Checking GLB:", glb.name)
    # read glb json chunk
    with open(glb, "rb") as f:
        magic = f.read(4)
        if magic == b'glTF':
            version = int.from_bytes(f.read(4), 'little')
            length = int.from_bytes(f.read(4), 'little')
            chunk_length = int.from_bytes(f.read(4), 'little')
            chunk_type = f.read(4)
            if chunk_type == b'JSON':
                json_data = json.loads(f.read(chunk_length).decode('utf-8'))
                meshes = [m.get('name', '') for m in json_data.get('meshes', [])]
                materials = [m.get('name', '') for m in json_data.get('materials', [])]
                print(f"  Meshes: {meshes}")
                print(f"  Materials: {materials}")
