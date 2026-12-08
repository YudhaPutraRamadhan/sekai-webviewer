import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import zlib
import UnityPy

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
OUT_ROOT = os.path.join("web_viewer", "live2d")
CATALOG_PATH = os.path.join("web_viewer", "live2d_catalog.json")

UnityPy.config.FALLBACK_UNITY_VERSION = "2020.3.34f1"
XOR_MASK = b"\xff\xff\xff\xff\xff\x00\x00\x00"


def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4:
        return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)


def load_files_map() -> dict:
    with open("files_list.txt", "r", encoding="utf-8", errors="ignore") as f:
        return {line.strip().split("/")[-1]: line.strip() for line in f if line.strip()}


def u32_to_f32(u: int) -> float:
    return struct.unpack("<f", struct.pack("<I", u & 0xFFFFFFFF))[0]


def build_crc_map(moc_bytes: bytes) -> dict:
    ids = set(re.findall(rb"[A-Za-z_][A-Za-z0-9_]{2,63}", moc_bytes))
    crc_map = {}
    for raw in ids:
        name = raw.decode("ascii", errors="ignore")
        if name.startswith("Param"):
            for prefix in ("Parameters/", ""):
                crc_map[zlib.crc32((prefix + name).encode())] = ("Parameter", name)
        elif name.startswith("Part"):
            for prefix in ("Parts/", ""):
                crc_map[zlib.crc32((prefix + name).encode())] = ("PartOpacity", name)
    return crc_map


def decode_streamed_clip(sdata: list, curve_count: int, stop_time: float) -> dict:
    """Return {curve_idx: [(time, value), ...]} from Unity StreamedClip uint32 array."""
    curves = {i: [] for i in range(curve_count)}
    pos = 0
    n = len(sdata)
    while pos + 1 < n:
        t = u32_to_f32(sdata[pos])
        key_count = sdata[pos + 1]
        pos += 2
        if pos + key_count * 5 > n:
            break
        clamped_t = 0.0 if t < -1e10 else (stop_time if t > 1e10 else t)
        for _ in range(key_count):
            idx = sdata[pos]
            val = u32_to_f32(sdata[pos + 4])
            pos += 5
            if idx < curve_count:
                if curves[idx] and abs(curves[idx][-1][0] - clamped_t) < 1e-5:
                    curves[idx][-1] = (clamped_t, val)
                else:
                    curves[idx].append((clamped_t, val))
    return curves


def decode_dense_clip(dclip: dict, start_idx: int, curve_count: int) -> dict:
    curves = {i: [] for i in range(curve_count)}
    frame_count = dclip.get("m_FrameCount", 0)
    dense_count = dclip.get("m_CurveCount", 0)
    sample_rate = dclip.get("m_SampleRate", 60.0) or 60.0
    begin_time = dclip.get("m_BeginTime", 0.0)
    samples = dclip.get("m_SampleArray", [])
    if dense_count <= 0 or frame_count <= 0 or not samples:
        return curves
    for f in range(frame_count):
        t = begin_time + f / sample_rate
        base = f * dense_count
        for i in range(curve_count):
            idx = base + i
            if idx < len(samples):
                curves[i].append((t, float(samples[idx])))
    return curves


