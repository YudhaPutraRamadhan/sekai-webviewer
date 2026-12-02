import json
from pathlib import Path

with open("scratch/nightcord_offsets_formatted.json", "r", encoding="utf-8") as f:
    catalog = json.load(f)

# Build a compact JS object
lines = ["    const characterExpressionCatalog = {"]
for char_idx, (char_name, data) in enumerate(catalog.items()):
    lines.append(f'      "{char_name}": {{')
    
    # eyes
    lines.append('        eyes: {')
    eye_items = []
    for k, v in data["eyes"].items():
        eye_items.append(f'          "{k}": {{ x: {v["x"]:.2f}, y: {v["y"]:.3f} }}')
    lines.append(",\n".join(eye_items))
    lines.append('        },')
    
    # mouths
    lines.append('        mouths: {')
    mouth_items = []
    for k, v in data["mouths"].items():
        mouth_items.append(f'          "{k}": {{ x: {v["x"]:.2f}, y: {v["y"]:.2f} }}')
    lines.append(",\n".join(mouth_items))
    lines.append('        }')
    
    comma = "," if char_idx < len(catalog) - 1 else ""
    lines.append(f'      }}{comma}')

lines.append("    };")
js_code = "\n".join(lines)

with open("scratch/character_expression_catalog.js", "w", encoding="utf-8") as f:
    f.write(js_code)

print("Generated scratch/character_expression_catalog.js")
