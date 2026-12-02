import os
from PIL import Image, ImageChops

# The user moved files from ena_cells into subfolders!
# Let's crop all cells fresh from ena_face.png and ena_mouth.png to compare exactly.
face_full = Image.open('web_viewer/debug_tex/ena_face.png')
mouth_full = Image.open('web_viewer/debug_tex/ena_mouth.png')

eye_dir = 'web_viewer/debug_tex/ena_cells/Ena_Eye Expression'
for f in os.listdir(eye_dir):
    p = os.path.join(eye_dir, f)
    im = Image.open(p)
    match = None
    for r in range(8):
        for c in range(4):
            cell = face_full.crop((c * 512, r * 256, (c + 1) * 512, (r + 1) * 256))
            if ImageChops.difference(im, cell).getbbox() is None:
                match = f"Row {r}, Col {c} (offset: x={c*0.25:.2f}, y={-r*0.125:.3f})"
                break
        if match: break
    print(f'EYE:  "{f}" => {match}')

print("---")
mouth_dir = 'web_viewer/debug_tex/ena_cells/Ena_Mouth Shape'
for f in os.listdir(mouth_dir):
    p = os.path.join(mouth_dir, f)
    im = Image.open(p)
    match = None
    for r in range(4):
        for c in range(4):
            cell = mouth_full.crop((c * 512, r * 256, (c + 1) * 512, (r + 1) * 256))
            if ImageChops.difference(im, cell).getbbox() is None:
                match = f"Row {r}, Col {c} (offset: x={c*0.25:.2f}, y={-r*0.25:.2f})"
                break
        if match: break
    print(f'MOUTH: "{f}" => {match}')
