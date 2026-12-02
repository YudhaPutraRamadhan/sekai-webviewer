import UnityPy

UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

with open('temp_kanade_bundle', 'rb') as f:
    clean = deobfuscate(f.read())
env = UnityPy.load(clean)

for obj in env.objects:
    if obj.type.name == 'SkinnedMeshRenderer':
        smr = obj.read()
        mesh = smr.m_Mesh.read()
        if mesh.m_Name == 'mdl_sd_117_001_body':
            body_mesh = mesh
            break

vd = body_mesh.m_VertexData
print("m_Streams:", getattr(vd, 'm_Streams', None))
print("channelMask:", getattr(vd, 'm_ChannelMask', None))
print("dataSize:", len(vd.m_DataSize))
if hasattr(body_mesh, 'm_Skin'):
    print("m_Skin length:", len(body_mesh.m_Skin))
    print("m_Skin[0]:", body_mesh.m_Skin[0].__dict__ if hasattr(body_mesh.m_Skin[0], '__dict__') else body_mesh.m_Skin[0])
