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
    return R.from_quat(q).as_matrix()

scene = trimesh.load("web_viewer/models/MySEKAI/Vivid_Bad_Squad/MEIKO_VBS_static_backup.glb")
body = scene.geometry["body"]
verts_b = np.column_stack([body.vertices[:, 0], -body.vertices[:, 2], body.vertices[:, 1]]).astype(np.float64)
faces = np.asarray(body.faces, dtype=np.int32)

with open("scratch/rig_data/MEIKO_VBS_rig.json", "r", encoding="utf-8") as f:
    rig = json.load(f)

bone_pos_b = {k: np.array(v, dtype=np.float64) for k, v in rig["bone_positions_blender"].items()}
vw = rig["vertex_weights"]

all_clips = {}
u_rest = None
for jp in ["scratch/mmj_rest_all_phases.json", "scratch/vbs_all_phases.json"]:
    d = json.load(open(jp, encoding="utf-8-sig"))
    all_clips.update(d["clips"])
    if u_rest is None:
        u_rest = {x["bone_name"]: x for x in d["rest_pose"]}

u_rest_rot = {bn: unity_q_to_mat3(x["world_rot"]) for bn, x in u_rest.items()}
u_rest_pos = {bn: np.array(x["world_pos"], dtype=np.float64) for bn, x in u_rest.items()}

SKIRT_CHAINS = [
    ("C_N",  ["EX_C_skirt_N_01",  "EX_C_skirt_N_02",  "EX_C_skirt_N_03",  "C_skirt_N_end"]),
    ("CS_L", ["EX_CS_skirt_L_01", "EX_CS_skirt_L_02", "EX_CS_skirt_L_03", "CS_skirt_L_end"]),
    ("S_L",  ["EX_S_skirt_L_01",  "EX_S_skirt_L_02",  "EX_S_skirt_L_03",  "S_skirt_L_end"]),
    ("BS_L", ["EX_BS_skirt_L_01", "EX_BS_skirt_L_02", "EX_BS_skirt_L_03", "BS_skirt_L_end"]),
    ("B_N",  ["EX_B_skirt_N_01",  "EX_B_skirt_N_02",  "EX_B_skirt_N_03",  "B_skirt_N_end"]),
    ("BS_R", ["EX_BS_skirt_R_01", "EX_BS_skirt_R_02", "EX_BS_skirt_R_03", "BS_skirt_R_end"]),
    ("S_R",  ["EX_S_skirt_R_01",  "EX_S_skirt_R_02",  "EX_S_skirt_R_03",  "S_skirt_R_end"]),
    ("CS_R", ["EX_CS_skirt_R_01", "EX_CS_skirt_R_02", "EX_CS_skirt_R_03", "CS_skirt_R_end"]),
]

hips_pos_b = bone_pos_b["Hips"]
skirt_bone_to_chain = {}
chain_pivots_hips = []
chain_axes_hips = []
for ci, (lbl, bnames) in enumerate(SKIRT_CHAINS):
    for b in bnames:
        skirt_bone_to_chain[b] = ci
    p1 = bone_pos_b[bnames[0]] - hips_pos_b
    dir_out = np.array([p1[0], p1[1], 0.0])
    dir_out /= np.linalg.norm(dir_out)
    axis = np.array([dir_out[1], -dir_out[0], 0.0])
    axis /= np.linalg.norm(axis)
    chain_pivots_hips.append(p1)
    chain_axes_hips.append(axis)

is_outer_skirt_v = np.array([
    sum(w for k, w in vw[i].items() if k in skirt_bone_to_chain) > 0.35
    for i in range(len(verts_b))
])
skirt_tri_mask = is_outer_skirt_v[faces[:, 0]] & is_outer_skirt_v[faces[:, 1]] & is_outer_skirt_v[faces[:, 2]]
skirt_faces = faces[skirt_tri_mask]

tri_chain_weights = np.zeros((len(skirt_faces), len(SKIRT_CHAINS)), dtype=np.float64)
for ti, tri in enumerate(skirt_faces):
    for vi in tri:
        for bn, w in vw[vi].items():
            if bn in skirt_bone_to_chain:
                tri_chain_weights[ti, skirt_bone_to_chain[bn]] += w / 3.0

LEG_BONES = {"LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"}
is_leg_v = np.array([
    sum(w for k, w in vw[i].items() if k in LEG_BONES) > 0.5 and 0.02 <= verts_b[i, 2] <= 0.27
    for i in range(len(verts_b))
])
leg_v_indices = np.where(is_leg_v)[0]
leg_tri_mask = is_leg_v[faces[:, 0]] & is_leg_v[faces[:, 1]] & is_leg_v[faces[:, 2]]
leg_faces = faces[leg_tri_mask]

