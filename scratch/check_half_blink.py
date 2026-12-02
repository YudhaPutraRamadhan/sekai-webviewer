from PIL import Image
import numpy as np

for char in ["Mafuyu_Asahina", "Mizuki_Akiyama", "Hatsune_Miku_25ji"]:
    img = Image.open(f"scratch/{char}_r7_c0.png")
    # compare with Ena's r7_c0
    ena_img = Image.open("scratch/Ena_Shinonome_r7_c0.png")
    print(f"{char} r7_c0 size: {img.size}")
