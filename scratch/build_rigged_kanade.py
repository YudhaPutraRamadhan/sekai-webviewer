import bpy
import math
import mathutils

# Reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Import original Kanade GLB
glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki.glb"
bpy.ops.import_scene.gltf(filepath=glb_path)

body = bpy.data.objects.get('body')
face = bpy.data.objects.get('face')
mouth = bpy.data.objects.get('mouth')

print(f"Loaded objects: body={body is not None}, face={face is not None}, mouth={mouth is not None}")

# 2. Create Armature
arm_data = bpy.data.armatures.new("Armature")
arm_data.show_axes = True
arm_obj = bpy.data.objects.new("Armature", arm_data)
bpy.context.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='EDIT')

edit_bones = arm_obj.data.edit_bones

# Helper to create bone
def make_bone(name, head, tail, parent_name=None):
    b = edit_bones.new(name)
    b.head = mathutils.Vector(head)
    b.tail = mathutils.Vector(tail)
    if parent_name:
        b.parent = edit_bones[parent_name]
    return b

# Spine & Head hierarchy
root = make_bone("Root", (0, 0, 0), (0, 0, 0.10))
hips = make_bone("Hips", (0, 0, 0.25), (0, 0, 0.35), "Root")
spine = make_bone("Spine", (0, 0, 0.35), (0, 0, 0.44), "Hips")
chest = make_bone("Chest", (0, 0, 0.44), (0, 0, 0.51), "Spine")
neck = make_bone("Neck", (0, 0, 0.51), (0, 0, 0.56), "Chest")
head = make_bone("Head", (0, 0, 0.56), (0, 0, 0.85), "Neck")

# Left Arm (in Blender, +X is Left side of character, hands at Z ~ 0.45)
shoulder_l = make_bone("Shoulder.L", (0.04, 0, 0.47), (0.09, 0, 0.46), "Chest")
arm_l = make_bone("UpperArm.L", (0.09, 0, 0.46), (0.20, 0, 0.45), "Shoulder_L" if "Shoulder_L" in edit_bones else "Shoulder.L")
forearm_l = make_bone("LowerArm.L", (0.20, 0, 0.45), (0.28, 0, 0.44), "UpperArm.L")
hand_l = make_bone("Hand.L", (0.28, 0, 0.44), (0.33, 0, 0.44), "LowerArm.L")

# Right Arm (-X side)
shoulder_r = make_bone("Shoulder.R", (-0.04, 0, 0.47), (-0.09, 0, 0.46), "Chest")
arm_r = make_bone("UpperArm.R", (-0.09, 0, 0.46), (-0.20, 0, 0.45), "Shoulder.R")
forearm_r = make_bone("LowerArm.R", (-0.20, 0, 0.45), (-0.28, 0, 0.44), "UpperArm.R")
hand_r = make_bone("Hand.R", (-0.28, 0, 0.44), (-0.33, 0, 0.44), "LowerArm.R")

# Legs
upleg_l = make_bone("UpperLeg.L", (0.06, 0, 0.24), (0.06, 0, 0.12), "Hips")
leg_l = make_bone("LowerLeg.L", (0.06, 0, 0.12), (0.06, 0, 0.03), "UpperLeg.L")
foot_l = make_bone("Foot.L", (0.06, 0, 0.03), (0.06, -0.06, 0.01), "LowerLeg.L")

upleg_r = make_bone("UpperLeg.R", (-0.06, 0, 0.24), (-0.06, 0, 0.12), "Hips")
leg_r = make_bone("LowerLeg.R", (-0.06, 0, 0.12), (-0.06, 0, 0.03), "UpperLeg.R")
foot_r = make_bone("Foot.R", (-0.06, 0, 0.03), (-0.06, -0.06, 0.01), "LowerLeg.R")

bpy.ops.object.mode_set(mode='OBJECT')
print("Armature created with", len(arm_obj.data.bones), "bones.")

# 3. Parent body with Automatic Weights
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print("Body parented to Armature with AUTO weights.")

# 4. Attach face and mouth to Head bone
for mesh_obj in [face, mouth]:
    if mesh_obj is not None:
        bpy.ops.object.select_all(action='DESELECT')
        mesh_obj.select_set(True)
        arm_obj.select_set(True)
        bpy.context.view_layer.objects.active = arm_obj
        # Parent to Armature with empty groups
        bpy.ops.object.parent_set(type='ARMATURE_NAME')
        # Assign 100% weight to Head group
        vg = mesh_obj.vertex_groups.get("Head")
        if not vg:
            vg = mesh_obj.vertex_groups.new(name="Head")
        vert_indices = [v.index for v in mesh_obj.data.vertices]
        vg.add(vert_indices, 1.0, 'REPLACE')
        print(f"{mesh_obj.name} assigned 100% weight to Head bone.")

# 5. Create Natural Idle Animation
# Relaxed standing pose:
# Arms down by sides ~45-50 degrees, slight breathing sway in chest and head
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='POSE')

