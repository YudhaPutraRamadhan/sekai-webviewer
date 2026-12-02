import os
import json
from PIL import Image
import numpy as np

base_nightcord = 'web_viewer/debug_tex/characters/Nightcord_25ji'
results = {}

for char in sorted(os.listdir(base_nightcord)):
    char_dir = os.path.join(base_nightcord, char)
    if not os.path.isdir(char_dir): continue
    print(f'================ {char} ================')
    results[char] = {'eyes': {}, 'mouths': {}}

    # Face matching (8 rows x 4 cols, each 512x256)
    face_atlas = Image.open(os.path.join(char_dir, 'face_atlas.png'))
    eye_dir = os.path.join(char_dir, 'Eye_Expressions')
    print('  EYES:')
    for f in sorted(os.listdir(eye_dir)):
        im = Image.open(os.path.join(eye_dir, f))
        arr = np.array(im)
        matched = []
        for r in range(8):
            for c in range(4):
                cell = np.array(face_atlas.crop((c*512, r*256, (c+1)*512, (r+1)*256)))
                if np.array_equal(arr, cell):
                    matched.append((r, c))
        if matched:
            r, c = matched[0]
            # y offset = r * 0.125, x offset = c * 0.25
            print(f'    "{f}" -> Row {r}, Col {c} (x: {c*0.25:.2f}, y: {r*0.125:.3f})')
            results[char]['eyes'][f] = {'row': r, 'col': c, 'x': round(c * 0.25, 2), 'y': round(r * 0.125, 4)}
        else:
            print(f'    "{f}" -> NOT FOUND!')

    # Mouth matching (4 rows x 4 cols, each 512x256)
    mouth_atlas = Image.open(os.path.join(char_dir, 'mouth_atlas.png'))
    mouth_dir = os.path.join(char_dir, 'Mouth_Shapes')
    print('  MOUTH:')
    for f in sorted(os.listdir(mouth_dir)):
        im = Image.open(os.path.join(mouth_dir, f))
        arr = np.array(im)
        matched = []
        for r in range(4):
            for c in range(4):
                cell = np.array(mouth_atlas.crop((c*512, r*256, (c+1)*512, (r+1)*256)))
                if np.array_equal(arr, cell):
                    matched.append((r, c))
        if matched:
            r, c = matched[0]
            # y offset = r * 0.25, x offset = c * 0.25
            print(f'    "{f}" -> Row {r}, Col {c} (x: {c*0.25:.2f}, y: {r*0.25:.2f})')
            results[char]['mouths'][f] = {'row': r, 'col': c, 'x': round(c * 0.25, 2), 'y': round(r * 0.25, 2)}
        else:
            print(f'    "{f}" -> NOT FOUND!')

with open('scratch/nightcord_catalog.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print('\nWrote complete Nightcord expression map to scratch/nightcord_catalog.json')
