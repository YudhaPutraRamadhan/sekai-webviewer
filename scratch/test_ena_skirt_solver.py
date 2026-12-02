import json
import math
import numpy as np
import trimesh
from scipy.spatial.transform import Rotation as R

M_U2B = np.array([
    [-1.0,  0.0,  0.0],
    [ 0.0,  0.0, -1.0],
    [ 0.0,  1.0,  0.0],
], dtype=np.float64)
M_U2B_T = M_U2B.T

def unity_q_to_mat3(q):
    # q is [x, y, z, w]
    return R.from_quat(q).as_matrix()

scene = trimesh.load("web_viewer/models/MySEKAI/Nightcord_25ji/Ena_Shinonome_static_backup.glb")
body = scene.geometry["body"]
# Convert GLB vertices (gx, gy, gz) -> Blender (bx=gx, by=-gz, bz=gy)
verts_b = np.column_stack([body.vertices[:, 0], -body.vertices[:, 2], body.vertices[:, 1]]).astype(np.float64)
faces = np.asarray(body.faces, dtype=np.int32)

with open("scratch/ena_full_rig_data.json", "r", encoding="utf-8") as f:
    rig = json.load(f)

bone_names = rig["bone_names"]
bone_parents = rig["bone_parents"]
bone_pos_b = {k: np.array(v, dtype=np.float64) for k, v in rig["bone_positions_blender"].items()}
vw = rig["vertex_weights"]

with open("scratch/ena_mizuki_all_phases.json", "r", encoding="utf-8-sig") as f:
    anim_data = json.load(f)

u_rest = {x["bone_name"]: x for x in anim_data["rest_pose"]}
u_rest_rot = {bn: unity_q_to_mat3(x["world_rot"]) for bn, x in u_rest.items()}
u_rest_pos = {bn: np.array(x["world_pos"], dtype=np.float64) for bn, x in u_rest.items()}

SKIRT_CHAINS = [
    ("C_N",  "EX_C_skirt_N_01",  "EX_C_skirt_N_02"),
    ("CS_L", "EX_CS_skirt_L_01", "EX_CS_skirt_L_02"),
    ("S_L",  "EX_S_skirt_L_01",  "EX_S_skirt_L_02"),
    ("BS_L", "EX_BS_skirt_L_01", "EX_BS_skirt_L_02"),
    ("B_N",  "EX_B_skirt_N_01",  "EX_B_skirt_N_02"),
    ("BS_R", "EX_BS_skirt_R_01", "EX_BS_skirt_R_02"),
    ("S_R",  "EX_S_skirt_R_01",  "EX_S_skirt_R_02"),
    ("CS_R", "EX_CS_skirt_R_01", "EX_CS_skirt_R_02"),
]

skirt_bone_to_chain = {}
chain_pivots_hips = []
chain_axes_hips = []
hips_pos_b = bone_pos_b["Hips"]

for ci, (label, b1, b2) in enumerate(SKIRT_CHAINS):
    skirt_bone_to_chain[b1] = ci
    skirt_bone_to_chain[b2] = ci
    p1 = bone_pos_b[b1] - hips_pos_b  # in Hips rest local space (Hips has identity rot in rest)
    dir_out = np.array([p1[0], p1[1], 0.0])
    dir_out /= np.linalg.norm(dir_out)
    axis = np.array([dir_out[1], -dir_out[0], 0.0])
    axis /= np.linalg.norm(axis)
    chain_pivots_hips.append(p1)
    chain_axes_hips.append(axis)

# Identify outer skirt vertices & triangles
is_outer_skirt_v = np.array([
    sum(w for k, w in vw[i].items() if "skirt" in k.lower()) > 0.5
    for i in range(len(verts_b))
])
skirt_tri_mask = is_outer_skirt_v[faces[:, 0]] & is_outer_skirt_v[faces[:, 1]] & is_outer_skirt_v[faces[:, 2]]
skirt_faces = faces[skirt_tri_mask]

# Precompute chain weights for each skirt triangle (average of 3 vertices)
tri_chain_weights = np.zeros((len(skirt_faces), len(SKIRT_CHAINS)), dtype=np.float64)
for ti, tri in enumerate(skirt_faces):
    for vi in tri:
        for bn, w in vw[vi].items():
            if bn in skirt_bone_to_chain:
                tri_chain_weights[ti, skirt_bone_to_chain[bn]] += w / 3.0

