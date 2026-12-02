import json

with open('scratch/matched_catalog.json', encoding='utf-8') as f:
    matched = json.load(f)

# Mapping functions from file stems to canonical keys
def map_eye_name(char_name, stem):
    if stem == 'Netral':
        if char_name == 'Kanade_Yoisaki':
            return 'netral2' # Kanade's R7 C0 is Netral2
        return 'netral'
    if stem == 'Diam':
        if char_name == 'Kanade_Yoisaki':
            return 'netral' # Kanade's R0 C0 is true Netral
        return 'diam'
    if stem == 'Netral1':
        if char_name == 'Toya_Aoyagi':
            return 'netral4' # Toya's R5 C0 is Netral4
        return 'netral'
    if stem == 'Netral2':
        if char_name == 'Kanade_Yoisaki':
            return 'netral3' # Kanade's R4 C1 is Netral3
        return 'netral2'
    if stem == 'Netral3':
        if char_name == 'Kanade_Yoisaki':
            return 'netral4' # Kanade's R5 C0 is Netral4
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
        char_entry['eyes'][key] = {'x': info['x'], 'y': info['y']}
        
    # Process mouths
    for stem, info in d['mouths'].items():
        key = map_mouth_name(char_name, stem)
        char_entry['mouths'][key] = {'x': info['x'], 'y': info['y']}
        
    catalog_js[char_name] = char_entry

print("=== GENERATED CATALOG STATS ===")
for char_name, entry in catalog_js.items():
    print(f"{char_name:<25}: {len(entry['eyes']):2d} eyes, {len(entry['mouths']):2d} mouths")

with open('scratch/catalog_js.json', 'w', encoding='utf-8') as out:
    json.dump(catalog_js, out, indent=2, ensure_ascii=False)
print("Saved to scratch/catalog_js.json successfully!")
