from PIL import Image

chars = ["Ena_Shinonome", "Kanade_Yoisaki", "Mafuyu_Asahina", "Mizuki_Akiyama", "Hatsune_Miku_25ji"]

for char in chars:
    path = f"web_viewer/debug_tex/characters/Nightcord_25ji/{char}/face_atlas.png"
    img = Image.open(path)
    # y=0.875, x=0.0 -> row 7, col 0
    # top row:
    crop = img.crop((0, 0, 512, 256))
    crop.save(f"scratch/{char}_r7_c0.png")

print("Saved r7_c0 for all 5 characters")
