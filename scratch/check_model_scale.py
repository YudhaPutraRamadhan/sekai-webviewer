import trimesh

mesh = trimesh.load('web_viewer/models/MySEKAI/Nightcord_25ji/Kanade_Yoisaki.glb')
bounds = mesh.bounds
extents = mesh.extents
print("Bounds:", bounds)
print("Extents (size):", extents)
