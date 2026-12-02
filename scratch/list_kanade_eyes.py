import os
from pathlib import Path

kanade_eyes = Path("web_viewer/debug_tex/characters/Nightcord_25ji/Kanade_Yoisaki/Eye_Expressions")
for f in kanade_eyes.iterdir():
    print(f.name)
