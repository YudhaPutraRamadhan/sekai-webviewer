import bpy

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

act1 = bpy.data.actions.new("Idle")
slot1 = act1.slots.new(name="Armature", id_type='OBJECT')

arm_obj.animation_data_create()
track1 = arm_obj.animation_data.nla_tracks.new()
strip1 = track1.strips.new("Idle", 0, act1)
print("Strip attrs:", [a for a in dir(strip1) if 'slot' in a])
strip1.action_slot = slot1
print("Assigned slot1 successfully!")

test_glb = r"d:\Project Gabut\Data Mining\scratch\test_multi_anim.glb"
bpy.ops.export_scene.gltf(filepath=test_glb, export_format='GLB', export_animations=True)
print("Export succeeded!")
