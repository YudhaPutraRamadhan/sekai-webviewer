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

# Stream 0: 40 bytes/vert, 16-byte aligned
s0_raw = v_count * 40
s0_aligned = (s0_raw + 15) & ~15

# Stream 1: 8 bytes/vert, 16-byte aligned
s1_raw = v_count * 8
s1_aligned = (s1_raw + 15) & ~15

s2_offset = s0_aligned + s1_aligned
print(f"s0_raw={s0_raw}, s0_aligned={s0_aligned}")
print(f"s1_raw={s1_raw}, s1_aligned={s1_aligned}")
print(f"s2_offset={s2_offset}, total={s2_offset + v_count * 32}")
print(f"Matches len(raw_data)? {s2_offset + v_count * 32 == len(raw_data)}")

# Let's inspect the first 5 vertices with proper s2_offset:
for i in range(5):
    byte_offset = s2_offset + i * 32
    raw32 = raw_data[byte_offset : byte_offset + 32]
    
    # In channel 12: offset=0, dimension=4, format=0 -> 4 float (weights)
    # In channel 13: offset=16, dimension=4, format=10 -> 4 int/uint (indices)
    weights = struct.unpack_from('4f', raw32, 0)
    indices = struct.unpack_from('4I', raw32, 16)
    
    print(f"Vert {i}: weights={weights}, indices={indices}, sum_weights={sum(weights):.4f}")
