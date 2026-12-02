import os
import json
import struct
import io
from PIL import Image

MODELS_DIR = "web_viewer/models/MySEKAI"
OUT_BASE_WEB = "web_viewer/debug_tex/characters"
OUT_BASE_OUT = "output/MySEKAI_Expressions"

# Standard SEGA MySEKAI Expression mapping
EYE_MAP = {
    (0, 0): "Netral.png",
    (0, 1): "Marah.png",
    (0, 2): "Lembut.png",
    (0, 3): "Kaget.png",
    (1, 0): "Tidur.png",
    (1, 1): "Marah (Nutup mata).png",
    (1, 2): "Lega.png",
    (1, 3): "Senyum (Nutup mata).png",
    (5, 3): "Wink.png",
}

MOUTH_MAP = {
    (0, 0): "Diam.png",
    (0, 1): "Marah.png",
    (0, 2): "Mulut terbuka dikit.png",
    (0, 3): "Mulut terbuka lebar.png",
    (1, 0): "Senyum kecil.png",
    (1, 1): "Senyum lebar.png",
    (1, 2): "Senyum kecil (buka mulut).png",
    (1, 3): "Senyum lebar (buka mulut).png",
    (2, 0): "Cemberut kecil.png",
    (2, 1): "Cemberut lebar.png",
    (2, 2): "Marah (buka mulut).png",
    (2, 3): "Kaget.png",
}

def process_character(unit, char_name, glb_path):
    with open(glb_path, 'rb') as f:
        data = f.read()

    json_len = struct.unpack('<I', data[12:16])[0]
    gltf = json.loads(data[20:20+json_len].decode('utf-8'))
    bin_start = 20 + json_len + 8
    images = gltf.get('images', [])

    if len(images) < 3:
        print(f"Skipping {char_name}: insufficient images ({len(images)})")
        return

    # Image 1: Face (2048x2048)
    bv_face = gltf['bufferViews'][images[1]['bufferView']]
    face_raw = data[bin_start + bv_face['byteOffset'] : bin_start + bv_face['byteOffset'] + bv_face['byteLength']]
    img_face = Image.open(io.BytesIO(face_raw))

    # Image 2: Mouth (2048x1024)
    bv_mouth = gltf['bufferViews'][images[2]['bufferView']]
    mouth_raw = data[bin_start + bv_mouth['byteOffset'] : bin_start + bv_mouth['byteOffset'] + bv_mouth['byteLength']]
    img_mouth = Image.open(io.BytesIO(mouth_raw))

    # Save destinations (both in web_viewer and output)
    destinations = [
        os.path.join(OUT_BASE_WEB, unit, char_name),
        os.path.join(OUT_BASE_OUT, unit, char_name),
    ]

    for dest in destinations:
        eye_cells_dir = os.path.join(dest, "eye_cells_raw")
        eye_named_dir = os.path.join(dest, "Eye_Expressions")
        mouth_cells_dir = os.path.join(dest, "mouth_cells_raw")
        mouth_named_dir = os.path.join(dest, "Mouth_Shapes")

        os.makedirs(eye_cells_dir, exist_ok=True)
        os.makedirs(eye_named_dir, exist_ok=True)
        os.makedirs(mouth_cells_dir, exist_ok=True)
        os.makedirs(mouth_named_dir, exist_ok=True)

        # 1. Save Full Atlas Textures
        img_face.save(os.path.join(dest, "face_atlas.png"))
        img_mouth.save(os.path.join(dest, "mouth_atlas.png"))

        # 2. Slice Face (8 rows x 4 columns = 32 cells of 512x256)
        for r in range(8):
            for c in range(4):
                cell = img_face.crop((c * 512, r * 256, (c + 1) * 512, (r + 1) * 256))
                cell.save(os.path.join(eye_cells_dir, f"cell_r{r}_c{c}.png"))
                if (r, c) in EYE_MAP:
                    cell.save(os.path.join(eye_named_dir, EYE_MAP[(r, c)]))

        # 3. Slice Mouth (4 rows x 4 columns = 16 cells of 512x256)
        for r in range(4):
            for c in range(4):
                cell = img_mouth.crop((c * 512, r * 256, (c + 1) * 512, (r + 1) * 256))
                cell.save(os.path.join(mouth_cells_dir, f"cell_r{r}_c{c}.png"))
                if (r, c) in MOUTH_MAP:
                    cell.save(os.path.join(mouth_named_dir, MOUTH_MAP[(r, c)]))

    print(f"  [OK] {unit}/{char_name}: face (32 cells) & mouth (16 cells) extracted.")

def main():
    print("Starting full character face and mouth extraction...")
    total = 0
    for unit in sorted(os.listdir(MODELS_DIR)):
        unit_path = os.path.join(MODELS_DIR, unit)
        if not os.path.isdir(unit_path): continue
        print(f"\n=== UNIT: {unit} ===")
        for glb_name in sorted(os.listdir(unit_path)):
            if not glb_name.endswith('.glb'): continue
            char_name = glb_name[:-4]
            glb_path = os.path.join(unit_path, glb_name)
            process_character(unit, char_name, glb_path)
            total += 1

    print(f"\nSUCCESS: Extracted expressions for all {total} characters across all units!")

if __name__ == "__main__":
    main()
