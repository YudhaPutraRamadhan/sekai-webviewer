from PIL import Image
import numpy as np
from pathlib import Path
import json

mmj_dir = Path("web_viewer/debug_tex/characters/More_More_Jump")

# We want to match every file in Eye_Expressions against face_atlas.png
# and every file in Mouth_Shapes against mouth_atlas.png.
# In 2048x2048 face_atlas: 8 rows (each 256 tall) x 4 cols (each 512 wide)
# WebGL UV: col c -> x = c * 0.25 (c=0, 1, 2, 3)
# WebGL UV: row r from bottom -> y = (7 - r_img) * 0.125
# In 2048x1024 mouth_atlas: 4 rows (each 256 tall) x 4 cols (each 512 wide)
# WebGL UV: col c -> x = c * 0.25
# WebGL UV: row r from bottom -> y = (3 - r_img) * 0.25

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
                        webgl_y = (7 - r) * 0.125
                        webgl_x = c * 0.25
                        best_coord = (webgl_x, webgl_y)
                        best_rc = (r, c)
                        
            print(f"[{char_name}] Eye '{eye_file.name}' -> R{best_rc[0]} C{best_rc[1]} UV(x={best_coord[0]}, y={best_coord[1]}) diff={best_diff:.4f}")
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
                        webgl_y = (3 - r) * 0.25
                        webgl_x = c * 0.25
                        best_coord = (webgl_x, webgl_y)
                        best_rc = (r, c)
                        
            print(f"[{char_name}] Mouth '{mouth_file.name}' -> R{best_rc[0]} C{best_rc[1]} UV(x={best_coord[0]}, y={best_coord[1]}) diff={best_diff:.4f}")
            results[char_name]["mouths"][mouth_file.name] = {
                "x": best_coord[0],
                "y": best_coord[1],
                "r": best_rc[0],
                "c": best_rc[1],
                "diff": best_diff
            }

with open("scratch/mmj_match_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("\nDone matching all MMJ expressions!")
