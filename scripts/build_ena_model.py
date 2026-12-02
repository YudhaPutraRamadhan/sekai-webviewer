import bpy
import os

bpy.ops.wm.read_factory_settings(use_empty=True)

base_dir = r"D:/Project Gabut/Data Mining"
body_dir = os.path.join(base_dir, "output/all_units_3d/Costumes_Body/Costume_0908_ladies_m")
face_dir = os.path.join(base_dir, "output/all_units_3d/Nightcord_25ji/Ena_Shinonome/Face_Hair_0937")

out_blend = os.path.join(base_dir, "output/Ena_Shinonome_Full.blend")
out_glb = os.path.join(base_dir, "output/Ena_Shinonome_Full.glb")
out_render = os.path.join(base_dir, "output/Ena_Shinonome_Preview.png")

def create_material(name, diffuse_tex=None, is_alpha=False):
    mat = bpy.data.materials.new(name=name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new(type='ShaderNodeOutputMaterial')
    bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = 0.8
    links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    
    if diffuse_tex and os.path.exists(diffuse_tex):
        tex_node = nodes.new(type='ShaderNodeTexImage')
        tex_node.image = bpy.data.images.load(os.path.abspath(diffuse_tex))
        links.new(tex_node.outputs['Color'], bsdf.inputs['Base Color'])
        if is_alpha:
            links.new(tex_node.outputs['Alpha'], bsdf.inputs['Alpha'])
            mat.blend_method = 'BLEND'
            if hasattr(mat, 'shadow_method'):
                mat.shadow_method = 'HASHED'
    return mat

def import_obj(filepath):
    abs_path = os.path.abspath(filepath)
    try:
        bpy.ops.wm.obj_import(filepath=abs_path)
    except Exception:
        bpy.ops.import_scene.obj(filepath=abs_path)
    return bpy.context.selected_objects

# 1. Import Body
print("Importing Body...")
body_objs = import_obj(os.path.join(body_dir, "Body.obj"))
bpy.ops.object.select_all(action='DESELECT')
for obj in body_objs:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body_objs[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

body_tex = os.path.join(body_dir, "tex_bdy_COM_907_01_C.png")
mat_body = create_material("Mat_Body", body_tex)
for obj in body_objs:
    obj.data.materials.clear()
    obj.data.materials.append(mat_body)

# Calculate neck height:
neck_z = max(v.co.z for v in body_objs[0].data.vertices)
print(f"Top of body mesh: Z={neck_z:.4f}")

# Target offset in world coordinates
# Neck rim top is at ~0.835, chin at 0.034 -> lift by 0.775m
HEAD_LIFT_Z = 0.776
HEAD_LIFT_Y = -0.015

head_parts = []

# 2. Import Hair
print("Importing Hair...")
hair_objs = import_obj(os.path.join(face_dir, "Hair.obj"))
chr_tex = os.path.join(face_dir, "tex_chr_SCL_C_936_C.png")
mat_hair = create_material("Mat_Hair", chr_tex)
for obj in hair_objs:
    obj.data.materials.clear()
    obj.data.materials.append(mat_hair)
head_parts.extend(hair_objs)

# 3. Import Acc
print("Importing Accessory...")
acc_objs = import_obj(os.path.join(face_dir, "Acc.obj"))
acc_tex = os.path.join(face_dir, "tex_acc_SCL_C_936_01_C.png")
mat_acc = create_material("Mat_Acc", acc_tex)
for obj in acc_objs:
    obj.data.materials.clear()
    obj.data.materials.append(mat_acc)
head_parts.extend(acc_objs)

# 4. Import Face
print("Importing Face...")
face_objs = import_obj(os.path.join(face_dir, "Face.obj"))
eye_tex = os.path.join(face_dir, "tex_eye_SCL_C_00_C.png")
ehl_tex = os.path.join(face_dir, "tex_ehl_SCL_C_00_C.png")

mat_face = create_material("Mat_Face", chr_tex)
mat_eye = create_material("Mat_Eye", eye_tex, is_alpha=True)
mat_ehl = create_material("Mat_EyeHighlight", ehl_tex, is_alpha=True)

for obj in face_objs:
    obj.data.materials.clear()
    name_l = obj.name.lower()
    if '1' in name_l:
        obj.data.materials.append(mat_eye)
    elif '2' in name_l:
        obj.data.materials.append(mat_ehl)
    else:
        obj.data.materials.append(mat_face)
head_parts.extend(face_objs)

# Apply rotation to all head parts first so local axes align with world axes
bpy.ops.object.select_all(action='DESELECT')
for obj in head_parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = head_parts[0]
bpy.ops.object.transform_apply(rotation=True, scale=True)

# Now move them in world space (Z is UP!)
for obj in head_parts:
    obj.location.x += 0.0
    obj.location.y += HEAD_LIFT_Y
    obj.location.z += HEAD_LIFT_Z

# Apply location so all vertices are permanently in place
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# Print bounds of everything
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        z_min = min(v.co.z for v in obj.data.vertices)
        z_max = max(v.co.z for v in obj.data.vertices)
        y_min = min(v.co.y for v in obj.data.vertices)
        y_max = max(v.co.y for v in obj.data.vertices)
        print(f"Mesh '{obj.name}': Y=[{y_min:.3f}, {y_max:.3f}], Z=[{z_min:.3f}, {z_max:.3f}]")

# Set up Camera and Lighting
cam_data = bpy.data.cameras.new("Camera")
cam_obj = bpy.data.objects.new("Camera", cam_data)
bpy.context.collection.objects.link(cam_obj)
# Center camera on the character (character is ~1.0m tall, from 0 to 1.0m)
cam_obj.location = (0.0, -1.8, 0.6)
cam_obj.rotation_euler = (1.5708, 0, 0) # 90 deg X looking forward
cam_data.lens = 45
bpy.context.scene.camera = cam_obj

# Sun light
light_data = bpy.data.lights.new("Sun", type='SUN')
light_data.energy = 3.5
light_obj = bpy.data.objects.new("Sun", light_data)
bpy.context.collection.objects.link(light_obj)
light_obj.location = (1.5, -2.0, 2.5)
light_obj.rotation_euler = (0.785, 0.3, 0.3)

fill_data = bpy.data.lights.new("FillSun", type='SUN')
fill_data.energy = 2.0
fill_obj = bpy.data.objects.new("FillSun", fill_data)
bpy.context.collection.objects.link(fill_obj)
fill_obj.location = (-1.5, -1.5, 1.5)
fill_obj.rotation_euler = (0.785, -0.3, -0.3)

bpy.context.scene.render.resolution_x = 900
bpy.context.scene.render.resolution_y = 1200
bpy.context.scene.render.filepath = os.path.abspath(out_render)
bpy.context.scene.render.image_settings.file_format = 'PNG'

print("Rendering preview image...")
bpy.ops.render.render(write_still=True)

print("Saving .blend project...")
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out_blend))

print("Exporting ready-to-view .glb...")
bpy.ops.export_scene.gltf(
    filepath=os.path.abspath(out_glb),
    export_format='GLB',
    use_selection=False,
    export_apply=True
)

print("\nSUCCESS: ENA FULLY ASSEMBLED AND SAVED!")
