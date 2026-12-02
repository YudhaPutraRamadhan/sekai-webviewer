import json

with open('scratch/kanade_full_rig_data.json', 'r') as f:
    rig = json.load(f)

names = rig['bone_names']
parents = rig['bone_parents']

for n, p in zip(names, parents):
    if any(k in n.lower() for k in ['arm', 'hand', 'twist', 'thumb', 'index']):
        print(f"Bone: {n:25s} -> Parent: {p}")
