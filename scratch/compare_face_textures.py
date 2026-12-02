from PIL import Image
import numpy as np

t1 = Image.open("scratch/minori_tex_1.png").convert("RGBA")
atlas = Image.open("web_viewer/debug_tex/characters/More_More_Jump/Minori_Hanasato/face_atlas.png").convert("RGBA")

arr1 = np.array(t1)
arr_atlas = np.array(atlas)

diff_direct = np.mean(np.abs(arr1.astype(float) - arr_atlas.astype(float)))
diff_flipped = np.mean(np.abs(arr1.astype(float) - np.flipud(arr_atlas).astype(float)))

print(f"Direct difference: {diff_direct:.4f}")
print(f"Flipped difference: {diff_flipped:.4f}")
