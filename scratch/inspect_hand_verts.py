import json, trimesh, numpy as np

with open('scratch/kanade_full_rig_data.json', 'r') as f:
    rig = json.load(f)

weights = rig['vertex_weights']
bone_names = rig['bone_names']

glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
scene = trimesh.load(glb_path)
body = scene.geometry['body']
verts = body.vertices

# Find vertices near left hand in static backup (T-pose)
# In static backup, left hand is around x > 0.18, y ~ 0.44
left_hand_verts = []
for i, v in enumerate(verts):
    if v[0] > 0.18 and abs(v[1] - 0.44) < 0.1:
        left_hand_verts.append((i, v, weights[i]))

print(f"Found {len(left_hand_verts)} vertices in left hand region in T-pose.")
# Print some of them and their weights:
for i, v, w in left_hand_verts[:15]:
    print(f"Vert {i}: pos={v.round(4)}, weights={w}")
