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
for pb in arm_obj.pose.bones:
    pb.rotation_mode = 'XYZ'

pb_r_arm = arm_obj.pose.bones['RightArm']
pb_r_fore = arm_obj.pose.bones['RightForeArm']
pb_r_hand = arm_obj.pose.bones['RightHand']
pb_head = arm_obj.pose.bones['Head']

pb_r_arm.rotation_euler = mathutils.Euler((math.radians(-10), math.radians(10), math.radians(-30)), 'XYZ')
pb_r_fore.rotation_euler = mathutils.Euler((math.radians(65), 0, math.radians(-30)), 'XYZ')
pb_head.rotation_euler = mathutils.Euler((math.radians(-5), math.radians(-8), math.radians(5)), 'XYZ')
bpy.context.view_layer.update()
print("Thinking RightHand head:", pb_r_hand.head, "tail:", pb_r_hand.tail)
