import UnityPy, struct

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
v_count = vd.m_VertexCount
raw_data = vd.m_DataSize

s0_raw = v_count * 40
s0_aligned = (s0_raw + 15) & ~15
s1_raw = v_count * 8
s1_aligned = (s1_raw + 15) & ~15
s2_offset = s0_aligned + s1_aligned

invalid_sums = 0
for i in range(v_count):
    byte_offset = s2_offset + i * 32
    weights = struct.unpack_from('4f', raw_data, byte_offset)
    s = sum(weights)
    if abs(s - 1.0) > 0.001:
        invalid_sums += 1

print(f"Total vertices: {v_count}")
print(f"Vertices with sum of weights != 1.0: {invalid_sums}")
