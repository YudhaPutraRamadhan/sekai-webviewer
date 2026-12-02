import json
from pathlib import Path
from PIL import Image
import numpy as np

mmj_dir = Path("web_viewer/debug_tex/characters/More_More_Jump")

# We want exact row and col:
# col c -> x = c * 0.25
# row r from top -> y = r * 0.125 (for eyes), y = r * 0.25 (for mouths)

results = {}

for char_dir in sorted(mmj_dir.iterdir()):
    if not char_dir.is_dir():
        continue
    char_name = char_dir.name
    results[char_name] = {"eyes": {}, "mouths": {}}
    
    face_path = char_dir / "face_atlas.png"
    mouth_path = char_dir / "mouth_atlas.png"
    
    face_img = Image.open(face_path).convert("RGBA")
    mouth_img = Image.open(mouth_path).convert("RGBA")
    
    # 1. Match Eyes
    eye_dir = char_dir / "Eye_Expressions"
    if eye_dir.exists():
        for eye_file in sorted(eye_dir.glob("*.png")):
            sample = Image.open(eye_file).convert("RGBA")
            sample_arr = np.array(sample)
            
            best_diff = float("inf")
            best_coord = None
            best_rc = None
            
            for r in range(8):
                for c in range(4):
                    y_top = r * 256
                    y_bot = (r + 1) * 256
                    x_l = c * 512
                    x_r = (c + 1) * 512
                    cell = face_img.crop((x_l, y_top, x_r, y_bot))
                    cell_arr = np.array(cell)
                    
                    diff = np.mean(np.abs(sample_arr.astype(float) - cell_arr.astype(float)))
                    if diff < best_diff:
                        best_diff = diff
                        # In GLTF flipY=false: row r from top is offset.y = r * 0.125
                        offset_y = r * 0.125
                        offset_x = c * 0.25
                        best_coord = (offset_x, offset_y)
                        best_rc = (r, c)
                        
            results[char_name]["eyes"][eye_file.name] = {
                "x": best_coord[0],
                "y": best_coord[1],
                "r": best_rc[0],
                "c": best_rc[1],
                "diff": best_diff
            }
            
    # 2. Match Mouths
    mouth_dir = char_dir / "Mouth_Shapes"
    if mouth_dir.exists():
        for mouth_file in sorted(mouth_dir.glob("*.png")):
            sample = Image.open(mouth_file).convert("RGBA")
            sample_arr = np.array(sample)
            
            best_diff = float("inf")
            best_coord = None
            best_rc = None
            
            for r in range(4):
                for c in range(4):
                    y_top = r * 256
                    y_bot = (r + 1) * 256
                    x_l = c * 512
                    x_r = (c + 1) * 512
                    cell = mouth_img.crop((x_l, y_top, x_r, y_bot))
                    cell_arr = np.array(cell)
                    
                    diff = np.mean(np.abs(sample_arr.astype(float) - cell_arr.astype(float)))
                    if diff < best_diff:
                        best_diff = diff
                        offset_y = r * 0.25
                        offset_x = c * 0.25
                        best_coord = (offset_x, offset_y)
                        best_rc = (r, c)
                        
            results[char_name]["mouths"][mouth_file.name] = {
                "x": best_coord[0],
                "y": best_coord[1],
                "r": best_rc[0],
                "c": best_rc[1],
                "diff": best_diff
            }

with open("scratch/mmj_match_correct_y.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("Saved scratch/mmj_match_correct_y.json!")
