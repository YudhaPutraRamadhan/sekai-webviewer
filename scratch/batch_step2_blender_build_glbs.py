import json
import math
import bpy
import mathutils

characters = [
    {
        'name': 'Mafuyu_Asahina',
        'json_path': r"D:\Project Gabut\Data Mining\scratch\mafuyu_full_rig_data.json",
        'glb_in': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Mafuyu_Asahina_static_backup.glb",
        'glb_out': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Mafuyu_Asahina.glb",
    },
    {
        'name': 'Ena_Shinonome',
        'json_path': r"D:\Project Gabut\Data Mining\scratch\ena_full_rig_data.json",
        'glb_in': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Ena_Shinonome_static_backup.glb",
        'glb_out': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Ena_Shinonome.glb",
    },
    {
        'name': 'Mizuki_Akiyama',
        'json_path': r"D:\Project Gabut\Data Mining\scratch\mizuki_full_rig_data.json",
        'glb_in': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Mizuki_Akiyama_static_backup.glb",
        'glb_out': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Mizuki_Akiyama.glb",
    },
    {
        'name': 'Hatsune_Miku_25ji',
        'json_path': r"D:\Project Gabut\Data Mining\scratch\miku25_full_rig_data.json",
        'glb_in': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Hatsune_Miku_25ji_static_backup.glb",
        'glb_out': r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Hatsune_Miku_25ji.glb",
    }
]

