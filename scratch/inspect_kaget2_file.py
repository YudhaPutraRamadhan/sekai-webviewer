import shutil
from pathlib import Path

src = Path("web_viewer/debug_tex/characters/More_More_Jump/Minori_Hanasato/Eye_Expressions/Kaget2.png")
dst = Path("scratch/inspect_kaget2_file.png")
shutil.copyfile(src, dst)
print("Copied Kaget2.png to scratch")
