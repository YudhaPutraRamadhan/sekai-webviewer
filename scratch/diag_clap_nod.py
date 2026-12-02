import json, math

rig = json.load(open('scratch/kanade_full_rig_data.json'))
print('All bone names & parents in kanade_full_rig_data.json:')
bpos = rig['bone_positions_blender']
for i, (bn, bp) in enumerate(zip(rig['bone_names'], rig['bone_parents'])):
    if any(k in bn.lower() for k in ['arm', 'hand', 'shoulder', 'head', 'neck', 'spine', 'hips', 'twist', 'jacket', 'cloth', 'sleeve']):
        pos = [round(x, 4) for x in bpos[bn]]
        print(f"  {i:2d}: {bn:25s} | parent={bp:20s} | pos={pos}")

# Check vertex weights count per arm/twist/shoulder bone
from collections import Counter
wc = Counter()
for vw in rig['vertex_weights']:
    for bn, w in vw.items():
        if w > 0.01:
            wc[bn] += 1
print("\nVertex weight counts for arm/shoulder/twist bones:")
for bn in sorted(wc):
    if any(k in bn.lower() for k in ['arm', 'hand', 'shoulder', 'twist', 'jacket', 'sleeve']):
        print(f"  {bn:25s}: {wc[bn]} verts")

sc = json.load(open('scratch/kanade_sampled_clips.json', encoding='utf-8-sig'))
rest = {b['bone_name']: b for b in sc['rest_pose']}

def quat_angle(q1, q2):
    dot = abs(sum(a*b for a, b in zip(q1, q2)))
    return 2 * math.degrees(math.acos(min(1.0, dot)))

for cn in ['mov_cw_silent_clap001_L', 'mov_cw_silent_nod001_L']:
    print(f"\n=== Motion range in {cn} ===")
    frames = sc['clips'][cn]['frames']
    for bn in rig['bone_names']:
        if bn not in frames[0]['bones']:
            continue
        rq = rest[bn]['world_rot']
        angs = [quat_angle(rq, fr['bones'][bn]['wr']) for fr in frames]
        f0q = frames[0]['bones'][bn]['wr']
        move_angs = [quat_angle(f0q, fr['bones'][bn]['wr']) for fr in frames]
        if max(angs) > 1.0 or max(move_angs) > 0.5:
            print(f"  {bn:22s} | offset_from_rest={min(angs):.1f}..{max(angs):.1f} deg | anim_motion={max(move_angs):.1f} deg")
