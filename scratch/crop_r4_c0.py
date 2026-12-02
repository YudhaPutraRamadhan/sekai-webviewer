from PIL import Image

for char in ["Minori_Hanasato", "Haruka_Kiritani", "Airi_Momoi", "Shizuku_Hinomori", "Hatsune_Miku_MMJ", "Kagamine_Rin_MMJ"]:
    img = Image.open(f"web_viewer/debug_tex/characters/More_More_Jump/{char}/face_atlas.png")
    # R4 C0:
    crop = img.crop((0, 4*256, 512, 5*256))
    crop.save(f"scratch/{char}_r4_c0.png")
print("Saved R4 C0 for all MMJ characters")
