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

arm_obj.animation_data_create()

for anim_name in ["Idle", "Wave", "Thinking", "Bow", "Joy", "TPose"]:
    act = bpy.data.actions.new(anim_name)
    slot = act.slots.new(name="Armature", id_type='OBJECT')
    track = arm_obj.animation_data.nla_tracks.new()
    track.name = f"{anim_name}_Track"
    strip = track.strips.new(anim_name, 0, act)
    strip.action_slot = slot

test_glb = r"d:\Project Gabut\Data Mining\scratch\test_multi_export.glb"
bpy.ops.export_scene.gltf(filepath=test_glb, export_format='GLB', export_animations=True)
print("Export complete.")
