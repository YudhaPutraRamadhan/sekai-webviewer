from PIL import Image
import numpy as np

chars = ["Ena_Shinonome", "Kanade_Yoisaki", "Mafuyu_Asahina", "Mizuki_Akiyama", "Hatsune_Miku_25ji"]

for char in chars:
    img = Image.open(f"scratch/{char}_r7_c0.png")
    arr = np.array(img)
    print(f"{char} r7_c0 shape: {arr.shape}, min={arr.min()}, max={arr.max()}, mean={arr.mean():.1f}")
