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

target_clip = None
for obj in env.objects:
    if obj.type.name == 'AnimationClip':
        c = obj.read()
        name = getattr(c, 'm_Name', getattr(c, 'name', ''))
        if name == 'mov_cw_silent_idle001_L':
            target_clip = c
            break

print("Found clip:", target_clip.m_Name)
print("Clip sample rate:", target_clip.m_SampleRate)
print("Clip length (seconds):", target_clip.m_MuscleClip.m_StopTime if hasattr(target_clip, 'm_MuscleClip') else "No muscle clip")
print("Has m_ClipBindingConstant?", hasattr(target_clip, 'm_ClipBindingConstant'))
print("Has m_EulerCurves?", len(getattr(target_clip, 'm_EulerCurves', [])))
print("Has m_RotationCurves?", len(getattr(target_clip, 'm_RotationCurves', [])))
print("Has m_CompressedRotationCurves?", len(getattr(target_clip, 'm_CompressedRotationCurves', [])))
print("Has m_PositionCurves?", len(getattr(target_clip, 'm_PositionCurves', [])))
print("Has m_ScaleCurves?", len(getattr(target_clip, 'm_ScaleCurves', [])))
print("Has m_FloatCurves?", len(getattr(target_clip, 'm_FloatCurves', [])))
print("Has m_MuscleClip?", hasattr(target_clip, 'm_MuscleClip'))
