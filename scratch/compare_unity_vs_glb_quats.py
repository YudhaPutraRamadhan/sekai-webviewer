import json, struct, math
import numpy as np

with open('scratch/kanade_local_idle.json') as f:
    u_data = json.load(f)

u_rest = {b['bone_name']: b for b in u_data['rest_pose']}
u_f0 = {b['bone_name']: b for b in u_data['frames'][0]['bones']}
u_f30 = {b['bone_name']: b for b in u_data['frames'][30]['bones']}

print("=== Unity kanade_local_idle.json (mov_cw_silent_idle001_L) ===")
for bn in ['Hips', 'Spine', 'Spine1', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'RightShoulder', 'RightArm', 'RightForeArm']:
    if bn in u_f0:
        print(f"{bn:13s} | rest_q={[round(x,3) for x in u_rest[bn]['local_rot']]} | f0_q={[round(x,3) for x in u_f0[bn]['local_rot']]} | f0_e={[round(x,1) for x in u_f0[bn]['local_euler']]}")

# Also inspect Idle_SEGA_Silent inside Kanade_Yoisaki.glb
with open('web_viewer/models/MySEKAI/Nightcord_25ji/Kanade_Yoisaki.glb', 'rb') as f:
    data = f.read()
clen = struct.unpack('<I', data[12:16])[0]
gltf = json.loads(data[20:20+clen].decode('utf-8'))
bin_start = 20 + clen + 8
nodes = gltf['nodes']
name_by_idx = {i: n.get('name', f'node_{i}') for i, n in enumerate(nodes)}
idx_by_name = {n.get('name', f'node_{i}'): i for i, n in enumerate(nodes)}

def read_accessor(acc_idx):
    acc = gltf['accessors'][acc_idx]
    bv = gltf['bufferViews'][acc['bufferView']]
    offset = bin_start + bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    cnt = acc['count']
    t = acc['type']
    comp = 4 if t == 'VEC4' else (3 if t == 'VEC3' else 1)
    vals = struct.unpack_from(f'<{cnt * comp}f', data, offset)
    return vals if comp == 1 else [vals[i*comp:(i+1)*comp] for i in range(cnt)]

print("\n=== GLB node rest rotations vs Idle_SEGA_Silent vs TPose ===")
anims = {a['name']: a for a in gltf['animations']}
for aname in ['TPose', 'Idle_SEGA_Silent']:
    print(f"\n--- {aname} ---")
    anim = anims[aname]
    rot_map = {}
    for ch in anim['channels']:
        if ch['target']['path'] == 'rotation':
            nname = name_by_idx[ch['target']['node']]
            s = anim['samplers'][ch['sampler']]
            rot_map[nname] = read_accessor(s['output'])
    for bn in ['Hips', 'Spine', 'Spine1', 'Neck', 'Head', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'RightShoulder', 'RightArm', 'RightForeArm']:
        if bn not in idx_by_name: continue
        node_q = nodes[idx_by_name[bn]].get('rotation', [0,0,0,1])
        anim_q = rot_map.get(bn, [[0,0,0,1]])[0]
        print(f"{bn:13s} | node_q={[round(x,3) for x in node_q]} | anim_f0={[round(x,3) for x in anim_q]}")
