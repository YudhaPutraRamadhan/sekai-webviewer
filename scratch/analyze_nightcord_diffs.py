import json, math

d = json.load(open('scratch/compare_nightcord_archetypes.json', encoding='utf-8-sig'))
rest = {b['bone_name']: b for b in d['rest_pose']}

def qa(q1, q2):
    return 2 * math.degrees(math.acos(min(1.0, abs(sum(a*b for a, b in zip(q1, q2))))))

def dist3(p1, p2):
    return math.sqrt(sum((a-b)**2 for a, b in zip(p1, p2)))

archs = ['cw_silent', 'cw_normal', 'cw_cute', 'cw_cool']

print("=== 1. IDLE001_L COMPARISON ===")
for a in archs:
    cn = f"mov_{a}_idle001_L"
    f0 = d['clips'][cn]['frames'][0]['bones']
    lh = [round(x, 3) for x in f0['LeftHand']['wp']]
    rh = [round(x, 3) for x in f0['RightHand']['wp']]
    la = qa(rest['LeftArm']['world_rot'], f0['LeftArm']['wr'])
    ra = qa(rest['RightArm']['world_rot'], f0['RightArm']['wr'])
    lf = qa(rest['LeftForeArm']['world_rot'], f0['LeftForeArm']['wr'])
    rf = qa(rest['RightForeArm']['world_rot'], f0['RightForeArm']['wr'])
    hd = qa(rest['Head']['world_rot'], f0['Head']['wr'])
    print(f"  {a:10s} | LArm={la:5.1f}° RArm={ra:5.1f}° LFore={lf:5.1f}° RFore={rf:5.1f}° Head={hd:4.1f}° | LHand={lh} RHand={rh}")

print("\n=== 2. CLAP001_L (Clap height & motion) ===")
for a in archs:
    cn = f"mov_{a}_clap001_L"
    fr = d['clips'][cn]['frames']
    dur = d['clips'][cn]['duration']
    y_l = sum(f['bones']['LeftHand']['wp'][1] for f in fr)/len(fr)
    y_r = sum(f['bones']['RightHand']['wp'][1] for f in fr)/len(fr)
    hm = max(qa(fr[0]['bones']['Head']['wr'], f['bones']['Head']['wr']) for f in fr)
    hip_dy = max(f['bones']['Hips']['wp'][1] for f in fr) - min(f['bones']['Hips']['wp'][1] for f in fr)
    ra_end = [round(x, 3) for x in fr[0]['bones']['RightHand']['wp']]
    la_end = [round(x, 3) for x in fr[0]['bones']['LeftHand']['wp']]
    print(f"  {a:10s} ({dur:.2f}s) | HandY={y_l:.3f}/{y_r:.3f} | HeadMove={hm:4.1f}° | HipBounce={hip_dy*100:.2f}cm | f0 RHand={ra_end} LHand={la_end}")

print("\n=== 3. NOD001_S (Arm posture & nod amplitude) ===")
for a in archs:
    cn = f"mov_{a}_nod001_S"
    fr = d['clips'][cn]['frames']
    dur = d['clips'][cn]['duration']
    hm = max(qa(fr[0]['bones']['Head']['wr'], f['bones']['Head']['wr']) for f in fr)
    f_end = fr[-1]['bones']
    rh = [round(x, 3) for x in f_end['RightHand']['wp']]
    lh = [round(x, 3) for x in f_end['LeftHand']['wp']]
    ra = qa(rest['RightArm']['world_rot'], f_end['RightArm']['wr'])
    la = qa(rest['LeftArm']['world_rot'], f_end['LeftArm']['wr'])
    print(f"  {a:10s} ({dur:.2f}s) | HeadMove={hm:4.1f}° | End Arm R={ra:4.1f}° L={la:4.1f}° | End RHand={rh} LHand={lh}")

print("\n=== 4. TILTHEAD001_S (Arm posture & head tilt) ===")
for a in archs:
    cn = f"mov_{a}_tilthead001_S"
    fr = d['clips'][cn]['frames']
    dur = d['clips'][cn]['duration']
    hm = max(qa(fr[0]['bones']['Head']['wr'], f['bones']['Head']['wr']) for f in fr)
    f_end = fr[-1]['bones']
    rh = [round(x, 3) for x in f_end['RightHand']['wp']]
    lh = [round(x, 3) for x in f_end['LeftHand']['wp']]
    ra = qa(rest['RightArm']['world_rot'], f_end['RightArm']['wr'])
    la = qa(rest['LeftArm']['world_rot'], f_end['LeftArm']['wr'])
    print(f"  {a:10s} ({dur:.2f}s) | HeadMove={hm:4.1f}° | End Arm R={ra:4.1f}° L={la:4.1f}° | End RHand={rh} LHand={lh}")
