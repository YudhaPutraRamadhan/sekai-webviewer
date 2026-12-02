import shutil
from pathlib import Path

src_dir = Path(r"C:\Users\Windows\.gemini\antigravity\brain\65d73eec-b371-46e4-a47b-67c17e6bb082\browser_sandbox\screenshots")
dst_dir = Path(r"C:\Users\Windows\.gemini\antigravity\brain\4d78c374-c8f9-46a6-bd2a-617162dd1a0a")

files = [
    ("mmj_test_1_minori_malu.png", "mmj_1_minori_malu.png"),
    ("mmj_test_1_minori_kaget2.png", "mmj_2_minori_kaget2.png"),
    ("mmj_test_2_rin_malu.png", "mmj_3_rin_malu.png"),
    ("mmj_test_3_shizuku_ngantuk.png", "mmj_4_shizuku_ngantuk.png"),
]

for src_name, dst_name in files:
    src_file = src_dir / src_name
    dst_file = dst_dir / dst_name
    if src_file.exists():
        shutil.copyfile(src_file, dst_file)
        print(f"Copied {src_name} -> {dst_name} ({dst_file.stat().st_size} bytes)")
    else:
        print(f"File not found: {src_file}")

print("All MMJ test screenshots copied successfully!")
