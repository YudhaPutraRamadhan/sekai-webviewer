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

s0_size = v_count * 40
s1_size = v_count * 8
s2_offset = s0_size + s1_size

print(f"Total raw_data len: {len(raw_data)}")
print(f"Expected stream 2 end: {s2_offset + v_count * 32}")

for i in range(5):
    byte_offset = s2_offset + i * 32
    raw32 = raw_data[byte_offset : byte_offset + 32]
    
    # Try case A: offset 0 = 4 float, offset 16 = 4 uint32 (or 4 uint8, or 4 uint16, etc.)
    f_first = struct.unpack_from('4f', raw32, 0)
    u_second = struct.unpack_from('4I', raw32, 16)
    
    # Try case B: offset 0 = 4 uint32, offset 16 = 4 float
    u_first = struct.unpack_from('4I', raw32, 0)
    f_second = struct.unpack_from('4f', raw32, 16)
    
    print(f"Vert {i}:")
    print(f"  Raw hex: {raw32.hex()}")
    print(f"  Case A (float@0, uint@16): weights={f_first}, indices={u_second}")
    print(f"  Case B (uint@0, float@16): indices={u_first}, weights={f_second}")
