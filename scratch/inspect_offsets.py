import json
from pathlib import Path

catalog_path = Path("scratch/nightcord_offsets_formatted.json")
with open(catalog_path, "r", encoding="utf-8") as f:
    data = json.load(f)

for char, details in data.items():
    print(f"\n--- {char} ---")
    print("Eyes count:", len(details["eyes"]))
    for k, v in details["eyes"].items():
        print(f"  Eye '{k}': x={v['x']}, y={v['y']} ({v['file']})")
    print("Mouths count:", len(details["mouths"]))
    for k, v in details["mouths"].items():
        print(f"  Mouth '{k}': x={v['x']}, y={v['y']} ({v['file']})")
