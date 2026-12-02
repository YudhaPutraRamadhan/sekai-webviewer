import json, math

d = json.load(open('scratch/kanade_all_phases.json', encoding='utf-8-sig'))
rest = {b['bone_name']: b for b in d['rest_pose']}

def qa(q1, q2):
    return 2 * math.degrees(math.acos(min(1.0, abs(sum(a*b for a, b in zip(q1, q2))))))

poses = ['idle001', 'clap001', 'nod001', 'nod006', 'tilthead001', 'lookdown001']
for p in poses:
    print(f"\n=== {p} ===")
    for ph in ['S', 'L', 'E']:
        cn = f"mov_cw_silent_{p}_{ph}"
        if cn not in d['clips']:
            print(f"  {ph}: MISSING")
            continue
        fr = d['clips'][cn]['frames']
        hm = max(qa(fr[0]['bones']['Head']['wr'], f['bones']['Head']['wr']) for f in fr)
        sm = max(qa(fr[0]['bones']['Spine1']['wr'], f['bones']['Spine1']['wr']) for f in fr)
        rm = max(qa(fr[0]['bones']['RightArm']['wr'], f['bones']['RightArm']['wr']) for f in fr)
        lm = max(qa(fr[0]['bones']['LeftArm']['wr'], f['bones']['LeftArm']['wr']) for f in fr)
        h_start = qa(rest['Head']['world_rot'], fr[0]['bones']['Head']['wr'])
        h_end = qa(rest['Head']['world_rot'], fr[-1]['bones']['Head']['wr'])
        r_start = qa(rest['RightArm']['world_rot'], fr[0]['bones']['RightArm']['wr'])
        r_end = qa(rest['RightArm']['world_rot'], fr[-1]['bones']['RightArm']['wr'])
        print(f"  _{ph} ({len(fr):2d}f, {d['clips'][cn]['duration']:.2f}s) | move Head={hm:4.1f}° Spine1={sm:4.1f}° RArm={rm:4.1f}° LArm={lm:4.1f}° | Head(0->end)={h_start:4.1f}->{h_end:4.1f} | RArm(0->end)={r_start:4.1f}->{r_end:4.1f}")
    # Boundary checks
    s_fr = d['clips'][f"mov_cw_silent_{p}_S"]['frames']
    l_fr = d['clips'][f"mov_cw_silent_{p}_L"]['frames']
    e_fr = d['clips'][f"mov_cw_silent_{p}_E"]['frames']
    sl_diff = max(qa(s_fr[-1]['bones'][b]['wr'], l_fr[0]['bones'][b]['wr']) for b in ['Hips','Spine1','Head','RightArm','LeftArm'])
    le_diff = max(qa(l_fr[-1]['bones'][b]['wr'], e_fr[0]['bones'][b]['wr']) for b in ['Hips','Spine1','Head','RightArm','LeftArm'])
    es_diff = max(qa(e_fr[-1]['bones'][b]['wr'], s_fr[0]['bones'][b]['wr']) for b in ['Hips','Spine1','Head','RightArm','LeftArm'])
    print(f"  Boundary diffs (max deg): S->L={sl_diff:.2f}°, L->E={le_diff:.2f}°, E->S={es_diff:.2f}°")
