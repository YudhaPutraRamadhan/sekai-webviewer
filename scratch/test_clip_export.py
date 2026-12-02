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

for obj in env.objects:
    if obj.type.name == 'AnimationClip':
        c = obj.read()
        name = getattr(c, 'm_Name', getattr(c, 'name', ''))
        if name == 'mov_cw_silent_idle001_L':
            print("Clip export methods:", [m for m in dir(c) if 'export' in m.lower()])
            print("Obj export methods:", [m for m in dir(obj) if 'export' in m.lower()])
            break
