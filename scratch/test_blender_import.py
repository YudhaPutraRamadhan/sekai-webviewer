import bpy
import mathutils

# Clear existing objects
bpy.ops.wm.read_factory_settings(use_empty=True)

# Import Kanade GLB
glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki.glb"
bpy.ops.import_scene.gltf(filepath=glb_path)

print("Imported objects in Blender:")
for obj in bpy.data.objects:
    print(f"  Name: {obj.name}, Type: {obj.type}, Location: {obj.location}")
    if obj.type == 'MESH':
        bbox = [obj.matrix_world @ mathutils.Vector(corner) for corner in obj.bound_box]
        min_z = min(v.z for v in bbox)
        max_z = max(v.z for v in bbox)
        min_x = min(v.x for v in bbox)
        max_x = max(v.x for v in bbox)
        min_y = min(v.y for v in bbox)
        max_y = max(v.y for v in bbox)
        print(f"    BBox Z: [{min_z:.3f}, {max_z:.3f}], X: [{min_x:.3f}, {max_x:.3f}], Y: [{min_y:.3f}, {max_y:.3f}]")
