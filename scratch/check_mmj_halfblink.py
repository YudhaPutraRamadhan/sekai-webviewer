from PIL import Image

# Let's inspect rows 0 to 7 of Minori face atlas
img = Image.open("web_viewer/debug_tex/characters/More_More_Jump/Minori_Hanasato/face_atlas.png")
# Look at Minori's eye contact sheet:
# In minori_contact_sheet_eyes.png:
# R0: Netral (C0), Marah (C1), Lembut (C2), Kaget (C3)
# R1: Tidur (C0), Marah tutup (C1), Lega (C2), Senyum tutup (C3)
# R2: Gaze down/away?
# R7: look down?
# Let's check which cell is half-blink
print("Checking Minori cells...")
