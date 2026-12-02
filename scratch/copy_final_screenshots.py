import shutil
from pathlib import Path

src_dir = Path(r"C:\Users\Windows\.gemini\antigravity\brain\65d73eec-b371-46e4-a47b-67c17e6bb082\browser_sandbox\screenshots")
dst_dir = Path(r"C:\Users\Windows\.gemini\antigravity\brain\4d78c374-c8f9-46a6-bd2a-617162dd1a0a")

files = [
    ("step_911_shot_1_25ji_test_1_Ena.png", "25ji_verified_1_Ena.png"),
    ("step_913_shot_1_25ji_test_2_Kanade.png", "25ji_verified_2_Kanade.png"),
    ("step_915_shot_1_25ji_test_3_Mafuyu.png", "25ji_verified_3_Mafuyu.png"),
    ("step_920_shot_1_25ji_test_4_Mizuki.png", "25ji_verified_4_Mizuki.png"),
    ("step_922_shot_1_25ji_test_5_Miku_25ji.png", "25ji_verified_5_Miku_25ji.png"),
]

for src_name, dst_name in files:
    src_file = src_dir / src_name
    dst_file = dst_dir / dst_name
    if src_file.exists():
        shutil.copyfile(src_file, dst_file)
        print(f"Copied {src_name} -> {dst_name} ({dst_file.stat().st_size} bytes)")
    else:
        print(f"File not found: {src_file}")

print("Done copying verification screenshots!")
