import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import zlib
import msgpack
import UnityPy

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
REMOTE_ABI = "/sdcard/Android/data/com.sega.pjsekai/files/data/AssetBundleInfo"
OUT_ROOT = os.path.join("web_viewer", "live2d")
SHARED_MOTIONS_ROOT = os.path.join(OUT_ROOT, "_motions")
CATALOG_PATH = os.path.join("web_viewer", "live2d_catalog.json")

UnityPy.config.FALLBACK_UNITY_VERSION = "2020.3.34f1"
XOR_MASK = b"\xff\xff\xff\xff\xff\x00\x00\x00"

CHARACTER_REGISTRY = {
    "01ichika": ("Ichika Hoshino", "Leo_need", "ichika"),
    "02saki": ("Saki Tenma", "Leo_need", "saki"),
    "03honami": ("Honami Mochizuki", "Leo_need", "honami"),
    "04shiho": ("Shiho Hinomori", "Leo_need", "shiho"),
    "05minori": ("Minori Hanasato", "More_More_Jump", "minori"),
    "06haruka": ("Haruka Kiritani", "More_More_Jump", "haruka"),
    "07airi": ("Airi Momoi", "More_More_Jump", "airi"),
    "08shizuku": ("Shizuku Hinomori", "More_More_Jump", "shizuku"),
    "09kohane": ("Kohane Azusawa", "Vivid_Bad_Squad", "kohane"),
    "10an": ("An Shiraishi", "Vivid_Bad_Squad", "an"),
    "11akito": ("Akito Shinonome", "Vivid_Bad_Squad", "akito"),
    "12touya": ("Toya Aoyagi", "Vivid_Bad_Squad", "touya"),
    "13tsukasa": ("Tsukasa Tenma", "Wonderlands_Showtime", "tsukasa"),
    "14emu": ("Emu Otori", "Wonderlands_Showtime", "emu"),
    "15nene": ("Nene Kusanagi", "Wonderlands_Showtime", "nene"),
    "16rui": ("Rui Kamishiro", "Wonderlands_Showtime", "rui"),
    "17kanade": ("Kanade Yoisaki", "Nightcord_25ji", "kanade"),
    "18mafuyu": ("Mafuyu Asahina", "Nightcord_25ji", "mafuyu"),
    "19ena": ("Ena Shinonome", "Nightcord_25ji", "ena"),
    "20mizuki": ("Mizuki Akiyama", "Nightcord_25ji", "mizuki"),
    "21miku": ("Hatsune Miku", "Virtual_Singer", "miku"),
    "22rin": ("Kagamine Rin", "Virtual_Singer", "rin"),
    "23len": ("Kagamine Len", "Virtual_Singer", "len"),
    "24luka": ("Megurine Luka", "Virtual_Singer", "luka"),
    "25meiko": ("MEIKO", "Virtual_Singer", "meiko"),
    "26kaito": ("KAITO", "Virtual_Singer", "kaito"),
}

