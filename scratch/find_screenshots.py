import os
from pathlib import Path

p1 = Path("C:/Users/Windows/.gemini/antigravity/brain/4d78c374-c8f9-46a6-bd2a-617162dd1a0a/browser_evidence/65d73eec-b371-46e4-a47b-67c17e6bb082")
if p1.exists():
    print("p1 files:", [f.name for f in p1.glob("*.png")][-10:])

p2 = Path("C:/Users/Windows/.gemini/antigravity/brain/65d73eec-b371-46e4-a47b-67c17e6bb082/browser_sandbox/screenshots")
if p2.exists():
    print("p2 files:", [f.name for f in p2.glob("*.png")])
else:
    print("p2 does not exist, checking parent:")
    p2_parent = Path("C:/Users/Windows/.gemini/antigravity/brain/65d73eec-b371-46e4-a47b-67c17e6bb082")
    if p2_parent.exists():
        for r, d, fs in os.walk(p2_parent):
            pngs = [f for f in fs if f.endswith('.png')]
            if pngs:
                print(r, pngs)
