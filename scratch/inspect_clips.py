import UnityPy

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

with open('temp_character_motion.bundle', 'rb') as f:
    clean = deobfuscate(f.read())
env = UnityPy.load(clean)

clips = []
for obj in env.objects:
    if obj.type.name == 'AnimationClip':
        c = obj.read()
        name = getattr(c, 'm_Name', getattr(c, 'name', ''))
        clips.append(name)

print(f"Total animation clips: {len(clips)}")
print("\nSample clips:")
for name in sorted(clips)[:40]:
    print(" -", name)

# Search for interesting clips: idle, stand, walk, wave, sit, cheer, dance, etc.
keywords = ['idle', 'stand', 'walk', 'run', 'sit', 'wave', 'cheer', 'dance', 'talk', 'nod', 'think', 'bye', 'hello', 'look', 'jump']
categorized = {}
for kw in keywords:
    matches = [c for c in clips if kw in c.lower()]
    categorized[kw] = matches
    print(f"\nKeyword '{kw}': {len(matches)} clips (sample: {matches[:3]})")
