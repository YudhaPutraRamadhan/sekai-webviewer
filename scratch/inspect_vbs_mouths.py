import json

with open('scratch/matched_catalog.json', encoding='utf-8') as f:
    data = json.load(f)

for char in ['Akito_Shinonome', 'An_Shiraishi', 'Kohane_Azusawa', 'Toya_Aoyagi', 'Hatsune_Miku_VBS', 'Kagamine_Len_VBS', 'MEIKO_VBS']:
    print(f"=== {char} Mouths ===")
    for k, v in data[char]['mouths'].items():
        print(f"  {k:<32}: R{v['r']} C{v['c']} (x={v['x']}, y={v['y']})")
