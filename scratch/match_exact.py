import os
from PIL import Image
import numpy as np

face_full = Image.open('web_viewer/debug_tex/ena_face.png')
eye_dir = 'web_viewer/debug_tex/ena_cells/Ena_Eye Expression'

for fname in os.listdir(eye_dir):
    im = Image.open(os.path.join(eye_dir, fname))
    arr_im = np.array(im)
    found = False
    for r in range(8):
        for c in range(4):
            cell = face_full.crop((c * 512, r * 256, (c + 1) * 512, (r + 1) * 256))
            arr_cell = np.array(cell)
            if np.array_equal(arr_im, arr_cell):
                print(f'EYE:  "{fname}" == Row {r}, Col {c}')
                found = True
                break
        if found: break
    if not found:
        print(f'EYE:  "{fname}" == NOT FOUND')

print("---")
mouth_full = Image.open('web_viewer/debug_tex/ena_mouth.png')
mouth_dir = 'web_viewer/debug_tex/ena_cells/Ena_Mouth Shape'
for fname in os.listdir(mouth_dir):
    im = Image.open(os.path.join(mouth_dir, fname))
    arr_im = np.array(im)
    found = False
    for r in range(4):
        for c in range(4):
            cell = mouth_full.crop((c * 512, r * 256, (c + 1) * 512, (r + 1) * 256))
            arr_cell = np.array(cell)
            if np.array_equal(arr_im, arr_cell):
                print(f'MOUTH: "{fname}" == Row {r}, Col {c}')
                found = True
                break
        if found: break
    if not found:
        print(f'MOUTH: "{fname}" == NOT FOUND')