def clip_to_motion3(clip_tree: dict, crc_map: dict, fade_in: float = 0.5, fade_out: float = 0.5) -> dict:
    mc = clip_tree.get("m_MuscleClip", {})
    stop_time = max(0.033, float(mc.get("m_StopTime", 1.0)))
    mclip = mc.get("m_Clip", {}).get("data", {})
    bindings = clip_tree.get("m_ClipBindingConstant", {}).get("genericBindings", [])

    sclip = mclip.get("m_StreamedClip", {})
    s_count = int(sclip.get("curveCount", 0))
    s_curves = decode_streamed_clip(sclip.get("data", []), s_count, stop_time)

    dclip = mclip.get("m_DenseClip", {})
    d_count = int(dclip.get("m_CurveCount", 0))
    d_curves = decode_dense_clip(dclip, s_count, d_count)

    c_data = mclip.get("m_ConstantClip", {}).get("data", [])

    out_curves = []
    total_pts = 0
    for idx, b in enumerate(bindings):
        target_info = crc_map.get(b.get("path", 0))
        if not target_info:
            continue
        target_type, target_id = target_info

        if idx < s_count:
            pts = s_curves.get(idx, [])
        elif idx < s_count + d_count:
            pts = d_curves.get(idx - s_count, [])
        else:
            c_idx = idx - s_count - d_count
            val = float(c_data[c_idx]) if c_idx < len(c_data) else 0.0
            pts = [(0.0, val), (stop_time, val)]

        if not pts:
            continue
        if len(pts) == 1:
            pts = [(0.0, pts[0][1]), (stop_time, pts[0][1])]
        elif pts[-1][0] < stop_time - 1e-4:
            pts.append((stop_time, pts[-1][1]))

        segments = [round(pts[0][0], 4), round(pts[0][1], 4)]
        for t, v in pts[1:]:
            segments.extend([0, round(t, 4), round(v, 4)])

        total_pts += len(segments)
        out_curves.append({
            "Target": target_type,
            "Id": target_id,
            "FadeInTime": round(fade_in, 3),
            "FadeOutTime": round(fade_out, 3),
            "Segments": segments,
        })

    return {
        "Version": 3,
        "Meta": {
            "Duration": round(stop_time, 4),
            "Fps": 30.0,
            "Loop": True,
            "AreBeziersRestricted": True,
            "CurveCount": len(out_curves),
            "TotalSegmentCount": sum(max(1, (len(c["Segments"]) - 2) // 3) for c in out_curves),
            "TotalPointCount": total_pts,
            "UserDataCount": 0,
            "TotalUserDataSize": 0,
        },
        "Curves": out_curves,
    }


def pull_bundle(fmap: dict, bundle_name: str, local_path: str) -> bool:
    h = hashlib.md5(bundle_name.encode()).hexdigest()
    remote = fmap.get(h)
    if not remote:
        print(f"WARN bundle not found in files_list.txt: {bundle_name}")
        return False
    subprocess.run([ADB, "pull", remote, local_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return os.path.exists(local_path)


def extract_live2d_model(fmap: dict, model_key: str, motion_key: str, display_name: str, unit: str):
    model_dir = os.path.join(OUT_ROOT, model_key)
    motions_dir = os.path.join(model_dir, "motions")
    facials_dir = os.path.join(model_dir, "facials")
    os.makedirs(motions_dir, exist_ok=True)
    os.makedirs(facials_dir, exist_ok=True)

    tmp_m = os.path.join("scratch", f"temp_l2d_m_{model_key}.bundle")
    tmp_a = os.path.join("scratch", f"temp_l2d_a_{model_key}.bundle")

    try:
        if not pull_bundle(fmap, f"live2d/model/{model_key}", tmp_m):
            return None
        env_m = UnityPy.load(deobfuscate(open(tmp_m, "rb").read()))

        moc_bytes = b""
        model3_json = {}
        physics3_bytes = b""
        textures = {}
        build_data = {}

        for obj in env_m.objects:
            if obj.type.name == "TextAsset":
                d = obj.read()
                raw = bytes(d.m_Script.encode("utf-8", "surrogateescape")) if isinstance(d.m_Script, str) else bytes(d.m_Script)
                if d.m_Name.endswith(".moc3"):
                    moc_bytes = raw
                elif d.m_Name.endswith(".model3"):
                    model3_json = json.loads(raw.decode("utf-8", errors="ignore"))
                elif d.m_Name.endswith(".physics3"):
                    physics3_bytes = raw
            elif obj.type.name == "Texture2D":
                d = obj.read()
                textures[d.m_Name] = d.image
            elif obj.type.name == "MonoBehaviour":
                d = obj.read()
                if d.m_Name == "BuildModelData":
                    build_data = obj.read_typetree()

        if not moc_bytes or not model3_json:
            print(f"ERR missing moc3 or model3 in {model_key}")
            return None

        refs = model3_json.get("FileReferences", {})
        moc_name = refs.get("Moc", f"{model_key}.moc3")
        with open(os.path.join(model_dir, moc_name), "wb") as f:
            f.write(moc_bytes)

        phys_name = refs.get("Physics")
        if phys_name and physics3_bytes:
            with open(os.path.join(model_dir, phys_name), "wb") as f:
                f.write(physics3_bytes)

        for tex_rel in refs.get("Textures", []):
            tex_base = os.path.splitext(os.path.basename(tex_rel))[0]
            if tex_base in textures:
                tex_out = os.path.join(model_dir, tex_rel)
                os.makedirs(os.path.dirname(tex_out), exist_ok=True)
                textures[tex_base].save(tex_out)

        crc_map = build_crc_map(moc_bytes)
        all_ids = {v[1] for v in crc_map.values()}
        eye_ids = [pid for pid in ("ParamEyeLOpen", "ParamEyeROpen") if pid in all_ids]
        lip_ids = [pid for pid in ("ParamMouthOpenY",) if pid in all_ids]
        model3_json["Groups"] = [
            {"Target": "Parameter", "Name": "EyeBlink", "Ids": eye_ids},
            {"Target": "Parameter", "Name": "LipSync", "Ids": lip_ids},
        ]

        motion_entries = {}
        facial_entries = {}

        def process_env_clips(env):
            meta_by_name = {}
            clips = {}
            for obj in env.objects:
                if obj.type.name == "AnimationClip":
                    t = obj.read_typetree()
                    clips[t.get("m_Name", "")] = t
                elif obj.type.name == "MonoBehaviour":
                    d = obj.read()
                    if d.m_Name not in ("BuildModelData", "BuildMotionData"):
                        try:
                            meta_by_name[d.m_Name] = obj.read_typetree()
                        except Exception:
                            pass

            for cname, clip_tree in clips.items():
                if not cname:
                    continue
                meta = meta_by_name.get(cname, {})
                fi = float(meta.get("FadeInTime", 0.5))
                fo = float(meta.get("FadeOutTime", 0.5))
                m3 = clip_to_motion3(clip_tree, crc_map, fi, fo)
                if cname.startswith("face_"):
                    rel = f"facials/{cname}.motion3.json"
                    with open(os.path.join(model_dir, rel), "w", encoding="utf-8") as f:
                        json.dump(m3, f)
                    facial_entries[cname] = rel
                else:
                    rel = f"motions/{cname}.motion3.json"
                    with open(os.path.join(model_dir, rel), "w", encoding="utf-8") as f:
                        json.dump(m3, f)
                    motion_entries[cname] = rel

        process_env_clips(env_m)

        if motion_key and pull_bundle(fmap, f"live2d/motion/{motion_key}", tmp_a):
            env_a = UnityPy.load(deobfuscate(open(tmp_a, "rb").read()))
            process_env_clips(env_a)

        model3_name = f"{os.path.splitext(moc_name)[0]}.model3.json"
        with open(os.path.join(model_dir, model3_name), "w", encoding="utf-8") as f:
            json.dump(model3_json, f, indent=2)

        motions_sorted = sorted(motion_entries.keys())
        facials_sorted = sorted(facial_entries.keys())
        print(f"Extracted {model_key}: {len(motions_sorted)} motions, {len(facials_sorted)} facials -> {model_dir}")

        return {
            "id": model_key,
            "name": display_name,
            "unit": unit,
            "model3": f"live2d/{model_key}/{model3_name}",
            "motions": [{"name": k, "file": motion_entries[k]} for k in motions_sorted],
            "facials": [{"name": k, "file": facial_entries[k]} for k in facials_sorted],
        }
    finally:
        for p in (tmp_m, tmp_a):
            if os.path.exists(p):
                os.remove(p)


def main():
    parser = argparse.ArgumentParser(description="Extract Project SEKAI Live2D models and motions.")
    parser.add_argument("--model", default="v2_01ichika_casual", help="Live2D model bundle name.")
    parser.add_argument("--motion", default="v2_01ichika_motion_base", help="Live2D motion bundle name.")
    parser.add_argument("--name", default="Ichika Hoshino (Casual v2)", help="Display name.")
    parser.add_argument("--unit", default="Leo_need", help="Unit key.")
    args = parser.parse_args()

    fmap = load_files_map()
    entry = extract_live2d_model(fmap, args.model, args.motion, args.name, args.unit)
    if not entry:
        return

    catalog = {"models": []}
    if os.path.exists(CATALOG_PATH):
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            catalog = json.load(f)

    models = [m for m in catalog.get("models", []) if m.get("id") != entry["id"]]
    models.append(entry)
    catalog["models"] = models
    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Updated {CATALOG_PATH} ({len(models)} model(s)).")


if __name__ == "__main__":
    main()