COSTUME_LABELS = {
    "casual": "Casual",
    "casual_black": "Casual (Silhouette)",
    "casual_night": "Casual (Night)",
    "cloth001": "Casual",
    "cloth002": "Casual 2",
    "normal": "School Uniform",
    "school": "School Uniform",
    "school01": "School Uniform",
    "school02": "School Uniform 2",
    "unit": "Unit Outfit",
    "culture": "School Festival",
    "culture02": "School Festival 2",
    "sports": "Sportswear",
    "sports02": "Sportswear 2",
    "swim": "Swimsuit",
    "jc": "Junior High Uniform",
    "vest": "Vest",
    "coat": "Winter Coat",
    "yukata": "Yukata",
    "pajama": "Pajamas",
    "pajamas": "Pajamas",
    "parttime": "Part-Time Uniform",
    "tenniswear": "Tennis Wear",
    "wedding": "Wedding",
    "yumeyume": "YumeYume",
    "lesson": "Lesson Wear",
    "fancostume": "Stage Costume",
    "fancostume_live01": "Stage Costume (Live 1)",
    "fancostume_live02": "Stage Costume (Live 2)",
    "fancostume_zoom": "Stage Costume (Zoom)",
    "priestess": "Shrine Maiden",
    "archery": "Archery (Kyudo)",
    "cheerful": "Cheerleader",
    "ponytail": "Ponytail",
    "tuxedo": "Tuxedo",
    "police": "Police",
    "popdrop": "PopDrop",
    "maskcloth002": "Casual 2 (Masked)",
    "asuran": "ASRUN Outfit",
    "sanisani": "SaniSani Outfit",
    "qt": "QT Outfit",
    "qtnormal": "School Uniform (QT)",
    "enst": "Ensemble Stars! Collab",
    "casual_zoom": "Casual (Zoom)",
    "longnormal": "School Uniform (Long Hair)",
    "longunit": "Unit Outfit (Long Hair)",
    "longunit_black": "Unit Outfit (Long Hair, Silhouette)",
    "unit_black": "Unit Outfit (Silhouette)",
    "unit_black_zoom": "Unit Outfit (Silhouette, Zoom)",
    "unit_nls": "Unit Outfit (Alt)",
    "cloth01black": "Casual (Silhouette)",
    "christmas": "Christmas",
    "dc": "Stage Outfit (DC)",
    "liondance": "Lion Dance",
    "igs_princess": "Princess Costume",
    "black": "Silhouette",
    "april2022": "April Fools' 2022",
    "april2023": "April Fools' 2023",
    "april2024": "April Fools' 2024",
    "april2025": "April Fools' 2025",
    "april2025_school": "April Fools' 2025 (School)",
    "april2026": "April Fools' 2026",
    "april2026_transform": "April Fools' 2026 (Transform)",
    "april001": "April Fools' (Early)",
    "casualblack": "Casual (Silhouette)",
    "darkcloth001": "Casual (Dark)",
    "darkunit": "Unit Outfit (Dark)",
    "jc_cloth": "Junior High Casual",
    "jccloth": "Junior High Casual",
    "school01_02": "School Uniform (Alt)",
    "school01_zoom": "School Uniform (Zoom)",
    "school_back": "School Uniform (Back)",
    "school_back02": "School Uniform (Back 2)",
    "school_v1_back": "School Uniform v1 (Back)",
    "culture_02": "School Festival (Alt)",
    "culture_back": "School Festival (Back)",
    "still_nig19": "Story Still (N25-19)",
    # Virtual Singer Original & SEKAI variants
    "normalblack": "Original (Silhouette)",
    "normal_black": "Original (Silhouette)",
    "band": "Leo/need (Band)",
    "bandblack": "Leo/need (Band, Silhouette)",
    "band_black": "Leo/need (Band, Silhouette)",
    "band_april2025": "Leo/need (April Fools' 2025)",
    "band_april2026": "Leo/need (April Fools' 2026)",
    "idol": "MORE MORE JUMP! (Idol)",
    "idolblack": "MORE MORE JUMP! (Idol, Silhouette)",
    "idol_april2025": "MORE MORE JUMP! (April Fools' 2025)",
    "idol_april2026": "MORE MORE JUMP! (April Fools' 2026)",
    "street": "Vivid BAD SQUAD (Street)",
    "streetblack": "Vivid BAD SQUAD (Street, Silhouette)",
    "street_april2025": "Vivid BAD SQUAD (April Fools' 2025)",
    "street_april2026": "Vivid BAD SQUAD (April Fools' 2026)",
    "wonder": "Wonderlands×Showtime (Wonder)",
    "wonderblack": "Wonderlands×Showtime (Wonder, Silhouette)",
    "wonder_april2025": "Wonderlands×Showtime (April Fools' 2025)",
    "wonder_april2026": "Wonderlands×Showtime (April Fools' 2026)",
    "night": "25-ji, Nightcord de. (Night)",
    "night_april2025": "25-ji, Nightcord de. (April Fools' 2025)",
    "night_april2026": "25-ji, Nightcord de. (April Fools' 2026)",
}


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


