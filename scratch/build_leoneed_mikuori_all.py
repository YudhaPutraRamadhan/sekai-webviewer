import bpy
import json
import math
import mathutils
import os
import sys

print("--- BATCH BUILDING ALL 7 REMAINING MEMBERS (LEO/NEED 6 + MIKU ORIGINAL 1) ---")

M_U2B = mathutils.Matrix((
    (-1.0,  0.0,  0.0),
    ( 0.0,  0.0, -1.0),
    ( 0.0,  1.0,  0.0),
))
M_U2B_T = M_U2B.transposed()

def unity_q_to_mat3(q_xyzw):
    x, y, z, w = q_xyzw
    return mathutils.Quaternion((w, x, y, z)).to_matrix()

def load_sampled(json_paths):
    merged_clips = {}
    u_rest_rot = None
    u_rest_pos = None
    for jp in json_paths:
        with open(jp, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        merged_clips.update(data["clips"])
        if u_rest_rot is None:
            u_rest = {b["bone_name"]: b for b in data["rest_pose"]}
            u_rest_rot = {bn: unity_q_to_mat3(b["world_rot"]) for bn, b in u_rest.items()}
            u_rest_pos = {bn: mathutils.Vector(b["world_pos"]) for bn, b in u_rest.items()}
    return merged_clips, u_rest_rot, u_rest_pos

ROOT_DIR = r"D:\Project Gabut\Data Mining"
clips_dict, u_rest_rot, u_rest_pos = load_sampled([
    os.path.join(ROOT_DIR, r"scratch\minori_all_phases.json"),
    os.path.join(ROOT_DIR, r"scratch\mmj_rest_all_phases.json"),
    os.path.join(ROOT_DIR, r"scratch\vbs_all_phases.json"),
    os.path.join(ROOT_DIR, r"scratch\wxs_all_phases.json"),
    os.path.join(ROOT_DIR, r"scratch\leoneed_mikuori_phases.json"),
])

def seq(base):
    return [f"{base}_S", f"{base}_L", f"{base}_E"]

JOBS = [
    {
        "name": "Ichika Hoshino",
        "rig_json": os.path.join(ROOT_DIR, r"scratch\rig_data\Ichika_Hoshino_rig.json"),
        "clips": [
            ("Idle", seq("mov_cw_normal_idle001")),
            ("Clap", seq("mov_cw_normal_clap001")),
            ("Nod", seq("mov_cw_normal_nod001")),
            ("TiltHead", seq("mov_cw_normal_tilthead001")),
            ("Joy", seq("mov_cw_normal_01joy001")),
            ("Peace", seq("mov_cw_normal_peace001")),
            ("Sky", seq("mov_cw_normal_sky001")),
            ("ThumbsUp", seq("mov_cw_normal_thumbsup001")),
            ("Greeting", seq("mov_cw_normal_greeting001")),
        ],
    },
    {
        "name": "Saki Tenma",
        "rig_json": os.path.join(ROOT_DIR, r"scratch\rig_data\Saki_Tenma_rig.json"),
        "clips": [
            ("Idle", seq("mov_cw_normal_idle001")),
            ("Clap", seq("mov_cw_cute_clap001")),
            ("Nod", seq("mov_cw_cute_nod001")),
            ("TiltHead", seq("mov_cw_cute_tilthead001")),
            ("Joy", seq("mov_cw_cute_01joy001")),
            ("Cutesy", seq("mov_cw_cute_cutesy001")),
            ("Peace", seq("mov_cw_cute_peace001")),
            ("Cheki", seq("mov_cw_cute_cheki001")),
            ("Fun", seq("mov_cw_cute_fun001")),
        ],
    },
    {
        "name": "Honami Mochizuki",
        "rig_json": os.path.join(ROOT_DIR, r"scratch\rig_data\Honami_Mochizuki_rig.json"),
        "skirt_thetas_json": os.path.join(ROOT_DIR, r"scratch\honami_skirt_thetas.json"),
        "clips": [
            ("Idle", seq("mov_cw_adult_idle001")),
            ("Clap", seq("mov_cw_adult_clap001")),
            ("Nod", seq("mov_cw_adult_nod001")),
            ("TiltHead", seq("mov_cw_adult_tilthead001")),
            ("Joy", seq("mov_cw_adult_01joy001")),
            ("Laugh", seq("mov_cw_adult_laugh001")),
            ("Happy", seq("mov_cw_adult_happy001")),
            ("ShakeHand", seq("mov_cw_adult_shakehand001")),
            ("Cheki", seq("mov_cw_adult_cheki001")),
        ],
    },
    {
        "name": "Shiho Hinomori",
        "rig_json": os.path.join(ROOT_DIR, r"scratch\rig_data\Shiho_Hinomori_rig.json"),
        "clips": [
            ("Idle", seq("mov_cw_cool_idle001")),
            ("Clap", seq("mov_cw_cool_clap001")),
            ("Nod", seq("mov_cw_cool_nod001")),
            ("TiltHead", seq("mov_cw_cool_tilthead001")),
            ("Joy", seq("mov_cw_cool_01joy001")),
            ("Shy", seq("mov_cw_cool_shy001")),
            ("LookAway", seq("mov_cw_cool_lookaway001")),
            ("Cheki", seq("mov_cw_cool_cheki001")),
        ],
    },
    {
        "name": "Hatsune Miku (Leo/need)",
        "rig_json": os.path.join(ROOT_DIR, r"scratch\rig_data\Hatsune_Miku_Leo_need_rig.json"),
        "clips": [
            ("Idle", seq("mov_cw_cool_idle001")),
            ("Clap", seq("mov_cw_cool_clap001")),
            ("Nod", seq("mov_cw_cool_nod001")),
            ("TiltHead", seq("mov_cw_cool_tilthead001")),
            ("Joy", seq("mov_cw_cool_01joy001")),
            ("Fun", seq("mov_cw_cool_fun001")),
            ("Sky", seq("mov_cw_cool_sky001")),
            ("Cheki", seq("mov_cw_cool_cheki002")),
        ],
    },
    {
        "name": "Megurine Luka (Leo/need)",
        "rig_json": os.path.join(ROOT_DIR, r"scratch\rig_data\Megurine_Luka_Leo_need_rig.json"),
        "clips": [
            ("Idle", seq("mov_cw_cool_idle001")),
            ("Clap", seq("mov_cw_cool_clap001")),
            ("Nod", seq("mov_cw_cool_nod001")),
            ("TiltHead", seq("mov_cw_cool_tilthead001")),
            ("Joy", seq("mov_cw_cool_01joy001")),
            ("ShakeHand", seq("mov_cw_cool_shakehand001")),
            ("Fun", seq("mov_cw_cool_fun001")),
            ("Cheki", seq("mov_cw_cool_cheki001")),
        ],
    },
    {
        "name": "Hatsune Miku (Original)",
        "rig_json": os.path.join(ROOT_DIR, r"scratch\rig_data\Hatsune_Miku_Original_rig.json"),
        "clips": [
            ("Idle", seq("mov_cw_normal_idle001")),
            ("Clap", seq("mov_cw_normal_clap001")),
            ("Nod", seq("mov_cw_normal_nod001")),
            ("TiltHead", seq("mov_cw_normal_tilthead001")),
            ("Joy", seq("mov_cw_normal_01joy001")),
            ("Dance", seq("mov_cw_normal_dance001")),
            ("Peace", seq("mov_cw_normal_peace001")),
            ("Greeting", seq("mov_cw_normal_greeting001")),
            ("Cheki", seq("mov_cw_cute_cheki001")),
        ],
    },
]

for job in JOBS:
    for _, cseq in job["clips"]:
        for cname in cseq:
            if cname not in clips_dict:
                print(f"FATAL: Missing clip {cname} for {job['name']}")
                sys.exit(1)

only_filter = None
if "--" in sys.argv:
    extra_args = sys.argv[sys.argv.index("--") + 1:]
    if "--only" in extra_args:
        only_filter = extra_args[extra_args.index("--only") + 1].lower()

for job in JOBS:
    if only_filter and only_filter not in job["name"].lower():
        continue
    print(f"\n=== Processing {job['name']} ===")
    with open(job["rig_json"], "r", encoding="utf-8") as f:
        rig = json.load(f)

    skirt_override = None
    skirt_chain_map = {}
    if "skirt_thetas_json" in job and os.path.exists(job["skirt_thetas_json"]):
        with open(job["skirt_thetas_json"], "r", encoding="utf-8") as f:
            skirt_override = json.load(f)
        for ci, ch in enumerate(skirt_override["chains"]):
            skirt_chain_map[ch["root_bone"]] = (ci, mathutils.Vector(ch["axis_hips"]))

    backup_glb = rig["backup_glb"]
    target_glb = rig["target_glb"]
    bone_names = list(rig["bone_names"])
    bone_parents = list(rig["bone_parents"])
    bone_positions = dict(rig["bone_positions_blender"])
    vertex_weights = rig["vertex_weights"]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=backup_glb)

    body = None
    face = None
    mouth = None
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            n = obj.name.lower()
            if "face" in n:
                face = obj
            elif "mouth" in n:
                mouth = obj
            else:
                body = obj

    if body is None:
        print(f"ERROR: Could not find body mesh in {backup_glb}")
        sys.exit(1)

    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.parent = None
            obj.location = (0, 0, 0)
            obj.rotation_mode = "XYZ"
            obj.rotation_euler = (0, 0, 0)
            obj.scale = (1, 1, 1)

    arm_data = bpy.data.armatures.new("Armature")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    edit_bones = arm_data.edit_bones

    created_bones = {}
    if "Root" not in bone_names:
        root_b = edit_bones.new("Root")
        root_b.head = mathutils.Vector((0, 0, 0))
        root_b.tail = mathutils.Vector((0, 0, 0.1))
        created_bones["Root"] = root_b

    for b_n in bone_names:
        b = edit_bones.new(b_n)
        b.head = mathutils.Vector(bone_positions[b_n])
        b.tail = b.head + mathutils.Vector((0, 0, 0.05))
        created_bones[b_n] = b

    for extra_bn, extra_p in [
        ("LeftArm", "Spine1"),
        ("LeftForeArm", "LeftArm"),
        ("RightArm", "Spine1"),
        ("RightForeArm", "RightArm"),
    ]:
        if extra_bn not in created_bones and extra_bn in u_rest_pos:
            b = edit_bones.new(extra_bn)
            b.head = M_U2B @ u_rest_pos[extra_bn]
            b.tail = b.head + mathutils.Vector((0, 0, 0.05))
            created_bones[extra_bn] = b
            bone_names.append(extra_bn)
            bone_parents.append(extra_p)
            bone_positions[extra_bn] = list(b.head)

    parent_map = {}
    for i, b_n in enumerate(bone_names):
        b = created_bones[b_n]
        p_n = bone_parents[i]
        if p_n in created_bones and p_n != b_n:
            b.parent = created_bones[p_n]
            parent_map[b_n] = p_n
        elif p_n and ("skirt" in p_n.lower() or "tail" in p_n.lower()) and "Hips" in created_bones:
            b.parent = created_bones["Hips"]
            parent_map[b_n] = "Hips"
        elif p_n and ("hair" in p_n.lower() or "catear" in p_n.lower() or "earring" in p_n.lower()) and "Head" in created_bones:
            b.parent = created_bones["Head"]
            parent_map[b_n] = "Head"
        elif p_n and any(k in p_n.lower() for k in ("acc", "ribbon")):
            bz = bone_positions[b_n][2]
            fallback = "Head" if bz >= 0.45 else ("Spine1" if bz >= 0.36 else "Hips")
            if fallback in created_bones:
                b.parent = created_bones[fallback]
                parent_map[b_n] = fallback
            else:
                b.parent = created_bones.get("Root")
                parent_map[b_n] = "Root" if "Root" in created_bones else None
        elif b_n != "Root" and "Root" in created_bones:
            b.parent = created_bones["Root"]
            parent_map[b_n] = "Root"
        else:
            b.parent = None
            parent_map[b_n] = None
    if "Root" not in parent_map:
        parent_map["Root"] = None

    for b_n, b in created_bones.items():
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

    bpy.ops.object.mode_set(mode="OBJECT")

    v_groups = {b_n: body.vertex_groups.new(name=b_n) for b_n in bone_names}
    bone_to_verts = {b_n: ([], []) for b_n in bone_names}
    for v_idx, w_dict in enumerate(vertex_weights):
        for b_n, weight in w_dict.items():
            if b_n in bone_to_verts:
                bone_to_verts[b_n][0].append(v_idx)
                bone_to_verts[b_n][1].append(weight)

    for b_n, (v_list, w_list) in bone_to_verts.items():
        if v_list:
            vg = v_groups[b_n]
            for v_i, w in zip(v_list, w_list):
                vg.add([v_i], w, "REPLACE")

    mod_body = body.modifiers.new(name="Armature", type="ARMATURE")
    mod_body.object = arm_obj
    body.parent = arm_obj

    for mesh_obj in [face, mouth]:
        if mesh_obj is not None:
            vg = mesh_obj.vertex_groups.new(name="Head")
            vg.add([v.index for v in mesh_obj.data.vertices], 1.0, "REPLACE")
            mod = mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
            mod.object = arm_obj
            mesh_obj.parent = arm_obj

    rest_mats_blender = {b.name: b.matrix_local.copy() for b in arm_obj.data.bones}
    rest_mats_inv = {n: m.inverted() for n, m in rest_mats_blender.items()}
    rest_rot_blender = {n: m.to_3x3() for n, m in rest_mats_blender.items()}

    topo_order = []
    visited = set()
    def dfs(bn):
        if bn in visited:
            return
        p = parent_map.get(bn)
        if p is not None:
            dfs(p)
        visited.add(bn)
        topo_order.append(bn)

    for b_n in ["Root"] + bone_names:
        dfs(b_n)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"

    arm_obj.animation_data_create()

    def reset_pose():
        for pb in arm_obj.pose.bones:
            pb.location = mathutils.Vector((0, 0, 0))
            pb.rotation_quaternion = mathutils.Quaternion((1, 0, 0, 0))
            pb.scale = mathutils.Vector((1, 1, 1))

    scene = bpy.context.scene
    scene.render.fps = 30
    created_actions = {}

    for glb_anim_name, clip_seq in job["clips"]:
        frames = []
        for idx_c, cname in enumerate(clip_seq):
            cframes = clips_dict[cname]["frames"]
            if idx_c > 0 and len(cframes) > 1:
                frames.extend(cframes[1:])
            else:
                frames.extend(cframes)

        reset_pose()
        act = bpy.data.actions.new(name=glb_anim_name)
        slot = act.slots.new(name="Armature", id_type="OBJECT")
        arm_obj.animation_data.action = act

        prev_quats = {}
        bones_with_loc = set()
        frame_bases = []
        num_frames = len(frames)

        for f_idx, fr in enumerate(frames):
            f_bones = fr["bones"]
            world_anim_mats = {}
            world_pure_mats = {}
            bases_this_frame = {}

            breath = 0.0
            sway = 0.0
            if glb_anim_name == "Idle" and num_frames > 1:
                phase = (f_idx / float(num_frames - 1)) * 2.0 * math.pi
                breath = (1.0 - math.cos(phase)) * 0.5
                sway = math.sin(phase)

            for bn in topo_order:
                L_b = rest_mats_blender[bn]
                p_n = parent_map[bn]

                if bn == "Root" or p_n is None:
                    world_anim_mats[bn] = L_b.copy()
                    world_pure_mats[bn] = L_b.copy()
                    continue

                M_p = world_anim_mats[p_n]
                M_p_pure = world_pure_mats[p_n]
                L_p = rest_mats_blender[p_n]

                if bn not in f_bones or bn not in u_rest_rot:
                    M_pure = M_p_pure @ (rest_mats_inv[p_n] @ L_b)
                    M_target = M_p @ (rest_mats_inv[p_n] @ L_b)
                    if skirt_override is not None and bn in skirt_chain_map and glb_anim_name in skirt_override["animations"]:
                        ci, axis_vec = skirt_chain_map[bn]
                        th = skirt_override["animations"][glb_anim_name][f_idx][ci]
                        if abs(th) > 1e-6:
                            M_hips = world_anim_mats["Hips"] @ rest_mats_inv["Hips"]
                            R_hips_extra = mathutils.Matrix.Rotation(th, 3, axis_vec)
                            M_in_hips = M_hips.inverted() @ M_target
                            M_rot_hips = mathutils.Matrix.Translation(M_in_hips.to_translation()) @ (R_hips_extra @ M_in_hips.to_3x3()).to_4x4()
                            M_target = M_hips @ M_rot_hips
                        world_pure_mats[bn] = M_pure
                        world_anim_mats[bn] = M_target
                        basis = (rest_mats_inv[bn] @ L_p) @ (M_p.inverted() @ M_target)
                        bases_this_frame[bn] = basis
                        continue
                    world_pure_mats[bn] = M_pure
                    world_anim_mats[bn] = M_target
                    continue

                R_u_anim = unity_q_to_mat3(f_bones[bn]["wr"])
                delta_R_u = R_u_anim @ u_rest_rot[bn].transposed()
                delta_R_b = M_U2B @ delta_R_u @ M_U2B_T
                pure_rot_b = delta_R_b @ rest_rot_blender[bn]

                wp_anim = mathutils.Vector(f_bones[bn]["wp"])
                delta_pos_b = M_U2B @ (wp_anim - u_rest_pos[bn])
                pure_pos_b = L_b.to_translation() + delta_pos_b
                M_pure = mathutils.Matrix.Translation(pure_pos_b) @ pure_rot_b.to_4x4()
                world_pure_mats[bn] = M_pure

                parent_drift = M_p @ M_p_pure.inverted()
                target_pos_b = parent_drift @ pure_pos_b
                if glb_anim_name == "Idle" and bn == "Hips":
                    target_pos_b = target_pos_b + mathutils.Vector((0.0, 0.0, breath * 0.0020))

                target_rot_b = parent_drift.to_3x3() @ pure_rot_b
                if glb_anim_name == "Idle":
                    extra_e = None
                    if bn == "Spine1":
                        extra_e = mathutils.Euler((math.radians(-breath * 1.4), math.radians(sway * 0.6), 0.0), "XYZ")
                    elif bn == "Head":
                        extra_e = mathutils.Euler((math.radians(breath * 1.0), math.radians(-sway * 0.8), 0.0), "XYZ")
                    elif bn == "LeftArm":
                        extra_e = mathutils.Euler((0.0, math.radians(-breath * 1.8), 0.0), "XYZ")
                    elif bn == "RightArm":
                        extra_e = mathutils.Euler((0.0, math.radians(breath * 1.8), 0.0), "XYZ")
                    if extra_e is not None:
                        target_rot_b = extra_e.to_matrix() @ target_rot_b

                M_target = mathutils.Matrix.Translation(target_pos_b) @ target_rot_b.to_4x4()
                world_anim_mats[bn] = M_target

                basis = (rest_mats_inv[bn] @ L_p) @ (M_p.inverted() @ M_target)
                bases_this_frame[bn] = basis
                if basis.to_translation().length > 1e-4:
                    bones_with_loc.add(bn)

            frame_bases.append(bases_this_frame)

        for f_idx, bases_this_frame in enumerate(frame_bases):
            scene.frame_set(f_idx)
            for bn, basis in bases_this_frame.items():
                pb = arm_obj.pose.bones[bn]
                q = basis.to_quaternion().normalized()
                if bn in prev_quats and q.dot(prev_quats[bn]) < 0.0:
                    q = -q
                prev_quats[bn] = q.copy()

                pb.rotation_quaternion = q
                pb.keyframe_insert(data_path="rotation_quaternion", frame=f_idx)

                if bn in bones_with_loc:
                    pb.location = basis.to_translation()
                    pb.keyframe_insert(data_path="location", frame=f_idx)

        track = arm_obj.animation_data.nla_tracks.new()
        track.name = f"Track_{glb_anim_name}"
        strip = track.strips.new(glb_anim_name, 0, act)
        strip.action_slot = slot
        created_actions[glb_anim_name] = act
        print(f"  Baked {glb_anim_name} ({len(frames)} frames, {len(frames)/30.0:.2f}s)")

    reset_pose()
    act_tpose = bpy.data.actions.new(name="TPose")
    slot_tpose = act_tpose.slots.new(name="Armature", id_type="OBJECT")
    arm_obj.animation_data.action = act_tpose
    scene.frame_set(0)
    for pb in arm_obj.pose.bones:
        pb.location = mathutils.Vector((0, 0, 0))
        pb.rotation_quaternion = mathutils.Quaternion((1, 0, 0, 0))
        pb.keyframe_insert(data_path="rotation_quaternion", frame=0)

    track_tpose = arm_obj.animation_data.nla_tracks.new()
    track_tpose.name = "Track_TPose"
    strip_tpose = track_tpose.strips.new("TPose", 0, act_tpose)
    strip_tpose.action_slot = slot_tpose

    arm_obj.animation_data.action = created_actions["Idle"]
    bpy.ops.object.mode_set(mode="OBJECT")

    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    body.select_set(True)
    if face: face.select_set(True)
    if mouth: mouth.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj

    bpy.ops.export_scene.gltf(
        filepath=target_glb,
        export_format="GLB",
        use_selection=True,
        export_animations=True,
        export_skins=True,
        export_materials="EXPORT",
        export_nla_strips=True,
        export_optimize_animation_size=False,
    )
    print(f"  Exported -> {target_glb}")

print("\n--- ALL 7 REMAINING MEMBERS EXPORTED SUCCESSFULLY! ---")
