import numpy as np
from PIL import Image
from pathlib import Path
import json

base = Path('web_viewer/debug_tex/characters')
units = ['Leo_need', 'Wonderlands_Showtime', 'Virtual_Singer']

matched_results = {}

for u in units:
    u_dir = base / u
    for char_dir in sorted(u_dir.iterdir()):
        if not char_dir.is_dir(): continue
        char_name = char_dir.name
        
        face_path = char_dir / 'face_atlas.png'
        mouth_path = char_dir / 'mouth_atlas.png'
        if not face_path.exists() or not mouth_path.exists(): continue
        
        face_img = np.array(Image.open(face_path).convert('RGBA'))
        mouth_img = np.array(Image.open(mouth_path).convert('RGBA'))
        
        char_data = {'unit': u, 'eyes': {}, 'mouths': {}}
        
        # Eyes
        eyes_dir = char_dir / 'Eye_Expressions'
        if eyes_dir.exists():
            for f in sorted(eyes_dir.glob('*.png')):
                cell = np.array(Image.open(f).convert('RGBA'))
                best_diff = float('inf')
                best_cell = None
                for r in range(8):
                    for c in range(4):
                        slice_img = face_img[r*256:(r+1)*256, c*512:(c+1)*512]
                        diff = np.sum(np.abs(slice_img.astype(float) - cell.astype(float)))
                        if diff < best_diff:
                            best_diff = diff
                            best_cell = (r, c)
                r, c = best_cell
                char_data['eyes'][f.stem] = {
                    'r': r, 'c': c, 'diff': int(best_diff),
                    'x': round(c * 0.25, 2), 'y': round(r * 0.125, 3)
                }
                
        # Mouths
        mouths_dir = char_dir / 'Mouth_Shapes'
        if mouths_dir.exists():
            for f in sorted(mouths_dir.glob('*.png')):
                clean_stem = f.stem.replace('\x7f', '').strip()
                cell = np.array(Image.open(f).convert('RGBA'))
                best_diff = float('inf')
                best_cell = None
                for r in range(4):
                    for c in range(4):
                        slice_img = mouth_img[r*256:(r+1)*256, c*512:(c+1)*512]
                        diff = np.sum(np.abs(slice_img.astype(float) - cell.astype(float)))
                        if diff < best_diff:
                            best_diff = diff
                            best_cell = (r, c)
                r, c = best_cell
                char_data['mouths'][clean_stem] = {
                    'r': r, 'c': c, 'diff': int(best_diff),
                    'x': round(c * 0.25, 2), 'y': round(r * 0.25, 2)
                }
                
        matched_results[char_name] = char_data
        eye_diffs = [v['diff'] for v in char_data['eyes'].values()] or [0]
        mouth_diffs = [v['diff'] for v in char_data['mouths'].values()] or [0]
        print(f"{char_name:<25}: {len(char_data['eyes']):2d} eyes (max_diff={max(eye_diffs)}), {len(char_data['mouths']):2d} mouths (max_diff={max(mouth_diffs)})")

with open('scratch/matched_ln_wxs.json', 'w', encoding='utf-8') as out:
    json.dump(matched_results, out, indent=2, ensure_ascii=False)
print("Saved to scratch/matched_ln_wxs.json successfully!")
