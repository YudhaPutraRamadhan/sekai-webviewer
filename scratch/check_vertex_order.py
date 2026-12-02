import bpy, trimesh, numpy as np

glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"

# Trimesh
scene = trimesh.load(glb_path)
trimesh_verts = scene.geometry['body'].vertices

# Blender
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb_path)
body = bpy.data.objects['body']
blender_verts = np.array([v.co for v in body.data.vertices])

print(f"Trimesh verts shape: {trimesh_verts.shape}")
print(f"Blender verts shape: {blender_verts.shape}")

# Convert blender verts (where Z is up, -Y is forward) to trimesh (where Y is up, Z is forward)
# In GLTF: x=blender_x, y=blender_z, z=-blender_y
converted_blender = np.zeros_like(blender_verts)
converted_blender[:, 0] = blender_verts[:, 0]
converted_blender[:, 1] = blender_verts[:, 2]
converted_blender[:, 2] = -blender_verts[:, 1]

diff = np.abs(trimesh_verts - converted_blender)
print(f"Max diff between trimesh and converted blender: {diff.max()}")

# Check if individual vertices match index-by-index
mismatches = np.where(diff.max(axis=1) > 0.001)[0]
print(f"Number of index mismatches: {len(mismatches)}")
if len(mismatches) > 0:
    print(f"First 10 mismatches: {mismatches[:10]}")
