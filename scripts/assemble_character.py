import bpy
import os
import sys
import glob
import argparse

def parse_args():
    # Blender passes arguments after '--'
    argv = sys.argv
    if '--' in argv:
        argv = argv[argv.index('--') + 1:]
    else:
        argv = []
        
    parser = argparse.ArgumentParser(description="Assemble Project SEKAI 3D character parts into a single GLB")
    parser.add_argument("--body_dir", required=True, help="Folder containing Body.obj and tex_bdy_*.png")
    parser.add_argument("--face_dir", required=True, help="Folder containing Face.obj, Hair.obj, Acc.obj, textures")
    parser.add_argument("--out_glb", required=True, help="Output .glb filepath")
    parser.add_argument("--out_blend", default=None, help="Optional output .blend filepath")
    parser.add_argument("--out_preview", default=None, help="Optional output .png preview render")
    return parser.parse_args(argv)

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

def find_file(folder, pattern):
    matches = glob.glob(os.path.join(folder, pattern))
    return matches[0] if matches else None

def main():
    args = parse_args()
    
    bpy.ops.wm.read_factory_settings(use_empty=True)
    
    body_dir = os.path.abspath(args.body_dir)
    face_dir = os.path.abspath(args.face_dir)
    
    print(f"--- Assembling Character ---")
    print(f"Body: {body_dir}")
    print(f"Face: {face_dir}")
    
    # Textures lookup
    body_tex = find_file(body_dir, "tex_bdy_*.png")
    chr_tex = find_file(face_dir, "tex_chr_*.png")
    acc_tex = find_file(face_dir, "tex_acc_*.png")
    eye_tex = find_file(face_dir, "tex_eye_*.png")
    ehl_tex = find_file(face_dir, "tex_ehl_*.png")
    
    # 1. Import Body
    body_obj_path = os.path.join(body_dir, "Body.obj")
    if not os.path.exists(body_obj_path):
        raise FileNotFoundError(f"Body.obj not found in {body_dir}")
        
    print("Importing Body...")
    body_objs = import_obj(body_obj_path)
    bpy.ops.object.select_all(action='DESELECT')
    for o in body_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body_objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    mat_body = create_material("Mat_Body", body_tex)
    for o in body_objs:
        o.data.materials.clear()
        o.data.materials.append(mat_body)
        
    # Calculate Neck height
    neck_z = max(v.co.z for v in body_objs[0].data.vertices)
    print(f"Detected Neck Height: Z = {neck_z:.4f}m")
    
    # 2. Import Head parts
    head_parts = []
    
    # Hair
    hair_obj_path = os.path.join(face_dir, "Hair.obj")
    if os.path.exists(hair_obj_path):
        print("Importing Hair...")
        hair_objs = import_obj(hair_obj_path)
        mat_hair = create_material("Mat_Hair", chr_tex)
        for o in hair_objs:
            o.data.materials.clear()
            o.data.materials.append(mat_hair)
        head_parts.extend(hair_objs)
        
    # Acc
    acc_obj_path = os.path.join(face_dir, "Acc.obj")
    if os.path.exists(acc_obj_path):
        print("Importing Accessory...")
        acc_objs = import_obj(acc_obj_path)
        mat_acc = create_material("Mat_Acc", acc_tex)
        for o in acc_objs:
            o.data.materials.clear()
            o.data.materials.append(mat_acc)
        head_parts.extend(acc_objs)
        
    # Face
    face_obj_path = os.path.join(face_dir, "Face.obj")
    if os.path.exists(face_obj_path):
        print("Importing Face...")
        face_objs = import_obj(face_obj_path)
        mat_face = create_material("Mat_Face", chr_tex)
        mat_eye = create_material("Mat_Eye", eye_tex, is_alpha=True)
        mat_ehl = create_material("Mat_EyeHighlight", ehl_tex, is_alpha=True)
        for o in face_objs:
            o.data.materials.clear()
            name_l = o.name.lower()
            if '1' in name_l:
                o.data.materials.append(mat_eye)
            elif '2' in name_l:
                o.data.materials.append(mat_ehl)
            else:
                o.data.materials.append(mat_face)
        head_parts.extend(face_objs)
        
    # Align head parts rotation to world
    bpy.ops.object.select_all(action='DESELECT')
    for o in head_parts:
        o.select_set(True)
    if head_parts:
        bpy.context.view_layer.objects.active = head_parts[0]
        bpy.ops.object.transform_apply(rotation=True, scale=True)
        
    # Apply Head translation offset
    # Top neck is around 0.835m, Face chin starts around 0.034m -> lift by ~0.776m
    head_lift_z = neck_z - 0.0592
    head_lift_y = -0.015
    
    for o in head_parts:
        o.location.y += head_lift_y
        o.location.z += head_lift_z
        
    # Apply all transforms for clean export
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    # Save .blend if requested
    if args.out_blend:
        os.makedirs(os.path.dirname(os.path.abspath(args.out_blend)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.out_blend))
        print(f"Saved Blend: {args.out_blend}")
        
    # Render preview if requested
    if args.out_preview:
        os.makedirs(os.path.dirname(os.path.abspath(args.out_preview)), exist_ok=True)
        cam_data = bpy.data.cameras.new("Camera")
        cam_obj = bpy.data.objects.new("Camera", cam_data)
        bpy.context.collection.objects.link(cam_obj)
        cam_obj.location = (0.0, -1.8, 0.6)
        cam_obj.rotation_euler = (1.5708, 0, 0)
        cam_data.lens = 45
        bpy.context.scene.camera = cam_obj
        
        # Ambient world lighting for smooth anime shading without dark shadows
        if bpy.context.scene.world and bpy.context.scene.world.node_tree:
            bg_node = bpy.context.scene.world.node_tree.nodes.get("Background")
            if bg_node:
                bg_node.inputs['Color'].default_value = (0.5, 0.5, 0.5, 1.0)
                bg_node.inputs['Strength'].default_value = 1.0
                
        light_data = bpy.data.lights.new("Sun", type='SUN')
        light_data.energy = 2.5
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
        bpy.context.scene.render.filepath = os.path.abspath(args.out_preview)
        bpy.context.scene.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        print(f"Saved Preview: {args.out_preview}")
        
    # Export GLB
    os.makedirs(os.path.dirname(os.path.abspath(args.out_glb)), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(args.out_glb),
        export_format='GLB',
        use_selection=False,
        export_apply=True
    )
    print(f"SUCCESS: Exported {args.out_glb}")

if __name__ == "__main__":
    main()
