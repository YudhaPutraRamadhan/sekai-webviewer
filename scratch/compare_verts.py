import json, trimesh, numpy as np

with open(r"d:\Project Gabut\Data Mining\scratch\blender_body_verts.json", "r") as f:
    blender_verts = np.array(json.load(f))

glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
scene = trimesh.load(glb_path)
trimesh_verts = scene.geometry['body'].vertices

# Convert blender verts (where Z is up, -Y is forward) to trimesh (where Y is up, Z is forward)
# In GLTF: x=blender_x, y=blender_z, z=-blender_y
converted_blender = np.zeros_like(blender_verts)
converted_blender[:, 0] = blender_verts[:, 0]
converted_blender[:, 1] = blender_verts[:, 2]
converted_blender[:, 2] = -blender_verts[:, 1]

diff = np.abs(trimesh_verts - converted_blender)
print(f"Max diff: {diff.max()}")

mismatches = np.where(diff.max(axis=1) > 0.001)[0]
print(f"Mismatches: {len(mismatches)}")
if len(mismatches) > 0:
    print(f"First 5 trimesh: {trimesh_verts[mismatches[:5]]}")
    print(f"First 5 blender: {converted_blender[mismatches[:5]]}")