# Identify leg vertices and leg triangles (to sample vertices + face centers)
LEG_BONES = {"LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"}
is_leg_v = np.array([
    sum(w for k, w in vw[i].items() if k in LEG_BONES) > 0.5 and 0.09 <= verts_b[i, 2] <= 0.27
    for i in range(len(verts_b))
])
leg_v_indices = np.where(is_leg_v)[0]
leg_tri_mask = is_leg_v[faces[:, 0]] & is_leg_v[faces[:, 1]] & is_leg_v[faces[:, 2]]
leg_faces = faces[leg_tri_mask]

# Build compact skirt vertex list for fast LBS in Hips space
skirt_v_indices = np.unique(skirt_faces.ravel())
skirt_v_remap = np.full(len(verts_b), -1, dtype=np.int32)
skirt_v_remap[skirt_v_indices] = np.arange(len(skirt_v_indices))
skirt_faces_local = skirt_v_remap[skirt_faces]
skirt_verts_hips_rest = verts_b[skirt_v_indices] - hips_pos_b

# Vertex chain weights for skirt_v_indices
skirt_v_chain_w = []
for vi in skirt_v_indices:
    cw = {}
    w_hips = 0.0
    for bn, w in vw[vi].items():
        if bn in skirt_bone_to_chain:
            ci = skirt_bone_to_chain[bn]
            cw[ci] = cw.get(ci, 0.0) + w
        else:
            w_hips += w
    skirt_v_chain_w.append((cw, w_hips))

def deform_skirt_hips(thetas):
    # Each chain ci rotates around chain_pivots_hips[ci] by thetas[ci] along chain_axes_hips[ci]
    chain_mats = []
    for ci, th in enumerate(thetas):
        if abs(th) < 1e-6:
            chain_mats.append(None)
        else:
            rot = R.from_rotvec(chain_axes_hips[ci] * th).as_matrix()
            chain_mats.append((chain_pivots_hips[ci], rot))
    out = np.empty_like(skirt_verts_hips_rest)
    for idx, (cw, w_hips) in enumerate(skirt_v_chain_w):
        p0 = skirt_verts_hips_rest[idx]
        acc = p0 * w_hips
        for ci, w in cw.items():
            cm = chain_mats[ci]
            if cm is None:
                acc = acc + p0 * w
            else:
                piv, rot = cm
                acc = acc + (piv + rot @ (p0 - piv)) * w
        out[idx] = acc
    return out

def leg_points_hips(fr):
    # Compute Hips inverse transform in Blender space (pure Unity->Blender)
    R_h = M_U2B @ (unity_q_to_mat3(fr["bones"]["Hips"]["wr"]) @ u_rest_rot["Hips"].T) @ M_U2B_T
    P_h = hips_pos_b + M_U2B @ (np.array(fr["bones"]["Hips"]["wp"]) - u_rest_pos["Hips"])

    bone_mats = {}
    for bn in LEG_BONES:
        R_b = M_U2B @ (unity_q_to_mat3(fr["bones"][bn]["wr"]) @ u_rest_rot[bn].T) @ M_U2B_T
        P_b = bone_pos_b[bn] + M_U2B @ (np.array(fr["bones"][bn]["wp"]) - u_rest_pos[bn])
        # Transform from rest Blender world -> posed Blender world -> Hips local frame
        # p_world_posed = P_b + R_b @ (p_rest - bone_pos_b[bn])
        # p_hips = R_h.T @ (p_world_posed - P_h)
        R_rel = R_h.T @ R_b
        t_rel = R_h.T @ (P_b - P_h) - R_rel @ bone_pos_b[bn]
        bone_mats[bn] = (R_rel, t_rel)

    pts = {}
    for vi in leg_v_indices:
        p0 = verts_b[vi]
        acc = np.zeros(3)
        for bn, w in vw[vi].items():
            if bn in bone_mats:
                R_rel, t_rel = bone_mats[bn]
                acc += (R_rel @ p0 + t_rel) * w
            else:
                acc += (p0 - hips_pos_b) * w
        pts[vi] = acc

    out_pts = list(pts.values())
    for tri in leg_faces:
        out_pts.append((pts[tri[0]] + pts[tri[1]] + pts[tri[2]]) / 3.0)
    out_arr = np.array(out_pts)
    # Only points in skirt vertical band (in Hips space: hips is at z=0.2426, skirt is z_world [0.142..0.303] -> z_hips [-0.105..+0.055])
    mask = (out_arr[:, 2] >= -0.105) & (out_arr[:, 2] <= 0.045)
    return out_arr[mask]

