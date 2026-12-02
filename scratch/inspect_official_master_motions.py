import urllib.request
import json

base = 'https://raw.githubusercontent.com/Sekai-World/sekai-master-db-diff/main/'

def fetch(name):
    req = urllib.request.Request(base + name, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode('utf-8'))

chars = {c['id']: c for c in fetch('gameCharacters.json')}
units = {u['id']: u for u in fetch('gameCharacterUnits.json')}
motions = fetch('mysekaiCharacterTalkMotions.json')

print(f'Total entries in mysekaiCharacterTalkMotions.json: {len(motions)}')
for m in motions:
    gcu_id = m['gameCharacterUnitId']
    u = units.get(gcu_id, {})
    c = chars.get(u.get('gameCharacterId'), {})
    name = f"{c.get('givenNameEnglish', '')} {c.get('firstNameEnglish', '')}".strip()
    unit = u.get('unit', '?')
    print(f"GCU {gcu_id:2d} (mdl_sd_{100+gcu_id:3d}) | {name:22s} ({unit:12s}) | walk={m['walkMotion']} | idle={m['idleMotion']} | run={m['runMotion']}")

print('\n--- Checking GCU 21..56 ---')
for gid in range(21, 57):
    if gid in units:
        u = units[gid]
        c = chars.get(u['gameCharacterId'], {})
        name = f"{c.get('givenNameEnglish', '')} {c.get('firstNameEnglish', '')}".strip()
        print(f"GCU {gid:2d} (mdl_sd_{100+gid:3d}): {name} | unit={u['unit']}")
