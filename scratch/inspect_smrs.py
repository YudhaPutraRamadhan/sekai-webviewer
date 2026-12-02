import UnityPy

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

bundles = {
    'Mafuyu_Asahina': 'temp_mafuyu.bundle',
    'Ena_Shinonome': 'temp_ena.bundle',
    'Mizuki_Akiyama': 'temp_mizuki.bundle',
    'Hatsune_Miku_25ji': 'temp_miku25.bundle'
}

for char_name, bundle_file in bundles.items():
    with open(bundle_file, 'rb') as f:
        clean = deobfuscate(f.read())
    env = UnityPy.load(clean)
    print(f"\n--- {char_name} ---")
    for obj in env.objects:
        if obj.type.name == 'SkinnedMeshRenderer':
            smr = obj.read()
            m = smr.m_Mesh.read()
            print(f"  SMR mesh: {m.m_Name}, verts: {m.m_VertexData.m_VertexCount}, bones: {len(smr.m_Bones)}")
