import bpy
import numpy as np

# Clear existing objects
bpy.ops.wm.read_factory_settings(use_empty=True)

glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki.glb"
bpy.ops.import_scene.gltf(filepath=glb_path)

body = bpy.data.objects['body']
verts = np.array([v.co for v in body.data.vertices])

print(f"Total vertices in body: {len(verts)}")
# Z range
z_min, z_max = verts[:, 2].min(), verts[:, 2].max()
print(f"Z range: {z_min:.3f} to {z_max:.3f}")

# Find hand tips (|x| maximum)
right_hand_idx = np.argmin(verts[:, 0]) # min X (Right side in Blender)
left_hand_idx = np.argmax(verts[:, 0])  # max X (Left side in Blender)
print(f"Left hand tip (+X): {verts[left_hand_idx]}")
print(f"Right hand tip (-X): {verts[right_hand_idx]}")

# Foot bottoms (min Z, separated by X)
feet_verts = verts[verts[:, 2] < 0.05]
left_foot = feet_verts[feet_verts[:, 0] > 0.02]
right_foot = feet_verts[feet_verts[:, 0] < -0.02]
print(f"Left foot centroid: {left_foot.mean(axis=0)}")
print(f"Right foot centroid: {right_foot.mean(axis=0)}")

# Torso (Z between 0.25 and 0.50, |X| < 0.10)
torso = verts[(verts[:, 2] >= 0.25) & (verts[:, 2] <= 0.50) & (np.abs(verts[:, 0]) < 0.10)]
print(f"Torso Z range: {torso[:, 2].min():.3f} to {torso[:, 2].max():.3f}, center Y: {torso[:, 1].mean():.3f}")

# Neck/Head base (Z around 0.50 to 0.55)
neck = verts[(verts[:, 2] >= 0.50) & (verts[:, 2] <= 0.55) & (np.abs(verts[:, 0]) < 0.08)]
print(f"Neck centroid: {neck.mean(axis=0)}")

# Head center (Z around 0.60 to 0.85)
head = verts[(verts[:, 2] >= 0.58) & (verts[:, 2] <= 0.90) & (np.abs(verts[:, 0]) < 0.15)]
print(f"Head centroid: {head.mean(axis=0)}")
