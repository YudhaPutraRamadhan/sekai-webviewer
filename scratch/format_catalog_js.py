import json

with open('scratch/catalog_js.json', encoding='utf-8') as f:
    catalog = json.load(f)

# Format catalog as JS code
lines = ["    const characterExpressionCatalog = {"]
char_keys = list(catalog.keys())
for idx, char_key in enumerate(char_keys):
    char_data = catalog[char_key]
    lines.append(f'      "{char_key}": {{')
    
    # eyes
    lines.append('        eyes: {')
    eye_items = list(char_data['eyes'].items())
    for e_idx, (k, v) in enumerate(eye_items):
        comma = ',' if e_idx < len(eye_items) - 1 else ''
        lines.append(f'          "{k}": {{ x: {v["x"]:.2f}, y: {v["y"]:.3f} }}{comma}')
    lines.append('        },')
    
    # mouths
    lines.append('        mouths: {')
    mouth_items = list(char_data['mouths'].items())
    for m_idx, (k, v) in enumerate(mouth_items):
        comma = ',' if m_idx < len(mouth_items) - 1 else ''
        lines.append(f'          "{k}": {{ x: {v["x"]:.2f}, y: {v["y"]:.2f} }}{comma}')
    lines.append('        }')
    
    char_comma = ',' if idx < len(char_keys) - 1 else ''
    lines.append(f'      }}{char_comma}')

lines.append('    };')

js_catalog = '\n'.join(lines)
with open('scratch/catalog_snippet.js', 'w', encoding='utf-8') as f:
    f.write(js_catalog)

print(f"Generated JS catalog with {len(char_keys)} characters! Length: {len(js_catalog)} chars")
