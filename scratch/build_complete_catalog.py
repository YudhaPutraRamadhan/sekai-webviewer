import json
from pathlib import Path

# Load previously matched catalog (Nightcord, MMJ, VBS)
with open('scratch/catalog_js.json', encoding='utf-8') as f:
    existing_catalog = json.load(f)

# Load L/N, WxS, and VS
with open('scratch/matched_ln_wxs.json', encoding='utf-8') as f:
    ln_wxs_matched = json.load(f)

def map_eye_name_new(char_name, stem):
    s = stem.strip()
    if s == 'Netral':
        return 'netral'
    if s == 'Netral2':
        return 'netral2'
    if s == 'Netral3':
        return 'netral3'
    if s == 'Netral4':
        return 'netral4'
    if s == 'Netral5':
        return 'netral5'
    if s in ('Lembut', 'Lembut1'):
        return 'lembut'
    if s == 'Lembut2':
        return 'lembut2'
    if s == 'Kaget':
        return 'kaget'
    if s == 'Kaget2':
        return 'kaget2'
    if s == 'Kaget3':
        return 'kaget3'
    if s == 'Marah':
        return 'marah'
    if s == 'Marah2':
        return 'marah2'
    if s == 'Marah (Nutup mata)':
        return 'marah_tutup'
    if s == 'Senyum (Nutup mata)':
        return 'senyum_tutup'
    if s.lower() in ('senyum2 (nutup mata)', 'senyum2 (nutup mata)'):
        return 'senyum2'
    if s == 'Senyum3 (Nutup mata)':
        return 'senyum3'
    if s == 'Tidur':
        return 'tidur'
    if s == 'Lega':
        return 'lega'
    if s == 'Wink':
        return 'wink'
    if s == 'Ngantuk':
        return 'ngantuk'
    if s == 'Malu-Semangat':
        return 'malu_semangat'
    if s == 'Malu-Semangat2':
        return 'malu_semangat2'
    if s == 'Semangat':
        return 'semangat_mata'
    return s.lower()

def map_mouth_name_new(char_name, stem):
    s = stem.replace('\x7f', '').strip()
    if s in ('Diam', 'Netral'):
        return 'diam'
    if s == 'Senyum kecil':
        return 'senyum_kecil'
    if s == 'Senyum lebar':
        return 'senyum_lebar'
    if s in ('Senyum kecil (buka mulut)', 'Sneyum kecil (buka mulut)'):
        return 'senyum_buka_kecil'
    if s in ('Senyum lebar (buka mulut)', 'Senyum lebar(buka mulut)'):
        return 'senyum_buka_lebar'
    if s in ('Mulut terbuka kecil', 'Mulut terbuka dikit'):
        return 'terbuka_dikit'
    if s in ('Mulut terbuka lebar', 'Mulur terbuka lebar'):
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
    if s in ('Menganga', 'Mengaga'):
        return 'menganga'
    if s == 'Semangat':
        return 'semangat'
    if s == 'Mulut Kucing':
        return 'mulut_kucing'
    if s == 'Mulut Kucing2':
        return 'mulut_kucing2'
    if s == 'Smug':
        return 'smug'
    if s == 'Senyum smug':
        return 'senyum_smug'
    if s == 'Smug (buka mulut)':
        return 'smug_buka'
    return s.lower()

complete_catalog = dict(existing_catalog)

for char_name, d in ln_wxs_matched.items():
    char_entry = {'eyes': {}, 'mouths': {}}
    
    # Process eyes
    for stem, info in d['eyes'].items():
        key = map_eye_name_new(char_name, stem)
        if key:
            char_entry['eyes'][key] = {'x': info['x'], 'y': info['y']}
            
    # Process mouths
    for stem, info in d['mouths'].items():
        key = map_mouth_name_new(char_name, stem)
        if key:
            char_entry['mouths'][key] = {'x': info['x'], 'y': info['y']}
            
    complete_catalog[char_name] = char_entry

print(f"=== COMPLETE ROSTER ({len(complete_catalog)} CHARACTERS) ===")
for char_name, entry in sorted(complete_catalog.items()):
    print(f"{char_name:<25}: {len(entry['eyes']):2d} eyes, {len(entry['mouths']):2d} mouths")

with open('scratch/complete_catalog.json', 'w', encoding='utf-8') as out:
    json.dump(complete_catalog, out, indent=2, ensure_ascii=False)
print("Saved to scratch/complete_catalog.json successfully!")
