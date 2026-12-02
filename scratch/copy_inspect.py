import shutil
from pathlib import Path

src = Path(r"C:\Users\Windows\.gemini\antigravity\brain\65d73eec-b371-46e4-a47b-67c17e6bb082\browser_sandbox\screenshots\step_948_shot_3_minori_face_kaget2.png")
dst = Path(r"C:\Users\Windows\.gemini\antigravity\brain\4d78c374-c8f9-46a6-bd2a-617162dd1a0a\minori_face_kaget2_inspect.png")

if src.exists():
    shutil.copyfile(src, dst)
    print("Copied step_948_shot_3")
else:
    print("Not found")
