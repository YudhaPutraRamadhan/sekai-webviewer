import json, trimesh, numpy as np

with open('scratch/kanade_full_rig_data.json', 'r') as f:
    rig = json.load(f)

weights = rig['vertex_weights']
bone_names = rig['bone_names']

glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
scene = trimesh.load(glb_path)
body = scene.geometry['body']
verts = body.vertices

# Let's inspect vertices near the hands:
# in rest pose, LeftArm is around x > 0.1, y ~ 0.44
# Let's check which bones are used for arm/hand:
arm_bones = [b for b in bone_names if any(k in b.lower() for k in ['arm', 'hand', 'wrist', 'finger', 'cuff', 'sleeve', 'elbow', 'shoulder'])]
print("Arm bones found:", arm_bones)

# For each arm bone, count how many vertices have weight > 0
for b in arm_bones:
    c = sum(1 for w in weights if b in w and w[b] > 0.01)
    print(f"Bone {b}: {c} vertices")