skirt_v_indices = np.unique(skirt_faces.ravel())
skirt_v_remap = np.full(len(verts_b), -1, dtype=np.int32)
skirt_v_remap[skirt_v_indices] = np.arange(len(skirt_v_indices))
skirt_faces_local = skirt_v_remap[skirt_faces]
skirt_verts_hips_rest = verts_b[skirt_v_indices] - hips_pos_b

skirt_v_chain_w = []
for vi in skirt_v_indices:
    cw = {}
    w_other = 0.0
    for bn, w in vw[vi].items():
        if bn in skirt_bone_to_chain:
            ci = skirt_bone_to_chain[bn]
            cw[ci] = cw.get(ci, 0.0) + w
        else:
            w_other += w
    skirt_v_chain_w.append((cw, w_other))

def deform_skirt_hips(thetas):
    chain_mats = []
    for ci, th in enumerate(thetas):
        if abs(th) < 1e-6:
            chain_mats.append(None)
        else:
            rot = R.from_rotvec(chain_axes_hips[ci] * th).as_matrix()
            chain_mats.append((chain_pivots_hips[ci], rot))
    out = np.empty_like(skirt_verts_hips_rest)
    for idx, (cw, w_other) in enumerate(skirt_v_chain_w):
        p0 = skirt_verts_hips_rest[idx]
        acc = p0 * w_other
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
    R_h = M_U2B @ (unity_q_to_mat3(fr["bones"]["Hips"]["wr"]) @ u_rest_rot["Hips"].T) @ M_U2B_T
    P_h = hips_pos_b + M_U2B @ (np.array(fr["bones"]["Hips"]["wp"]) - u_rest_pos["Hips"])
    bone_mats = {}
    for bn in LEG_BONES:
        R_b = M_U2B @ (unity_q_to_mat3(fr["bones"][bn]["wr"]) @ u_rest_rot[bn].T) @ M_U2B_T
        P_b = bone_pos_b[bn] + M_U2B @ (np.array(fr["bones"][bn]["wp"]) - u_rest_pos[bn])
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
    out_arr = np.array(out_pts)
    mask = (out_arr[:, 2] >= -0.22) & (out_arr[:, 2] <= 0.02)
    return out_arr[mask]

def ray_hit_skirt(leg_pts, sv):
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
        if r_leg < 0.025:
            continue
        dx = pt[0] / r_leg
        dy = pt[1] / r_leg
        pz = pt[2]
        cand = np.where((tz_min <= pz + 1e-5) & (tz_max >= pz - 1e-5))[0]
        if len(cand) == 0:
            continue
        D = np.array([dx, dy, 0.0])
        c_t0 = t0[cand]
        c_e1 = e1[cand]
        c_e2 = e2[cand]
        pvec = np.cross(D, c_e2)
        det = np.einsum("ij,ij->i", c_e1, pvec)
        valid = np.abs(det) > 1e-9
        if not np.any(valid):
            continue
        inv_det = np.zeros_like(det)
        inv_det[valid] = 1.0 / det[valid]
        tvec = np.array([0.0, 0.0, pz]) - c_t0
        u = np.einsum("ij,ij->i", tvec, pvec) * inv_det
        valid &= (u >= -1e-4) & (u <= 1.0 + 1e-4)
        if not np.any(valid):
            continue
        qvec = np.cross(tvec, c_e1)
        v = np.einsum("ij,j->i", qvec, D) * inv_det
        valid &= (v >= -1e-4) & (u + v <= 1.0 + 1e-4)
        if not np.any(valid):
            continue
        t_hit = np.einsum("ij,ij->i", c_e2, qvec) * inv_det
        valid &= (t_hit > 0.02)
        if np.any(valid):
            idxs = np.where(valid)[0]
            best_local = idxs[np.argmin(t_hit[idxs])]
            hits.append((pt, r_leg, float(t_hit[best_local]), int(cand[best_local])))
    return hits

sv0 = deform_skirt_hips(np.zeros(len(SKIRT_CHAINS)))