def ray_hit_skirt(leg_pts, sv):
    # Cast horizontal ray from (0, 0, pz) in direction (px, py, 0) for each leg point
    # Using vectorized/loop Moller-Trumbore or 2D triangle test in (angle/side, z)
    t0 = sv[skirt_faces_local[:, 0]]
    t1 = sv[skirt_faces_local[:, 1]]
    t2 = sv[skirt_faces_local[:, 2]]
    e1 = t1 - t0
    e2 = t2 - t0
    tz_min = np.minimum(np.minimum(t0[:, 2], t1[:, 2]), t2[:, 2])
    tz_max = np.maximum(np.maximum(t0[:, 2], t1[:, 2]), t2[:, 2])

    hits = []
    for pt in leg_pts:
        r_leg = math.hypot(pt[0], pt[1])
        if r_leg < 0.02:
            continue
        dx = pt[0] / r_leg
        dy = pt[1] / r_leg
        pz = pt[2]
        cand = np.where((tz_min <= pz + 1e-5) & (tz_max >= pz - 1e-5))[0]
        if len(cand) == 0:
            continue
        D = np.array([dx, dy, 0.0])
        O = np.array([0.0, 0.0, pz])
        best_r = None
        best_ti = -1
        for ti in cand:
            pvec = np.cross(D, e2[ti])
            det = np.dot(e1[ti], pvec)
            if abs(det) < 1e-9:
                continue
            inv_det = 1.0 / det
            tvec = O - t0[ti]
            u = np.dot(tvec, pvec) * inv_det
            if u < -1e-4 or u > 1.0 + 1e-4:
                continue
            qvec = np.cross(tvec, e1[ti])
            v = np.dot(D, qvec) * inv_det
            if v < -1e-4 or u + v > 1.0 + 1e-4:
                continue
            t_hit = np.dot(e2[ti], qvec) * inv_det
            if t_hit > 0.02:
                if best_r is None or t_hit < best_r:
                    best_r = t_hit
                    best_ti = ti
        if best_r is not None:
            hits.append((pt, r_leg, best_r, best_ti))
    return hits

def solve_frame(fr, margin=0.014):
    lpts = leg_points_hips(fr)
    thetas = np.zeros(len(SKIRT_CHAINS), dtype=np.float64)
    for it in range(14):
        sv = deform_skirt_hips(thetas)
        hits = ray_hit_skirt(lpts, sv)
        max_pen = 0.0
        deltas = np.zeros(len(SKIRT_CHAINS), dtype=np.float64)
        for pt, r_leg, r_hit, ti in hits:
            deficit = (r_leg + margin) - r_hit
            if deficit > 0.0:
                if deficit > max_pen:
                    max_pen = deficit
                lever = max(0.05, 0.04 - pt[2])  # distance below waistband
                d_ang = math.atan2(deficit, lever) * 0.85
                deltas += tri_chain_weights[ti] * d_ang
        if max_pen <= 1e-4:
            break
        thetas = np.clip(thetas + deltas, 0.0, math.radians(45.0))
        # Gentle neighbor coupling so adjacent pleats flare smoothly
        smoothed = thetas.copy()
        n = len(SKIRT_CHAINS)
        for i in range(n):
            smoothed[i] = max(thetas[i], 0.45 * thetas[(i - 1) % n], 0.45 * thetas[(i + 1) % n])
        thetas = smoothed
    # Final check with zero margin to measure actual geometric penetration
    sv = deform_skirt_hips(thetas)
    hits = ray_hit_skirt(lpts, sv)
    raw_pen = max([(r_leg - r_hit) for _, r_leg, r_hit, _ in hits] + [0.0])
    return thetas, raw_pen

for cname, fidx in [
    ("mov_cw_normal_idle001_L", 45),
    ("mov_cw_normal_peace001_S", 30),
    ("mov_u119_compo001_S", 30),
    ("mov_u119_compo001_L", 48),
    ("mov_u119_scale001_L", 73),
]:
    frames = anim_data["clips"][cname]["frames"]
    fr = frames[min(fidx, len(frames) - 1)]
    lpts = leg_points_hips(fr)
    sv0 = deform_skirt_hips(np.zeros(8))
    hits0 = ray_hit_skirt(lpts, sv0)
    pen0 = max([(r_leg - r_hit) for _, r_leg, r_hit, _ in hits0] + [0.0])
    thetas, pen1 = solve_frame(fr)
    deg_str = ", ".join(f"{SKIRT_CHAINS[i][0]}:{math.degrees(thetas[i]):.1f}" for i in range(8) if thetas[i] > 0.01)
    print(f"{cname:25s} f={fidx:2d} | raw_pen before={pen0*100:.2f} cm -> after={pen1*100:.2f} cm | [{deg_str}]")