def load_bundle_names_from_device() -> set:
    tmp = os.path.join("scratch", "temp_AssetBundleInfo.bin")
    try:
        subprocess.run([ADB, "pull", REMOTE_ABI, tmp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(tmp, "rb") as f:
            raw = f.read()
        u = msgpack.Unpacker(raw=False, strict_map_key=False)
        u.feed(raw)
        data = next(u)
        bundles = data.get("bundles", {}) if isinstance(data, dict) else {}
        return set(str(k) for k in bundles.keys())
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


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


def decode_dense_clip(dclip: dict, curve_count: int) -> dict:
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
    d_curves = decode_dense_clip(dclip, d_count)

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
        return False
    subprocess.run([ADB, "pull", remote, local_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return os.path.exists(local_path)


def collect_motion_required_hands(m3: dict) -> list:
    req = []
    for c in m3.get("Curves", []):
        cid = c.get("Id", "")
        if not cid.startswith("ParamHand"):
            continue
        segs = c.get("Segments", [])
        vals = ([segs[1]] if len(segs) >= 2 else []) + segs[4::3]
        if any(v > 0.5 for v in vals):
            req.append(cid)
    return req


def extract_clips_from_env(env, crc_map: dict, out_dir: str) -> tuple:
    motions_dir = os.path.join(out_dir, "motions")
    facials_dir = os.path.join(out_dir, "facials")
    os.makedirs(motions_dir, exist_ok=True)
    os.makedirs(facials_dir, exist_ok=True)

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

    motions = []
    facials = []
    motion_hands = {}
    for cname, clip_tree in sorted(clips.items()):
        if not cname:
            continue
        meta = meta_by_name.get(cname, {})
        fi = float(meta.get("FadeInTime", 0.5))
        fo = float(meta.get("FadeOutTime", 0.5))
        m3 = clip_to_motion3(clip_tree, crc_map, fi, fo)
        if re.match(r"^face\s*_", cname, re.I):
            with open(os.path.join(facials_dir, f"{cname}.motion3.json"), "w", encoding="utf-8") as f:
                json.dump(m3, f)
            facials.append(cname)
        else:
            with open(os.path.join(motions_dir, f"{cname}.motion3.json"), "w", encoding="utf-8") as f:
                json.dump(m3, f)
            motions.append(cname)
            req_h = collect_motion_required_hands(m3)
            if req_h:
                motion_hands[cname] = req_h
    return motions, facials, motion_hands


def resolve_motion_base_key(model_key: str, all_bundles: set) -> str:
    direct = f"{model_key}_motion_base"
    if f"live2d/motion/{direct}" in all_bundles:
        return direct
    m = re.match(r"^((?:v2_)?\d+[a-z]+)_", model_key)
    if m:
        cand = f"{m.group(1)}_motion_base"
        if f"live2d/motion/{cand}" in all_bundles:
            return cand
    return ""


def describe_costume(model_key: str, char_code: str) -> tuple:
    """Return (costume_label, version_tag, sort_order)."""
    if model_key.startswith("v2_sub_child10_"):
        return ("Childhood (Middle)", "sub", (3, "01"))
    if model_key.startswith("v2_sub_child_"):
        return ("Childhood (Young)", "sub", (3, "02"))

    is_v2 = model_key.startswith("v2_")
    prefix = f"v2_{char_code}_" if is_v2 else f"{char_code}_"
    suffix = model_key[len(prefix):] if model_key.startswith(prefix) else model_key
    is_vs = char_code[:2] in ("21", "22", "23", "24", "25", "26")
    if is_vs and suffix == "normal":
        label = "Original"
    else:
        label = COSTUME_LABELS.get(suffix) or suffix.replace("_", " ").title()
    ver = "v2" if is_v2 else "v1"
    # Prioritize Original, Casual, School Uniform, Unit Outfit at the top of each version group
    priority_map = {
        "Original": "00",
        "Casual": "01",
        "School Uniform": "02",
        "Unit Outfit": "03",
        "Junior High Uniform": "04",
        "School Festival": "05",
        "School Festival 2": "06",
        "Sportswear": "07",
        "Sportswear 2": "08",
        "Swimsuit": "09",
    }
    p_rank = priority_map.get(label, f"50_{label}")
    return (label, ver, (1 if is_v2 else 2, p_rank))


def extract_shared_motion_set(fmap: dict, motion_key: str, crc_map: dict, extracted_sets: dict) -> dict:
    if not motion_key:
        return {"motions": [], "facials": []}
    if motion_key in extracted_sets:
        return extracted_sets[motion_key]

    out_dir = os.path.join(SHARED_MOTIONS_ROOT, motion_key)
    tmp_a = os.path.join("scratch", f"temp_l2d_mot_{motion_key}.bundle")
    try:
        if not pull_bundle(fmap, f"live2d/motion/{motion_key}", tmp_a):
            print(f"WARN motion bundle missing in files_list.txt: {motion_key}")
            return {"motions": [], "facials": []}
        env_a = UnityPy.load(deobfuscate(open(tmp_a, "rb").read()))
        motions, facials, motion_hands = extract_clips_from_env(env_a, crc_map, out_dir)
        res = {"motions": motions, "facials": facials, "motionHands": motion_hands}
        extracted_sets[motion_key] = res
        print(f"  [MotionSet] {motion_key}: {len(motions)} motions, {len(facials)} facials")
        return res
    finally:
        if os.path.exists(tmp_a):
            os.remove(tmp_a)


def extract_single_model(fmap: dict, all_bundles: set, model_key: str, char_code: str, char_name: str, unit: str, extracted_sets: dict):
    model_dir = os.path.join(OUT_ROOT, model_key)
    # Clean legacy per-model motion/facial dirs before re-extracting only extra clips
    for sub in ("motions", "facials"):
        p = os.path.join(model_dir, sub)
        if os.path.exists(p):
            shutil.rmtree(p)
    os.makedirs(model_dir, exist_ok=True)

    tmp_m = os.path.join("scratch", f"temp_l2d_mod_{model_key}.bundle")
    try:
        if not pull_bundle(fmap, f"live2d/model/{model_key}", tmp_m):
            return None
        env_m = UnityPy.load(deobfuscate(open(tmp_m, "rb").read()))

        moc_bytes = b""
        model3_json = {}
        physics3_bytes = b""
        textures = {}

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
                textures[d.m_Name.lower()] = d.image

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
            tex_base = os.path.splitext(os.path.basename(tex_rel))[0].lower()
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

        model3_name = f"{os.path.splitext(moc_name)[0]}.model3.json"
        with open(os.path.join(model_dir, model3_name), "w", encoding="utf-8") as f:
            json.dump(model3_json, f, indent=2)

        motion_key = resolve_motion_base_key(model_key, all_bundles)
        base_set = extract_shared_motion_set(fmap, motion_key, crc_map, extracted_sets)

        extra_m, extra_f, extra_m_hands = extract_clips_from_env(env_m, crc_map, model_dir)
        base_m_set = set(base_set.get("motions", []))
        base_f_set = set(base_set.get("facials", []))
        # Remove duplicate clip files that are already identical in shared motionBase
        unique_extra_m = []
        unique_extra_m_hands = {}
        for cname in extra_m:
            if cname in base_m_set:
                dup = os.path.join(model_dir, "motions", f"{cname}.motion3.json")
                if os.path.exists(dup):
                    os.remove(dup)
            else:
                unique_extra_m.append(cname)
                if cname in extra_m_hands:
                    unique_extra_m_hands[cname] = extra_m_hands[cname]

        unique_extra_f = []
        for cname in extra_f:
            if cname in base_f_set:
                dup = os.path.join(model_dir, "facials", f"{cname}.motion3.json")
                if os.path.exists(dup):
                    os.remove(dup)
            else:
                unique_extra_f.append(cname)

        costume_label, ver_tag, sort_key = describe_costume(model_key, char_code)
        print(f"  [Model] {model_key:28s} -> {costume_label} ({ver_tag}) | base={motion_key} (+{len(unique_extra_m)} extra)")

        return sort_key, {
            "id": model_key,
            "character": char_name,
            "costumeLabel": costume_label,
            "version": ver_tag,
            "name": f"{char_name} ({costume_label} • {ver_tag})",
            "unit": unit,
            "model3": f"live2d/{model_key}/{model3_name}",
            "motionBase": motion_key,
            "extraMotions": unique_extra_m,
            "extraMotionHands": unique_extra_m_hands,
            "extraFacials": unique_extra_f,
        }
    finally:
        if os.path.exists(tmp_m):
            os.remove(tmp_m)


def discover_character_models(all_bundles: set, fmap: dict, char_code: str, short_slug: str) -> list:
    matched = []
    for b in sorted(all_bundles):
        if not b.startswith("live2d/model/"):
            continue
        mkey = b[len("live2d/model/"):]
        is_main = mkey.startswith(f"{char_code}_") or mkey.startswith(f"v2_{char_code}_")
        is_child = mkey in (f"v2_sub_child_{short_slug}", f"v2_sub_child10_{short_slug}")
        if (is_main or is_child) and hashlib.md5(b.encode()).hexdigest() in fmap:
            matched.append(mkey)
    return matched


def refresh_motion_hands_in_catalog():
    if not os.path.exists(CATALOG_PATH):
        print("Catalog not found.")
        return
    catalog = json.load(open(CATALOG_PATH, "r", encoding="utf-8"))
    for mbase, ms in catalog.get("motionSets", {}).items():
        mh = {}
        for mname in ms.get("motions", []):
            fp = os.path.join(SHARED_MOTIONS_ROOT, mbase, "motions", f"{mname}.motion3.json")
            if os.path.exists(fp):
                req = collect_motion_required_hands(json.load(open(fp, "r", encoding="utf-8")))
                if req:
                    mh[mname] = req
        ms["motionHands"] = mh
    for m in catalog.get("models", []):
        emh = {}
        for mname in m.get("extraMotions", []):
            fp = os.path.join(OUT_ROOT, m["id"], "motions", f"{mname}.motion3.json")
            if os.path.exists(fp):
                req = collect_motion_required_hands(json.load(open(fp, "r", encoding="utf-8")))
                if req:
                    emh[mname] = req
        m["extraMotionHands"] = emh
    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Refreshed motionHands in {CATALOG_PATH} for {len(catalog.get('motionSets', {}))} motionSets.")


def main():
    parser = argparse.ArgumentParser(description="Extract Project SEKAI Live2D costumes & shared motion sets.")
    parser.add_argument("--char", default="01ichika", help="Character code (e.g. 01ichika) or 'all'.")
    parser.add_argument("--refresh-hands", action="store_true", help="Rebuild motionHands metadata from extracted .motion3.json files without ADB.")
    args = parser.parse_args()

    if args.refresh_hands:
        refresh_motion_hands_in_catalog()
        return

    fmap = load_files_map()
    all_bundles = load_bundle_names_from_device()

    catalog = {"motionSets": {}, "models": []}
    if os.path.exists(CATALOG_PATH):
        try:
            old = json.load(open(CATALOG_PATH, "r", encoding="utf-8"))
            if "motionSets" in old:
                catalog["motionSets"] = old.get("motionSets", {})
                catalog["models"] = old.get("models", [])
        except Exception:
            pass

    target_chars = list(CHARACTER_REGISTRY.keys()) if args.char == "all" else [c.strip() for c in args.char.split(",") if c.strip()]
    extracted_sets = dict(catalog["motionSets"])

    for ccode in target_chars:
        if ccode not in CHARACTER_REGISTRY:
            print(f"ERR unknown character code: {ccode}")
            continue
        char_name, unit, slug = CHARACTER_REGISTRY[ccode]
        model_keys = discover_character_models(all_bundles, fmap, ccode, slug)
        print(f"=== {char_name} ({ccode}): found {len(model_keys)} downloadable Live2D models ===")

        char_entries = []
        for mkey in model_keys:
            res = extract_single_model(fmap, all_bundles, mkey, ccode, char_name, unit, extracted_sets)
            if res:
                char_entries.append(res)

        char_entries.sort(key=lambda x: x[0])
        new_ids = {e["id"] for _, e in char_entries}
        kept = [m for m in catalog["models"] if m.get("character") != char_name and m.get("id") not in new_ids]
        kept.extend(e for _, e in char_entries)
        catalog["models"] = kept

    catalog["motionSets"] = extracted_sets
    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"Saved {CATALOG_PATH}: {len(catalog['models'])} models, {len(catalog['motionSets'])} motionSets.")


if __name__ == "__main__":
    main()