for char in characters:
    name = char['name']
    print(f"\n==================== BLENDER RIGGING {name} ====================")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    
    with open(char['json_path'], 'r') as f:
        rig_data = json.load(f)
        
    bone_names = rig_data['bone_names']
    bone_parents = rig_data['bone_parents']
    bone_positions = rig_data['bone_positions_blender']
    vertex_weights = rig_data['vertex_weights']
    
    # Import static backup GLB
    bpy.ops.import_scene.gltf(filepath=char['glb_in'])
    body = bpy.data.objects['body']
    face = bpy.data.objects.get('face')
    mouth = bpy.data.objects.get('mouth')
    
    # Create Armature
    arm_data = bpy.data.armatures.new("Armature")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')
    
    edit_bones = arm_obj.data.edit_bones
    root_b = edit_bones.new("Root")
    root_b.head = mathutils.Vector((0, 0, 0))
    root_b.tail = mathutils.Vector((0, 0, 0.1))
    
    created_bones = {"Root": root_b}
    for b_name in bone_names:
        b = edit_bones.new(b_name)
        pos = bone_positions[b_name]
        b.head = mathutils.Vector(pos)
        b.tail = b.head + mathutils.Vector((0, 0, 0.05))
        created_bones[b_name] = b
        
    for i, b_name in enumerate(bone_names):
        b = created_bones[b_name]
        p_name = bone_parents[i]
        if p_name in created_bones:
            b.parent = created_bones[p_name]
            
    # Adjust tails towards children
    for b_name, b in created_bones.items():
        if len(b.children) == 1:
            child_head = b.children[0].head
            if (child_head - b.head).length > 0.005:
                b.tail = child_head
        elif len(b.children) > 1:
            avg_head = mathutils.Vector((0, 0, 0))
            for c in b.children:
                avg_head += c.head
            avg_head /= len(b.children)
            if (avg_head - b.head).length > 0.005:
                b.tail = avg_head
                
    if "Head" in created_bones:
        created_bones["Head"].tail = created_bones["Head"].head + mathutils.Vector((0, 0, 0.25))
    if "LeftHand" in created_bones:
        created_bones["LeftHand"].tail = created_bones["LeftHand"].head + mathutils.Vector((0.05, 0, 0))
    if "RightHand" in created_bones:
        created_bones["RightHand"].tail = created_bones["RightHand"].head + mathutils.Vector((-0.05, 0, 0))
        
    bpy.ops.object.mode_set(mode='OBJECT')
    print(f"Created {len(arm_obj.data.bones)} bones for {name}.")
    
    # Assign vertex weights to body
    v_groups = {}
    for b_name in bone_names:
        v_groups[b_name] = body.vertex_groups.new(name=b_name)
        
    bone_to_verts = {b_name: ([], []) for b_name in bone_names}
    for v_idx, w_dict in enumerate(vertex_weights):
        for b_name, weight in w_dict.items():
            if b_name in bone_to_verts:
                bone_to_verts[b_name][0].append(v_idx)
                bone_to_verts[b_name][1].append(weight)
                
    for b_name, (v_list, w_list) in bone_to_verts.items():
        if v_list:
            vg = v_groups[b_name]
            for v_i, w in zip(v_list, w_list):
                vg.add([v_i], w, 'REPLACE')
                
    mod_body = body.modifiers.new(name="Armature", type='ARMATURE')
    mod_body.object = arm_obj
    body.parent = arm_obj
    
    # Face & mouth rigid binding to Head
    for mesh_obj in [face, mouth]:
        if mesh_obj is not None:
            vg = mesh_obj.vertex_groups.new(name="Head")
            all_verts = [v.index for v in mesh_obj.data.vertices]
            vg.add(all_verts, 1.0, 'REPLACE')
            mod = mesh_obj.modifiers.new(name="Armature", type='ARMATURE')
            mod.object = arm_obj
            mesh_obj.parent = arm_obj
            
    # Animations
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='POSE')
    
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'XYZ'
        
    arm_obj.animation_data_create()
    
    def reset_pose():
        for pb in arm_obj.pose.bones:
            pb.location = mathutils.Vector((0, 0, 0))
            pb.rotation_euler = mathutils.Euler((0, 0, 0), 'XYZ')
            pb.scale = mathutils.Vector((1, 1, 1))
            
    # Find hair bones for gentle sway
    hair_bones = [b_name for b_name in bone_names if 'hair' in b_name.lower() and ('01' in b_name or 'top' in b_name.lower())]
    
    # Action 1: Idle (Santai)
    reset_pose()
    act_idle = bpy.data.actions.new(name="Idle")
    slot_idle = act_idle.slots.new(name="Armature", id_type='OBJECT')
    arm_obj.animation_data.action = act_idle
    
    fps = 30
    total_frames = 90
    for frame in [0, 15, 30, 45, 60, 75, 90]:
        bpy.context.scene.frame_set(frame)
        breath = (1.0 - math.cos((frame / total_frames) * 2 * math.pi)) * 0.5
        
        pb_hips = arm_obj.pose.bones.get('Hips')
        if pb_hips:
            pb_hips.location = mathutils.Vector((0, 0, breath * 0.0025))
            pb_hips.keyframe_insert(data_path="location", frame=frame)
            
        pb_spine1 = arm_obj.pose.bones.get('Spine1')
        if pb_spine1:
            pb_spine1.rotation_euler = mathutils.Euler((math.radians(breath * 1.0), 0, 0), 'XYZ')
            pb_spine1.keyframe_insert(data_path="rotation_euler", frame=frame)
            
        pb_head = arm_obj.pose.bones.get('Head')
        if pb_head:
            pb_head.rotation_euler = mathutils.Euler((math.radians(-breath * 0.7), 0, 0), 'XYZ')
            pb_head.keyframe_insert(data_path="rotation_euler", frame=frame)
            
        pb_arm_l = arm_obj.pose.bones.get('LeftArm')
        if pb_arm_l:
            pb_arm_l.rotation_euler = mathutils.Euler((math.radians(-52 + breath * 1.5), 0, math.radians(-4)), 'XYZ')
            pb_arm_l.keyframe_insert(data_path="rotation_euler", frame=frame)
            
        pb_fore_l = arm_obj.pose.bones.get('LeftForeArm')
        if pb_fore_l:
            pb_fore_l.rotation_euler = mathutils.Euler((math.radians(-14 + breath * 0.6), 0, math.radians(-8)), 'XYZ')
            pb_fore_l.keyframe_insert(data_path="rotation_euler", frame=frame)
            
        pb_arm_r = arm_obj.pose.bones.get('RightArm')
        if pb_arm_r:
            pb_arm_r.rotation_euler = mathutils.Euler((math.radians(-52 + breath * 1.5), 0, math.radians(4)), 'XYZ')
            pb_arm_r.keyframe_insert(data_path="rotation_euler", frame=frame)
            
        pb_fore_r = arm_obj.pose.bones.get('RightForeArm')
        if pb_fore_r:
            pb_fore_r.rotation_euler = mathutils.Euler((math.radians(-14 + breath * 0.6), 0, math.radians(8)), 'XYZ')
            pb_fore_r.keyframe_insert(data_path="rotation_euler", frame=frame)
            
        for h_name in hair_bones:
            pb_h = arm_obj.pose.bones.get(h_name)
            if pb_h:
                pb_h.rotation_euler = mathutils.Euler((math.radians(-breath * 1.5), 0, 0), 'XYZ')
                pb_h.keyframe_insert(data_path="rotation_euler", frame=frame)
                
    track_idle = arm_obj.animation_data.nla_tracks.new()
    track_idle.name = "Track_Idle"
    strip_idle = track_idle.strips.new("Idle", 0, act_idle)
    strip_idle.action_slot = slot_idle
    
    # Action 2: TPose
    reset_pose()
    act_tpose = bpy.data.actions.new(name="TPose")
    slot_tpose = act_tpose.slots.new(name="Armature", id_type='OBJECT')
    arm_obj.animation_data.action = act_tpose
    bpy.context.scene.frame_set(0)
    for pb in arm_obj.pose.bones:
        pb.location = mathutils.Vector((0, 0, 0))
        pb.rotation_euler = mathutils.Euler((0, 0, 0), 'XYZ')
        pb.keyframe_insert(data_path="rotation_euler", frame=0)
        
    track_tpose = arm_obj.animation_data.nla_tracks.new()
    track_tpose.name = "Track_TPose"
    strip_tpose = track_tpose.strips.new("TPose", 0, act_tpose)
    strip_tpose.action_slot = slot_tpose
    
    arm_obj.animation_data.action = act_idle
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Export GLB
    bpy.ops.object.select_all(action='DESELECT')
    arm_obj.select_set(True)
    body.select_set(True)
    if face: face.select_set(True)
    if mouth: mouth.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    
    bpy.ops.export_scene.gltf(
        filepath=char['glb_out'],
        export_format='GLB',
        use_selection=True,
        export_animations=True,
        export_skins=True,
        export_morph=True,
        export_all_influences=False,
        export_def_bones=True
    )
    print(f"Successfully exported {name} to {char['glb_out']}")

print("\n--- ALL NIGHTCORD AT 25:00 MODELS RIGGED & ANIMATED SUCCESSFULLY! ---")
