import json, struct, math
import numpy as np

# Compare Unity sampled Clap Frame 0 vs what Three.js / GLB actually puts in Clap Frame 0!
sc = json.load(open('scratch/kanade_sampled_clips.json', encoding='utf-8-sig'))
rest_u = {b['bone_name']: b for b in sc['rest_pose']}
f0_u = sc['clips']['mov_cw_silent_clap001_L']['frames'][0]['bones']

with open('scratch/kanade_official_5poses_test.glb', 'rb') as f:
    data = f.read()
clen = struct.unpack('<I', data[12:16])[0]
gltf = json.loads(data[20:20+clen].decode('utf-8'))
bin_start = 20 + clen + 8

nodes = gltf['nodes']
idx_by_name = {n.get('name', f'n{i}'): i for i, n in enumerate(nodes)}
parent_of = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent_of[c] = i

def q_to_mat(q_xyzw):
    x, y, z, w = q_xyzw
    return np.array([
        [1 - 2*(y*y + z*z), 2*(x*y - z*w),     2*(x*z + y*w),     0],
        [2*(x*y + z*w),     1 - 2*(x*x + z*z), 2*(y*z - x*w),     0],
        [2*(x*z - y*w),     2*(y*z + x*w),     1 - 2*(x*x + y*y), 0],
        [0, 0, 0, 1]
    ])

def read_acc(idx):
    acc = gltf['accessors'][idx]; bv = gltf['bufferViews'][acc['bufferView']]
    off = bin_start + bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    t = acc['type']
    comp = 4 if t == 'VEC4' else (3 if t == 'VEC3' else 1)
    vals = struct.unpack_from(f'<{acc["count"]*comp}f', data, off)
    return vals if comp == 1 else [vals[i*comp:(i+1)*comp] for i in range(acc['count'])]

clap = [a for a in gltf['animations'] if a['name'] == 'Clap'][0]
anim_rot = {}
anim_pos = {}
for ch in clap['channels']:
    ni = ch['target']['node']
    p = ch['target']['path']
    vals = read_acc(clap['samplers'][ch['sampler']]['output'])
    if p == 'rotation': anim_rot[ni] = vals[0]
    elif p == 'translation': anim_pos[ni] = vals[0]

world_mats = {}
def get_world(ni):
    if ni in world_mats: return world_mats[ni]
    n = nodes[ni]
    t = anim_pos.get(ni, n.get('translation', [0,0,0]))
    q = anim_rot.get(ni, n.get('rotation', [0,0,0,1]))
    local = q_to_mat(q)
    local[:3, 3] = t
    if ni in parent_of:
        w = get_world(parent_of[ni]) @ local
    else:
        w = local
    world_mats[ni] = w
    return w

print("Bone                 | Unity wp (gx=-ux,gy=uy,gz=uz)  | GLB world pos (frame 0)        | diff")
for bn in ['Hips', 'Spine', 'Spine1', 'Head', 'RightArm', 'RightArm_twist', 'RightForeArm', 'RightForeArm_twist', 'RightHand', 'LeftArm', 'LeftArm_twist', 'LeftForeArm', 'LeftForeArm_twist', 'LeftHand']:
    ux, uy, uz = f0_u[bn]['wp']
    u_glb = np.array([-ux, uy, uz])
    g_pos = get_world(idx_by_name[bn])[:3, 3]
    diff = np.linalg.norm(u_glb - g_pos)
    print(f"{bn:20s} | {[round(v,4) for v in u_glb]} | {[round(v,4) for v in g_pos]} | {diff:.5f}")
