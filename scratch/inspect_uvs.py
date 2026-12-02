import json
import struct

with open('web_viewer/models/MySEKAI/Nightcord_25ji/Ena_Shinonome.glb', 'rb') as f:
    data = f.read()

json_len, json_type = struct.unpack('<II', data[12:20])
gltf_json = json.loads(data[20:20+json_len].decode('utf-8'))
bin_start = 20 + json_len + 8

for mesh in gltf_json['meshes']:
    name = mesh.get('name', 'unnamed')
    print('Mesh name:', name)
    for prim in mesh['primitives']:
        attrs = prim['attributes']
        if 'TEXCOORD_0' in attrs:
            acc_idx = attrs['TEXCOORD_0']
            acc = gltf_json['accessors'][acc_idx]
            print('  UV min:', acc.get('min'), 'max:', acc.get('max'))
