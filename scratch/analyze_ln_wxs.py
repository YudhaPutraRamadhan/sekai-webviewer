import json

with open('scratch/matched_ln_wxs.json', encoding='utf-8') as f:
    data = json.load(f)

print("=== ALL UNIQUE EYE NAMES IN L/N & WxS ===")
eye_names = {}
for char, d in data.items():
    for name, info in d['eyes'].items():
        if name not in eye_names:
            eye_names[name] = []
        eye_names[name].append((char, f"R{info['r']} C{info['c']}", info['x'], info['y']))

for name, chars in sorted(eye_names.items()):
    char_list = [f"{c[0]}:{c[1]}" for c in chars]
    print(f"  {name:<25} ({len(chars):2d} chars): {', '.join(char_list[:4])}{' ...' if len(char_list) > 4 else ''}")

print("\n=== ALL UNIQUE MOUTH NAMES IN L/N & WxS ===")
mouth_names = {}
for char, d in data.items():
    for name, info in d['mouths'].items():
        if name not in mouth_names:
            mouth_names[name] = []
        mouth_names[name].append((char, f"R{info['r']} C{info['c']}", info['x'], info['y']))

for name, chars in sorted(mouth_names.items()):
    char_list = [f"{c[0]}:{c[1]}" for c in chars]
    print(f"  {name:<25} ({len(chars):2d} chars): {', '.join(char_list[:4])}{' ...' if len(char_list) > 4 else ''}")
