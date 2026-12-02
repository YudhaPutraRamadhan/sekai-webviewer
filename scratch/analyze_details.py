import json

with open('scratch/matched_catalog.json', encoding='utf-8') as f:
    data = json.load(f)

print("=== NETRAL CELLS PER CHARACTER ===")
for char, d in data.items():
    netrals = {k: f"R{v['r']} C{v['c']} (x={v['x']}, y={v['y']})" for k, v in d['eyes'].items() if 'Netral' in k}
    print(f"{char:<25}: {netrals}")

print("\n=== MARAH CELLS PER CHARACTER ===")
for char, d in data.items():
    marahs = {k: f"R{v['r']} C{v['c']} (x={v['x']}, y={v['y']})" for k, v in d['eyes'].items() if 'Marah' in k}
    print(f"{char:<25}: {marahs}")

print("\n=== SENYUM CELLS PER CHARACTER ===")
for char, d in data.items():
    senyums = {k: f"R{v['r']} C{v['c']} (x={v['x']}, y={v['y']})" for k, v in d['eyes'].items() if 'Senyum' in k}
    print(f"{char:<25}: {senyums}")

print("\n=== UNIQUE EYES (COUNT < 5) ===")
eye_counts = {}
for char, d in data.items():
    for k in d['eyes'].keys():
        eye_counts[k] = eye_counts.get(k, 0) + 1

for k, count in sorted(eye_counts.items(), key=lambda x: x[1]):
    if count < 10:
        chars = [char for char, d in data.items() if k in d['eyes']]
        print(f"  {k} ({count} chars): {chars}")

print("\n=== UNIQUE MOUTHS (COUNT < 5) ===")
mouth_counts = {}
for char, d in data.items():
    for k in d['mouths'].keys():
        mouth_counts[k] = mouth_counts.get(k, 0) + 1

for k, count in sorted(mouth_counts.items(), key=lambda x: x[1]):
    if count < 10:
        chars = [char for char, d in data.items() if k in d['mouths']]
        print(f"  {k} ({count} chars): {chars}")
