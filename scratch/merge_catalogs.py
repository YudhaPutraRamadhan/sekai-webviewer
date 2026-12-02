import json

with open("scratch/nightcord_offsets_formatted.json", "r", encoding="utf-8") as f:
    nightcord = json.load(f)

with open("scratch/mmj_offsets_formatted.json", "r", encoding="utf-8") as f:
    mmj = json.load(f)

combined = {}
combined.update(nightcord)
combined.update(mmj)

print(f"Combined total characters: {len(combined)}")
for k in combined:
    print(f" - {k}: {len(combined[k]['eyes'])} eyes, {len(combined[k]['mouths'])} mouths")

with open("scratch/all_characters_expression_catalog.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, indent=2)

# Build JS object
lines = ["    const characterExpressionCatalog = {"]
for char_idx, (char_name, data) in enumerate(combined.items()):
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
    
    comma = "," if char_idx < len(combined) - 1 else ""
    lines.append(f'      }}{comma}')

lines.append("    };")
js_code = "\n".join(lines)

with open("scratch/all_characters_expression_catalog.js", "w", encoding="utf-8") as f:
    f.write(js_code)

print("Generated scratch/all_characters_expression_catalog.js successfully!")
