import bpy, json

glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb_path)
body = bpy.data.objects['body']
verts = [[float(v.co.x), float(v.co.y), float(v.co.z)] for v in body.data.vertices]

with open(r"d:\Project Gabut\Data Mining\scratch\blender_body_verts.json", "w") as f:
    json.dump(verts, f)
print(f"Exported {len(verts)} vertices from Blender.")
