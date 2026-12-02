import os
from pathlib import Path

mmj_dir = Path("web_viewer/debug_tex/characters/More_More_Jump")

print("=== INSPECTING MMJ CURATED EXPRESSIONS ===")
for char_dir in sorted(mmj_dir.iterdir()):
    if not char_dir.is_dir():
        continue
    eye_dir = char_dir / "Eye_Expressions"
    mouth_dir = char_dir / "Mouth_Shapes"
    
    eyes = sorted([f.name for f in eye_dir.glob("*.png")]) if eye_dir.exists() else []
    mouths = sorted([f.name for f in mouth_dir.glob("*.png")]) if mouth_dir.exists() else []
    
    print(f"\n--- {char_dir.name} ---")
    print(f"Total Eyes ({len(eyes)}):")
    for e in eyes:
        print(f"  👁️  {e}")
    print(f"Total Mouths ({len(mouths)}):")
    for m in mouths:
        print(f"  👄 {m}")
