import json
from pathlib import Path
import re

# Load matched catalog
with open('scratch/matched_catalog.json', encoding='utf-8') as f:
    matched = json.load(f)

# Re-match Kanade mouth to pick up the updated Bengong.png
import numpy as np
from PIL import Image

kanade_dir = Path('web_viewer/debug_tex/characters/Nightcord_25ji/Kanade_Yoisaki')
mouth_img = np.array(Image.open(kanade_dir / 'mouth_atlas.png').convert('RGBA'))
bengong_file = kanade_dir / 'Mouth_Shapes' / 'Bengong.png'
cell = np.array(Image.open(bengong_file).convert('RGBA'))

best_diff = float('inf')
best_cell = None
for r in range(4):
    for c in range(4):
        slice_img = mouth_img[r*256:(r+1)*256, c*512:(c+1)*512]
        diff = np.sum(np.abs(slice_img.astype(float) - cell.astype(float)))
        if diff < best_diff:
            best_diff = diff
            best_cell = (r, c)

r, c = best_cell
print(f"Kanade updated Bengong: R{r} C{c} (x={c*0.25:.2f}, y={r*0.25:.2f})")
matched['Kanade_Yoisaki']['mouths']['Bengong'] = {
    'r': r, 'c': c, 'diff': int(best_diff),
    'x': round(c * 0.25, 2), 'y': round(r * 0.25, 2)
}

def map_eye_name(char_name, stem):
    if char_name == 'Kanade_Yoisaki':
        if stem == 'Netral':
            return 'netral'
        if stem == 'Netral2':
            return 'netral2'
        if stem == 'Netral3':
            return 'netral3'
        if stem == 'Diam':
            return None # Ignore Diam so it doesn't create a fake 4th Netral
    if stem == 'Netral':
        return 'netral'
    if stem == 'Netral1':
        if char_name == 'Toya_Aoyagi':
            return 'netral4'
        return 'netral'
    if stem == 'Netral2':
        return 'netral2'
    if stem == 'Netral3':
        return 'netral3'
    if stem == 'Netral4':
        return 'netral4'
    if stem == 'Lembut':
        return 'lembut'
    if stem == 'Kaget':
        return 'kaget'
    if stem == 'Kaget2':
        return 'kaget2'
    if stem == 'Marah':
        return 'marah'
    if stem == 'Marah2':
        return 'marah2'
    if stem == 'Marah (Nutup mata)':
        return 'marah_tutup'
    if stem == 'Senyum (Nutup mata)':
        return 'senyum_tutup'
    if stem == 'Senyum2 (Nutup mata)':
        return 'senyum2'
    if stem == 'Tidur':
        return 'tidur'
    if stem == 'Lega':
        return 'lega'
    if stem == 'Wink':
        return 'wink'
    if stem == 'Ngantuk':
        return 'ngantuk'
    if stem in ('Malu-Semangat', 'Malu-Bersemangat'):
        return 'malu_semangat'
    return stem.lower()

def map_mouth_name(char_name, stem):
    s = stem.strip()
    if s == 'Diam':
        return 'diam'
    if s == 'Senyum kecil':
        return 'senyum_kecil'
    if s == 'Senyum lebar':
        return 'senyum_lebar'
    if s in ('Senyum kecil (buka mulut)', 'Sneyum kecil (buka mulut)', 'Senyum kecil (buka mulut) (2)'):
        return 'senyum_buka_kecil'
    if s in ('Senyum lebar (buka mulut)', 'Senyum lebar(buka mulut)'):
        return 'senyum_buka_lebar'
    if s in ('Mulut terbuka kecil', 'Mulut terbuka dikit'):
        return 'terbuka_dikit'
    if s == 'Mulut terbuka lebar':
        return 'terbuka_lebar'
    if s in ('Cemberut kecil', 'Cemburut kecil'):
        return 'cemberut_kecil'
    if s in ('Cemberut lebar', 'Cemburut lebar'):
        return 'cemberut_lebar'
    if s == 'Marah':
        return 'marah'
    if s == 'Marah2':
        return 'marah2'
    if s in ('Bengong', 'Bengong (buka mulut)'):
        return 'bengong'
    if s == 'Kaget':
        return 'kaget'
    if s == 'Menganga':
        return 'menganga'
    if s == 'Semangat':
        return 'semangat'
    return s.lower()

catalog_js = {}

for char_name, d in matched.items():
    char_entry = {'eyes': {}, 'mouths': {}}
    
    # Process eyes
    for stem, info in d['eyes'].items():
        key = map_eye_name(char_name, stem)
        if key is not None:
            # Special case for Kanade Netral (base resting face is (0, 0))
            if char_name == 'Kanade_Yoisaki' and key == 'netral':
                char_entry['eyes'][key] = {'x': 0.00, 'y': 0.000}
            else:
                char_entry['eyes'][key] = {'x': info['x'], 'y': info['y']}
        
    # Process mouths
    for stem, info in d['mouths'].items():
        key = map_mouth_name(char_name, stem)
        if key is not None:
            char_entry['mouths'][key] = {'x': info['x'], 'y': info['y']}
        
    catalog_js[char_name] = char_entry

print("\n=== VERIFY KANADE IN NEW CATALOG ===")
print("Kanade Eyes:", catalog_js['Kanade_Yoisaki']['eyes'])
print("Kanade Mouths:", catalog_js['Kanade_Yoisaki']['mouths'])

# Format as JS
lines = ["    const characterExpressionCatalog = {"]
char_keys = list(catalog_js.keys())
for idx, char_key in enumerate(char_keys):
    char_data = catalog_js[char_key]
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

# Apply to web_viewer/index.html
with open('web_viewer/index.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

catalog_regex = r'const characterExpressionCatalog = \{[\s\S]*?\n    \};'
html_content = re.sub(catalog_regex, js_catalog.strip(), html_content, count=1)

with open('web_viewer/index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("web_viewer/index.html updated successfully with Kanade fixes!")
