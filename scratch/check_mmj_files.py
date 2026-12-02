import os, datetime
from pathlib import Path

mmj_dir = Path("web_viewer/debug_tex/characters/More_More_Jump")
for char_dir in mmj_dir.iterdir():
    if not char_dir.is_dir():
        continue
    eye_dir = char_dir / "Eye_Expressions"
    mouth_dir = char_dir / "Mouth_Shapes"
    eyes = list(eye_dir.glob("*.png")) if eye_dir.exists() else []
    mouths = list(mouth_dir.glob("*.png")) if mouth_dir.exists() else []
    
    latest_eye = max((f.stat().st_mtime for f in eyes), default=0)
    latest_mouth = max((f.stat().st_mtime for f in mouths), default=0)
    
    print(f"{char_dir.name}:")
    print(f"  Eyes: {len(eyes)} files (latest: {datetime.datetime.fromtimestamp(latest_eye)})")
    print(f"  Mouths: {len(mouths)} files (latest: {datetime.datetime.fromtimestamp(latest_mouth)})")
    print(f"  Eye files: {[f.name for f in eyes]}")
    print(f"  Mouth files: {[f.name for f in mouths]}")
