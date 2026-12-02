with open('web_viewer/index.html', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'const characterExpressionCatalog = (\{[\s\S]*?\n    \});', text)
if m:
    chars = re.findall(r'"([a-zA-Z0-9_]+)":\s*\{\s*eyes:', m.group(1))
    print(f"Total characters in catalog: {len(chars)}")
    print("Characters:", chars)

eye_btns = ['btn-mood-netral5', 'btn-mood-kaget3', 'btn-mood-lembut2', 'btn-mood-senyum3', 'btn-mood-malu_semangat2', 'btn-mood-semangat_mata']
mouth_btns = ['btn-mouth-mulut_kucing', 'btn-mouth-mulut_kucing2', 'btn-mouth-smug', 'btn-mouth-senyum_smug', 'btn-mouth-smug_buka']
print("Eye buttons ok:", all(b in text for b in eye_btns))
print("Mouth buttons ok:", all(b in text for b in mouth_btns))
