import json

with open('scratch/nightcord_catalog.json', 'r', encoding='utf-8') as f:
    catalog = json.load(f)

# Standard eye keys
EYE_KEY_MAP = {
    'Netral.png': 'netral',
    'Diam.png': 'netral', # for Kanade
    'Lembut.png': 'lembut',
    'Kaget.png': 'kaget',
    'Marah.png': 'marah',
    'Senyum (Nutup mata).png': 'senyum_tutup',
    'Tidur.png': 'tidur',
    'Lega.png': 'lega',
    'Marah (Nutup mata).png': 'marah_tutup',
    'Wink.png': 'wink',
    'Ngantuk.png': 'ngantuk',
}

# Standard mouth keys
MOUTH_KEY_MAP = {
    'Diam.png': 'diam',
    'Senyum kecil.png': 'senyum_kecil',
    'Senyum lebar.png': 'senyum_lebar',
    'Senyum kecil (buka mulut).png': 'senyum_buka_kecil',
    'Sneyum kecil (buka mulut).png': 'senyum_buka_kecil',
    'Senyum lebar (buka mulut).png': 'senyum_buka_lebar',
    'Mulut terbuka dikit.png': 'terbuka_dikit',
    'Mulut terbuka kecil.png': 'terbuka_dikit',
    'Mulut terbuka lebar.png': 'terbuka_lebar',
    'Cemberut kecil.png': 'cemberut_kecil',
    'Cemberut lebar.png': 'cemberut_lebar',
    'Marah.png': 'marah',
    'Marah (buka mulut).png': 'marah_buka',
    'Kaget.png': 'kaget',
    'Bengong.png': 'bengong',
    'Menganga.png': 'menganga',
    'Bengong (buka mulut).png': 'menganga',
}

formatted = {}
for char, data in catalog.items():
    formatted[char] = {'eyes': {}, 'mouths': {}}
    for fname, coords in data['eyes'].items():
        key = EYE_KEY_MAP.get(fname)
        if key:
            formatted[char]['eyes'][key] = {
                'x': coords['x'],
                'y': coords['y'],
                'file': fname
            }
        else:
            print(f'Unmapped eye file for {char}: {fname}')

    for fname, coords in data['mouths'].items():
        key = MOUTH_KEY_MAP.get(fname)
        if key:
            formatted[char]['mouths'][key] = {
                'x': coords['x'],
                'y': coords['y'],
                'file': fname
            }
        else:
            print(f'Unmapped mouth file for {char}: {fname}')

print('--- SUMMARY OF EYE AVAILABILITY ---')
all_eye_keys = ['netral', 'lembut', 'kaget', 'marah', 'senyum_tutup', 'tidur', 'lega', 'marah_tutup', 'wink', 'ngantuk']
for char in formatted:
    avail = [k for k in all_eye_keys if k in formatted[char]['eyes']]
    missing = [k for k in all_eye_keys if k not in formatted[char]['eyes']]
    print(f'{char:20s}: {len(avail)}/10 eyes. Missing: {missing}')

print('\n--- SUMMARY OF MOUTH AVAILABILITY ---')
all_mouth_keys = [
    'diam', 'senyum_kecil', 'senyum_lebar', 'senyum_buka_kecil', 'senyum_buka_lebar',
    'terbuka_dikit', 'terbuka_lebar', 'cemberut_kecil', 'cemberut_lebar',
    'marah', 'marah_buka', 'kaget', 'bengong', 'menganga'
]
for char in formatted:
    avail = [k for k in all_mouth_keys if k in formatted[char]['mouths']]
    missing = [k for k in all_mouth_keys if k not in formatted[char]['mouths']]
    print(f'{char:20s}: {len(avail)}/14 mouths. Missing: {missing}')

with open('scratch/nightcord_offsets_formatted.json', 'w', encoding='utf-8') as f:
    json.dump(formatted, f, indent=2, ensure_ascii=False)
