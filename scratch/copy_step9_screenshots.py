import shutil
from pathlib import Path

src_dir = Path(r"C:\Users\Windows\.gemini\antigravity\brain\65d73eec-b371-46e4-a47b-67c17e6bb082\browser_sandbox\screenshots")
dst_dir = Path(r"C:\Users\Windows\.gemini\antigravity\brain\4d78c374-c8f9-46a6-bd2a-617162dd1a0a")

for f in sorted(src_dir.glob("step_9*.png")):
    print("Found screenshot:", f.name)
    if "minori_malu" in f.name and "face" not in f.name:
        shutil.copyfile(f, dst_dir / "mmj_minori_malu.png")
        print(" -> copied to mmj_minori_malu.png")
    elif "minori_kaget2" in f.name:
        shutil.copyfile(f, dst_dir / "mmj_minori_kaget2.png")
        print(" -> copied to mmj_minori_kaget2.png")
    elif "rin_malu" in f.name:
        shutil.copyfile(f, dst_dir / "mmj_rin_malu.png")
        print(" -> copied to mmj_rin_malu.png")
    elif "shizuku_ngantuk" in f.name:
        shutil.copyfile(f, dst_dir / "mmj_shizuku_ngantuk.png")
        print(" -> copied to mmj_shizuku_ngantuk.png")

print("Done copying!")
