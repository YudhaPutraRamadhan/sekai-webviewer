from PIL import Image
import numpy as np

chars = ["Ena_Shinonome", "Kanade_Yoisaki", "Mafuyu_Asahina", "Mizuki_Akiyama", "Hatsune_Miku_25ji"]

for char in chars:
    path = f"web_viewer/debug_tex/characters/Nightcord_25ji/{char}/face_atlas.png"
    img = Image.open(path)
    active_cells = []
    for r in range(8):
        for c in range(4):
            y_top = 2048 - (r + 1) * 256
            y_bot = 2048 - r * 256
            x_l = c * 512
            x_r = (c + 1) * 512
            crop = img.crop((x_l, y_top, x_r, y_bot))
            arr = np.array(crop)
            std = np.std(arr[:, :, :3])
            if std > 5:
                active_cells.append((r, c, f"x={c*0.25}, y={r*0.125}"))
    print(f"{char}: {len(active_cells)} active cells: {active_cells}")