# Set rotation mode to Euler for easy keyframing
for pb in arm_obj.pose.bones:
    pb.rotation_mode = 'XYZ'

# Animation parameters
fps = 30
duration_sec = 3.0
total_frames = int(fps * duration_sec) # 90 frames

# Ensure action exists
action = bpy.data.actions.new(name="Idle")
arm_obj.animation_data_create()
arm_obj.animation_data.action = action

# We create keyframes at frame 0, 45 (halfway), and 90
# UpperArm resting angle (lowered from T-pose):
# In Blender, T-pose UpperArm points along +X (Left) and -X (Right).
# Rotating around Y lowers/raises the arm.
# Left arm: rotate around Y by ~ -48 degrees to lower arm
# Right arm: rotate around Y by ~ +48 degrees to lower arm
# Forearm: slight bend of ~ 15 degrees inward
# Spine/Chest: gentle breathing rhythm

frames = [0, 45, 90]

for frame in frames:
    bpy.context.scene.frame_set(frame)
    
    # Breathing factor: 0 at frame 0 & 90, 1.0 at frame 45
    t = math.sin((frame / total_frames) * 2 * math.pi) # 0 -> 1 -> 0 -> -1 -> 0
    # Actually let's use a nice cos curve: breath_in at frame 45
    breath = (1.0 - math.cos((frame / total_frames) * 2 * math.pi)) * 0.5 # 0.0 at 0, 1.0 at 45, 0.0 at 90
    
    # Hips: subtle breathing bob (+0.004 m at breath peak)
    p_hips = arm_obj.pose.bones['Hips']
    p_hips.location = mathutils.Vector((0, 0, breath * 0.005))
    p_hips.keyframe_insert(data_path="location", frame=frame)
    
    # Chest: subtle breath expansion (tilt back ~1.5 deg when breathing in)
    p_chest = arm_obj.pose.bones['Chest']
    p_chest.rotation_euler = mathutils.Euler((math.radians(breath * 1.5), 0, 0), 'XYZ')
    p_chest.keyframe_insert(data_path="rotation_euler", frame=frame)
    
    # Head: subtle counter-tilt (keeps gaze level with horizon, slight gentle nod)
    p_head = arm_obj.pose.bones['Head']
    p_head.rotation_euler = mathutils.Euler((math.radians(-breath * 1.0), 0, 0), 'XYZ')
    p_head.keyframe_insert(data_path="rotation_euler", frame=frame)
    
    # Left Arm: lowered naturally to side (-50 deg Y, slightly forward 5 deg X)
    p_arm_l = arm_obj.pose.bones['UpperArm.L']
    arm_y_l = math.radians(-52 + breath * 1.2)
    arm_x_l = math.radians(6 + breath * 0.8)
    p_arm_l.rotation_euler = mathutils.Euler((arm_x_l, arm_y_l, 0), 'XYZ')
    p_arm_l.keyframe_insert(data_path="rotation_euler", frame=frame)
    
    # Left Forearm: slight natural elbow bend (18 deg Z)
    p_fore_l = arm_obj.pose.bones['LowerArm.L']
    p_fore_l.rotation_euler = mathutils.Euler((0, math.radians(-15), math.radians(12)), 'XYZ')
    p_fore_l.keyframe_insert(data_path="rotation_euler", frame=frame)
    
    # Right Arm: lowered naturally to side (+52 deg Y, slightly forward 5 deg X)
    p_arm_r = arm_obj.pose.bones['UpperArm.R']
    arm_y_r = math.radians(52 - breath * 1.2)
    arm_x_r = math.radians(6 + breath * 0.8)
    p_arm_r.rotation_euler = mathutils.Euler((arm_x_r, arm_y_r, 0), 'XYZ')
    p_arm_r.keyframe_insert(data_path="rotation_euler", frame=frame)
    
    # Right Forearm: slight natural elbow bend (-18 deg Z)
    p_fore_r = arm_obj.pose.bones['LowerArm.R']
    p_fore_r.rotation_euler = mathutils.Euler((0, math.radians(15), math.radians(-12)), 'XYZ')
    p_fore_r.keyframe_insert(data_path="rotation_euler", frame=frame)

bpy.ops.object.mode_set(mode='OBJECT')
print(f"Created Idle action with {total_frames} frames.")

# 6. Export as GLB
out_glb_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki.glb"
# First back up original static GLB just in case!
backup_path = r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\Nightcord_25ji\Kanade_Yoisaki_static_backup.glb"
import shutil
shutil.copyfile(out_glb_path, backup_path)
print("Backup created at:", backup_path)

# Select all relevant objects
bpy.ops.object.select_all(action='DESELECT')
arm_obj.select_set(True)
body.select_set(True)
face.select_set(True)
mouth.select_set(True)
bpy.context.view_layer.objects.active = arm_obj

bpy.ops.export_scene.gltf(
    filepath=out_glb_path,
    export_format='GLB',
    use_selection=True,
    export_animations=True,
    export_skins=True,
    export_morph=True,
    export_yup=True
)

print("Exported successfully to:", out_glb_path)