def solve_frame(fr, margin=0.008):
    lpts = leg_points_hips(fr)
    thetas = np.zeros(len(SKIRT_CHAINS), dtype=np.float64)
    hits0 = ray_hit_skirt(lpts, sv0)
    if not any((rl + margin) - rh > 1e-4 for _, rl, rh, _ in hits0):
        return thetas, 0.0, 0.0
    raw_before = max([(rl - rh) for _, rl, rh, _ in hits0] + [0.0])
    for it in range(14):
        sv = sv0 if it == 0 else deform_skirt_hips(thetas)
        hits = hits0 if it == 0 else ray_hit_skirt(lpts, sv)
        max_pen = 0.0
        deltas = np.zeros(len(SKIRT_CHAINS), dtype=np.float64)
        for pt, r_leg, r_hit, ti in hits:
            deficit = (r_leg + margin) - r_hit
            if deficit > 0.0:
                if deficit > max_pen:
                    max_pen = deficit
                lever = max(0.05, 0.01 - pt[2])
                d_ang = math.atan2(deficit, lever) * 0.75
                w = tri_chain_weights[ti]
                w_norm = w / max(1e-6, w.max())
                deltas = np.maximum(deltas, w_norm * d_ang)
        if max_pen <= 1e-4:
            break
        thetas = np.clip(thetas + deltas, 0.0, math.radians(40.0))
        smoothed = thetas.copy()
        n = len(SKIRT_CHAINS)
        for i in range(n):
            smoothed[i] = max(thetas[i], 0.45 * thetas[(i - 1) % n], 0.45 * thetas[(i + 1) % n])
        thetas = smoothed
    sv = deform_skirt_hips(thetas)
    hits = ray_hit_skirt(lpts, sv)
    raw_after = max([(rl - rh) for _, rl, rh, _ in hits] + [0.0])
    return thetas, raw_before, raw_after

MEIKO_ANIMS = [
    ("Idle",      ["mov_cw_cool_idle001_S",      "mov_cw_cool_idle001_L",      "mov_cw_cool_idle001_E"]),
    ("Clap",      ["mov_cw_adult_clap001_S",     "mov_cw_adult_clap001_L",     "mov_cw_adult_clap001_E"]),
    ("Nod",       ["mov_cw_adult_nod001_S",      "mov_cw_adult_nod001_L",      "mov_cw_adult_nod001_E"]),
    ("TiltHead",  ["mov_cw_adult_tilthead001_S", "mov_cw_adult_tilthead001_L", "mov_cw_adult_tilthead001_E"]),
    ("Joy",       ["mov_cw_adult_02joy001_S",    "mov_cw_adult_02joy001_L",    "mov_cw_adult_02joy001_E"]),
    ("Laugh",     ["mov_cw_adult_laugh001_S",    "mov_cw_adult_laugh001_L",    "mov_cw_adult_laugh001_E"]),
    ("ShakeHand", ["mov_cw_adult_shakehand001_S","mov_cw_adult_shakehand001_L","mov_cw_adult_shakehand001_E"]),
    ("Cheki",     ["mov_cw_cool_cheki001_S",     "mov_cw_cool_cheki001_L",     "mov_cw_cool_cheki001_E"]),
]

out_data = {
    "chains": [{"label": lbl, "root_bone": bnames[0], "axis_hips": chain_axes_hips[i].tolist()} for i, (lbl, bnames) in enumerate(SKIRT_CHAINS)],
    "animations": {},
}

for aname, seq in MEIKO_ANIMS:
    frames = []
    for idx_c, cname in enumerate(seq):
        cframes = all_clips[cname]["frames"]
        frames.extend(cframes[1:] if idx_c > 0 and len(cframes) > 1 else cframes)

    arr = np.zeros((len(frames), len(SKIRT_CHAINS)), dtype=np.float64)
    max_b = 0.0
    max_a = 0.0
    # Solve every 2nd frame + endpoints, then linearly interpolate in-between frames
    sample_idx = sorted(set(list(range(0, len(frames), 2)) + [len(frames) - 1]))
    for fi in sample_idx:
        th, pb, pa = solve_frame(frames[fi])
        arr[fi] = th
        if pb > max_b: max_b = pb
        if pa > max_a: max_a = pa
    for i in range(len(sample_idx) - 1):
        a, b = sample_idx[i], sample_idx[i + 1]
        for fi in range(a + 1, b):
            t = (fi - a) / float(b - a)
            arr[fi] = (1.0 - t) * arr[a] + t * arr[b]

    # Gentle temporal smoothing while preserving collision envelope
    if arr.max() > 0.0:
        sm = arr.copy()
        for _ in range(2):
            nxt = sm.copy()
            for fi in range(1, len(frames) - 1):
                nxt[fi] = 0.25 * sm[fi - 1] + 0.50 * sm[fi] + 0.25 * sm[fi + 1]
            sm = np.maximum(nxt, arr)
        arr = sm

    out_data["animations"][aname] = np.round(arr, 5).tolist()
    print(f"Solved {aname:10s} ({len(frames):3d}f): pen {max_b*100:.2f}cm -> {max_a*100:.2f}cm | max_deg={math.degrees(arr.max()):.1f}", flush=True)

with open("scratch/meiko_skirt_thetas.json", "w", encoding="utf-8") as f:
    json.dump(out_data, f)
print("Saved scratch/meiko_skirt_thetas.json", flush=True)
