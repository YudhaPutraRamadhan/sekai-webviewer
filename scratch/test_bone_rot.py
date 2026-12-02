import bpy, json, math, mathutils

json_path = r"D:\Project Gabut\Data Mining\scratch\kanade_full_rig_data.json"
with open(json_path, 'r') as f:
    rig_data = json.load(f)

bone_positions = rig_data['bone_positions_blender']
bone_parents = rig_data['bone_parents']
bone_names = rig_data['bone_names']

bpy.ops.wm.read_factory_settings(use_empty=True)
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
for name in bone_names:
    b = edit_bones.new(name)
    b.head = mathutils.Vector(bone_positions[name])
    b.tail = b.head + mathutils.Vector((0, 0, 0.05))
    created_bones[name] = b

for i, name in enumerate(bone_names):
    b = created_bones[name]
    pname = bone_parents[i]
    if pname in created_bones:
        b.parent = created_bones[pname]

for name, b in created_bones.items():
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

bpy.ops.object.mode_set(mode='POSE')
pb_l = arm_obj.pose.bones['LeftArm']
pb_r = arm_obj.pose.bones['RightArm']
pb_fore_l = arm_obj.pose.bones['LeftForeArm']
pb_fore_r = arm_obj.pose.bones['RightForeArm']
pb_hand_l = arm_obj.pose.bones['LeftHand']
pb_hand_r = arm_obj.pose.bones['RightHand']

pb_l.rotation_mode = 'XYZ'
pb_r.rotation_mode = 'XYZ'
pb_fore_l.rotation_mode = 'XYZ'
pb_fore_r.rotation_mode = 'XYZ'

# Let's test a natural arm drop:
# Arms down by sides:
# In rest pose: LeftArm tail is at X=0.1288, ForeArm tail is at X=0.2240 (reaching out horizontally).
# If we lower arms by ~50 deg:
# When LeftArm rot X = -50 deg:
pb_l.rotation_euler = mathutils.Euler((math.radians(-52), 0, math.radians(-5)), 'XYZ')
pb_fore_l.rotation_euler = mathutils.Euler((math.radians(-15), 0, math.radians(-10)), 'XYZ')

pb_r.rotation_euler = mathutils.Euler((math.radians(-52), 0, math.radians(5)), 'XYZ')
pb_fore_r.rotation_euler = mathutils.Euler((math.radians(-15), 0, math.radians(10)), 'XYZ')

bpy.context.view_layer.update()
print(f"Posed LeftHand head: {pb_hand_l.head}, tail: {pb_hand_l.tail}")
print(f"Posed RightHand head: {pb_hand_r.head}, tail: {pb_hand_r.tail}")
