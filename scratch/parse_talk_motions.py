import UnityPy
import re
import json
import os
from collections import defaultdict

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

with open('scratch/temp_talk.bundle', 'rb') as f:
    raw = f.read()
payload = bytearray(raw[4:])
for i in range(min(128, len(payload))):
    payload[i] ^= XOR_MASK[i % 8]

env = UnityPy.load(bytes(payload))

char_motions = defaultdict(set)
motion_funcs = set()
sample_lines = []

for obj in env.objects:
    if obj.type.name == 'TextAsset':
        ta = obj.read()
        sc = getattr(ta, 'm_Script', '')
        for line in sc.splitlines():
            low = line.lower()
            if 'motion' in low or 'anim' in low or 'mov_' in low or 'play_' in low:
                if len(sample_lines) < 20:
                    sample_lines.append(line.strip())
                m_func = re.match(r'\s*([a-zA-Z0-9_]+)\(', line)
                if m_func:
                    motion_funcs.add(m_func.group(1))
                mc = re.search(r'Characters\.([A-Za-z0-9_]+)', line)
                strings = re.findall(r'"([^"]+)"', line)
                if mc and strings:
                    for s in strings:
                        if s.startswith('mov_') or 'motion' in low:
                            char_motions[mc.group(1)].add(s)

print('Motion function names:', sorted(motion_funcs))
print('Sample motion lines:')
for sl in sample_lines:
    print(' ', sl)

print('\n--- OFFICIAL MOTIONS USED PER CHARACTER IN 7,254 LUA TALK SCRIPTS ---')
out = {}
for ch in sorted(char_motions):
    lst = sorted(char_motions[ch])
    out[ch] = lst
    print(f'  {ch:20s} ({len(lst):2d}): {lst}')

with open('scratch/official_talk_motions_by_char.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print('\nSaved to scratch/official_talk_motions_by_char.json')
