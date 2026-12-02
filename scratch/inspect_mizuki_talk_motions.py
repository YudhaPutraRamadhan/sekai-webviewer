import UnityPy, re
from collections import defaultdict, Counter

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'
with open('scratch/temp_talk.bundle', 'rb') as f:
    raw = f.read()
payload = bytearray(raw[4:])
for i in range(min(128, len(payload))):
    payload[i] ^= XOR_MASK[i % 8]
env = UnityPy.load(bytes(payload))

char_arch_counts = defaultdict(Counter)
char_top_motions = defaultdict(Counter)

for obj in env.objects:
    if obj.type.name == 'TextAsset':
        ta = obj.read()
        sc = getattr(ta, 'm_Script', '')
        for m in re.finditer(r'(?:change_animation|play_animation)\(\s*Characters\.([A-Za-z0-9_]+)\s*,\s*Motions\.([A-Za-z0-9_]+)', sc):
            ch, mot = m.group(1), m.group(2)
            char_top_motions[ch][mot] += 1
            parts = mot.split('_')
            if len(parts) >= 2 and parts[0] in ('w', 'm'):
                arch = f"{parts[0]}_{parts[1]}"
            else:
                arch = parts[0]
            char_arch_counts[ch][arch] += 1

print("=== ALL NIGHTCORD CHARACTERS IN LUA TALK SCRIPTS ===")
for ch in sorted(char_arch_counts):
    if any(k in ch.lower() for k in ['kanade', 'mafuyu', 'ena', 'mizuki', 'nigo', 'niigo', '25', 'srf', 'miku']):
        print(f"\nCharacter: {ch}")
        print("  Archetype counts:", dict(char_arch_counts[ch]))
        print("  Top 10 motions:", char_top_motions[ch].most_common(10))
