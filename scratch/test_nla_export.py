import bpy, math, mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
arm_data = bpy.data.armatures.new("Armature")
arm_obj = bpy.data.objects.new("Armature", arm_data)
bpy.context.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='EDIT')

b = arm_obj.data.edit_bones.new("Bone")
b.head = (0, 0, 0)
b.tail = (0, 0, 1)

bpy.ops.object.mode_set(mode='OBJECT')

# Create Action 1
act1 = bpy.data.actions.new("Idle")
arm_obj.animation_data_create()
arm_obj.animation_data.action = act1
track1 = arm_obj.animation_data.nla_tracks.new()
track1.name = "Idle_Track"
track1.strips.new("Idle", 0, act1)

# Create Action 2
act2 = bpy.data.actions.new("Wave")
arm_obj.animation_data.action = act2
track2 = arm_obj.animation_data.nla_tracks.new()
track2.name = "Wave_Track"
track2.strips.new("Wave", 0, act2)

test_glb = r"d:\Project Gabut\Data Mining\scratch\test_multi_anim.glb"
bpy.ops.export_scene.gltf(filepath=test_glb, export_format='GLB', export_animations=True)

import trimesh
scene = trimesh.load(test_glb)
# Check if animations exist
print("Exported successfully.")
