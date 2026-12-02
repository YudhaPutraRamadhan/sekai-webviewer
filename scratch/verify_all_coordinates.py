import os
from PIL import Image
import numpy as np

# Eyes
face = Image.open('web_viewer/debug_tex/ena_face.png')
eye_dir = 'web_viewer/debug_tex/ena_cells/Ena_Eye Expression'
print('--- EYE EXPRESSIONS ---')
for f in os.listdir(eye_dir):
    im = Image.open(os.path.join(eye_dir, f))
    arr = np.array(im)
    for r in range(8):
        for c in range(4):
            cell = face.crop((c*512, r*256, (c+1)*512, (r+1)*256))
            if np.array_equal(arr, np.array(cell)):
                # x step = 0.25, y step = 0.125
                print(f'{f:30s} -> Row {r}, Col {c} | x: {c*0.25:.2f}, y: {r*0.125:.3f}')

# Mouth
mouth = Image.open('web_viewer/debug_tex/ena_mouth.png')
mouth_dir = 'web_viewer/debug_tex/ena_cells/Ena_Mouth Shape'
print('\n--- MOUTH SHAPES ---')
for f in os.listdir(mouth_dir):
    im = Image.open(os.path.join(mouth_dir, f))
    arr = np.array(im)
    for r in range(4):
        for c in range(4):
            cell = mouth.crop((c*512, r*256, (c+1)*512, (r+1)*256))
            if np.array_equal(arr, np.array(cell)):
                # x step = 0.25, y step = 0.25
                print(f'{f:30s} -> Row {r}, Col {c} | x: {c*0.25:.2f}, y: {r*0.25:.2f}')
