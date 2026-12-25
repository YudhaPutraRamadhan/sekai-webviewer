import json
import os
import re
import shutil
import subprocess
import sys
import msgpack
import UnityPy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.extract_live2d import (
    ADB,
    CATALOG_PATH,
    CHARACTER_REGISTRY,
    COSTUME_LABELS,
    OUT_ROOT,
    REMOTE_ABI,
    SHARED_MOTIONS_ROOT,
    build_crc_map,
    deobfuscate,
    describe_costume,
    extract_clips_from_env,
)

REMOTE_DATA = "/sdcard/Android/data/com.sega.pjsekai/files/data"

# Playable character overrides for clb01_* and sub_*child* / special models
PLAYABLE_MODEL_OVERRIDES = {
    "clb01_21miku": ("21miku", "Evillious (Margarita)", "v1"),
    "v2_clb01_21miku": ("21miku", "Evillious (Margarita)", "v2"),
    "clb01_22rin": ("22rin", "Evillious (Riliane)", "v1"),
    "clb01_22rin02": ("22rin", "Evillious (Riliane 2)", "v1"),
    "clb01_23len": ("23len", "Evillious (Allen)", "v1"),
    "clb01_23len02": ("23len", "Evillious (Allen 2)", "v1"),
    "clb01_23lenblack": ("23len", "Evillious (Allen, Silhouette)", "v1"),
    "clb01_24luka01": ("24luka", "Evillious (Kayo)", "v1"),
    "clb01_24luka02": ("24luka", "Evillious (Kayo 2)", "v1"),
    "clb01_25meiko": ("25meiko", "Evillious (Banica)", "v1"),
    "clb01_25meikoblack": ("25meiko", "Evillious (Banica, Silhouette)", "v1"),
    "clb01_26kaito": ("26kaito", "Evillious (Gallerian)", "v1"),
    "sub_sakichild": ("02saki", "Childhood (v1)", "sub"),
    "sub_shihochild": ("04shiho", "Childhood (v1)", "sub"),
    "sub_shihochild_js": ("04shiho", "Elementary School", "sub"),
    "sub_harukachild": ("06haruka", "Childhood (v1)", "sub"),
    "sub_harukachild_black": ("06haruka", "Childhood (Silhouette)", "sub"),
    "sub_airichild": ("07airi", "Childhood (v1)", "sub"),
    "sub_airichildblack": ("07airi", "Childhood (Silhouette)", "sub"),
    "sub_shizukuchild": ("08shizuku", "Childhood (v1)", "sub"),
    "sub_anchild": ("10an", "Childhood (v1)", "sub"),
    "sub_akitochild": ("11akito", "Childhood (v1)", "sub"),
    "sub_akitochild02": ("11akito", "Childhood 2 (v1)", "sub"),
    "sub_tsukasachild": ("13tsukasa", "Childhood (v1)", "sub"),
    "sub_emuchild": ("14emu", "Childhood (v1)", "sub"),
    "sub_emu_princess": ("14emu", "Princess Costume (Story)", "sub"),
    "sub_nenechild": ("15nene", "Childhood (v1)", "sub"),
    "sub_ruichild": ("16rui", "Childhood (v1)", "sub"),
    "sub_kanadechild": ("17kanade", "Childhood (v1)", "sub"),
    "v2_sub_kanadechild02": ("17kanade", "Childhood 2", "sub"),
    "sub_mafuyuchild": ("18mafuyu", "Childhood (v1)", "sub"),
    "sub_mizukichild": ("20mizuki", "Childhood (v1)", "sub"),
}

# Clean human-readable names for Collab and Story NPC / Mascot characters
SUB_CHARACTER_NAMES = {
    # Sanrio Collab
    "sanrio_cinnamoroll": ("Cinnamoroll", "Collab"),
    "sanrio_kitty": ("Hello Kitty", "Collab"),
    "sanrio_kuromi": ("Kuromi", "Collab"),
    "sanrio_mymelody": ("My Melody", "Collab"),
    "sanrio_pochacco": ("Pochacco", "Collab"),
    "sanrio_pompompurin": ("Pompompurin", "Collab"),
    # Ensemble Stars! Collab
    "enst_01izumi": ("Izumi Sena (EnStars)", "Collab"),
    "enst_02chiaki": ("Chiaki Morisawa (EnStars)", "Collab"),
    "enst_03natsume": ("Natsume Sakasaki (EnStars)", "Collab"),
    "enst_04jun": ("Jun Sazanami (EnStars)", "Collab"),
    # Tamagotchi Collab
    "egg_01_mametchi": ("Mametchi (Tamagotchi)", "Collab"),
    "egg_02_kuchipatchi": ("Kuchipatchi (Tamagotchi)", "Collab"),
    "egg_03_mimitchi": ("Mimitchi (Tamagotchi)", "Collab"),
    "egg_04_memetchi": ("Memetchi (Tamagotchi)", "Collab"),
    # Mascots & Robots
    "mikudayo": ("Mikudayo", "NPC_Sub"),
    "mikudayoteacher": ("Mikudayo (Teacher)", "NPC_Sub"),
    "mikurobo": ("Miku Robo", "NPC_Sub"),
    "nenedayo": ("Robo-Nene (Nenedayo)", "NPC_Sub"),
    "wondermascot": ("Phenny (Wonder Mascot)", "NPC_Sub"),
    "liondancerobot": ("Lion Dance Robot", "NPC_Sub"),
    "tsukasadoll": ("Tsukasa Doll", "NPC_Sub"),
    "cordnukio": ("Cord Nukio", "NPC_Sub"),
    # Key Story NPCs & Family
    "anfather": ("Ken Shiraishi", "NPC_Sub"),
    "anfatheryoung": ("Ken Shiraishi (Young)", "NPC_Sub"),
    "nagi": ("Nagi", "NPC_Sub"),
    "nagiyoung": ("Nagi (Young)", "NPC_Sub"),
    "partner": ("Taiga", "NPC_Sub"),
    "partneryoung": ("Taiga (Young)", "NPC_Sub"),
    "arata": ("Arata Tono", "NPC_Sub"),
    "souma": ("Souma", "NPC_Sub"),
    "tatsuya": ("Tatsuya", "NPC_Sub"),
    "yukihira": ("Yukihira", "NPC_Sub"),
    "yoshiki": ("Yoshiki", "NPC_Sub"),
    "youta": ("Youta", "NPC_Sub"),
    "iori": ("Iori", "NPC_Sub"),
    "mio": ("Mio", "NPC_Sub"),
    "miu": ("Miu Takagi", "NPC_Sub"),
    "saku": ("Saku", "NPC_Sub"),
    "asahi": ("Asahi", "NPC_Sub"),
    "futaba": ("Futaba", "NPC_Sub"),
    "saito": ("Saito", "NPC_Sub"),
    "arisa": ("Arisa", "NPC_Sub"),
    "nanamin": ("Nanamin", "NPC_Sub"),
    "hikarin": ("Hikarin", "NPC_Sub"),
    "harukafan": ("Haruka Fan", "NPC_Sub"),
    "asrunp": ("ASRUN Producer", "NPC_Sub"),
    "rivalidol_akari": ("Akari (Rival Idol)", "NPC_Sub"),
    "rivalidol_chiharu": ("Chiharu (Rival Idol)", "NPC_Sub"),
    "rivalidol_yu": ("Yu (Rival Idol)", "NPC_Sub"),
    "otoribrother1": ("Keisuke Otori", "NPC_Sub"),
    "otoribrother2": ("Shosuke Otori", "NPC_Sub"),
    "otorisister": ("Hinata Otori", "NPC_Sub"),
    "otorifather": ("Kounosuke Otori", "NPC_Sub"),
    "otorirakunosuke": ("Rakunosuke Otori", "NPC_Sub"),
    "riho": ("Riho", "NPC_Sub"),
    "sakaki": ("Sakaki", "NPC_Sub"),
    "rilley": ("Riley", "NPC_Sub"),
    "rilleyyoung": ("Riley (Young)", "NPC_Sub"),
    "rival_douglas": ("Douglas", "NPC_Sub"),
    "rivalsisters_elena": ("Elena", "NPC_Sub"),
    "rivalsisters_rebecca": ("Rebecca", "NPC_Sub"),
    "rivaltwins_cedric": ("Cedric", "NPC_Sub"),
    "rivaltwins_slade": ("Slade", "NPC_Sub"),
    "igs_princess": ("IGS Princess", "NPC_Sub"),
    "diva": ("Songstress (Diva)", "NPC_Sub"),
    "kanadefather": ("Kanade's Father", "NPC_Sub"),
    "kanademother": ("Kanade's Mother", "NPC_Sub"),
    "mafuyumother": ("Mafuyu's Mother", "NPC_Sub"),
    "mafuyufather": ("Mafuyu's Father", "NPC_Sub"),
    "mizukisister": ("Yuuki Akiyama", "NPC_Sub"),
    "shinonomefather": ("Shinei Shinonome", "NPC_Sub"),
    "touyafather": ("Harumichi Aoyagi", "NPC_Sub"),
    "yuina": ("Yuina", "NPC_Sub"),
    "yuuka": ("Yuuka", "NPC_Sub"),
    "hanano": ("Hanano", "NPC_Sub"),
    "chairman": ("Chairman", "NPC_Sub"),
    "mrmrhouse_landlord": ("Landlord", "NPC_Sub"),
    "byakkomachi": ("Byakkomachi", "NPC_Sub"),
    "bakunoreki": ("Bakunoreki", "NPC_Sub"),
}


def load_abi_bundles() -> dict:
    tmp = os.path.join("scratch", "temp_complete_abi.bin")
    try:
        subprocess.run([ADB, "pull", REMOTE_ABI, tmp], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(tmp, "rb") as f:
            raw = f.read()
        u = msgpack.Unpacker(raw=False, strict_map_key=False)
        u.feed(raw)
        abi = next(u)
        return {str(k): v for k, v in abi.get("bundles", {}).items()}
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def pull_via_abi(bundles: dict, bname: str, local_path: str) -> bool:
    info = bundles.get(bname)
    if not info:
        return False
    remote = f"{REMOTE_DATA}/{info['cacheDirectoryName']}/{info['cacheFileName']}"
    subprocess.run([ADB, "pull", remote, local_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return os.path.exists(local_path)


def resolve_any_motion_base(mk: str, motion_keys: set) -> str:
    cands = [f"{mk}_motion_base"]
    cur = mk
    while "_" in cur:
        cur = cur.rsplit("_", 1)[0]
        cands.append(f"{cur}_motion_base")
    if mk.endswith("black"):
        b0 = mk[:-5].rstrip("_")
        cands.append(f"{b0}_motion_base")
        if re.search(r"\d+$", b0):
            cands.append(re.sub(r"\d+$", "", b0) + "_motion_base")
    if re.search(r"\d+$", mk):
        b1 = re.sub(r"\d+$", "", mk).rstrip("_")
        cands.append(f"{b1}_motion_base")
        if b1.endswith("black"):
            cands.append(b1[:-5].rstrip("_") + "_motion_base")
    if mk.startswith("v2_"):
        cands.append(f"{mk[3:]}_motion_base")
    if mk == "sub_emu_princess":
        cands.extend(["sub_igs_princess_motion_base", "14emu_motion_base"])
    for c in cands:
        if c in motion_keys:
            return c
    return ""


def classify_model_identity(model_key: str) -> tuple:
    """Return (char_name, unit, costume_label, ver_tag)."""
    if model_key in PLAYABLE_MODEL_OVERRIDES:
        ccode, clabel, vtag = PLAYABLE_MODEL_OVERRIDES[model_key]
        cname, unit, _ = CHARACTER_REGISTRY[ccode]
        return cname, unit, clabel, vtag

    # Standard playable character model (e.g. 01ichika_*, v2_01ichika_*, v2_sub_child_*)
    for ccode, (cname, unit, slug) in CHARACTER_REGISTRY.items():
        if (
            model_key.startswith(f"{ccode}_")
            or model_key.startswith(f"v2_{ccode}_")
            or model_key in (f"v2_sub_child_{slug}", f"v2_sub_child10_{slug}")
        ):
            clabel, vtag, _ = describe_costume(model_key, ccode)
            return cname, unit, clabel, vtag

    # Sub / NPC / Collab model
    is_v2 = model_key.startswith("v2_")
    ver_tag = "v2" if is_v2 else "v1"
    stripped = re.sub(r"^(?:v2_)?sub_", "", model_key)

    # Match longest prefix in SUB_CHARACTER_NAMES
    for prefix in sorted(SUB_CHARACTER_NAMES.keys(), key=len, reverse=True):
        if stripped == prefix or stripped.startswith(prefix + "_") or stripped.startswith(prefix + "0") or stripped == prefix + "black" or stripped.startswith(prefix + "black"):
            cname, unit = SUB_CHARACTER_NAMES[prefix]
            rem = stripped[len(prefix):].lstrip("_")
            if not rem:
                clabel = "Default"
            else:
                rem_map = {
                    "black": "Silhouette",
                    "02": "Variant 2",
                    "black02": "Variant 2 (Silhouette)",
                    "black_zoom": "Silhouette (Zoom)",
                    "zoom": "Zoom",
                    "side": "Side View",
                    "casual": "Casual",
                    "stage": "Stage Outfit",
                    "lesson": "Lesson Wear",
                    "02_lesson": "Variant 2 (Lesson)",
                    "02_live01": "Variant 2 (Live 1)",
                    "02_live02": "Variant 2 (Live 2)",
                    "live": "Live Outfit",
                    "live01": "Live Outfit 1",
                    "live02": "Live Outfit 2",
                    "rw": "RAD WEEKEND",
                    "sunset": "Sunset",
                    "patient": "Hospital",
                    "cloth": "Casual",
                    "jc": "Junior High Uniform",
                }
                clabel = rem_map.get(rem) or COSTUME_LABELS.get(rem) or rem.replace("_", " ").title()
            return cname, unit, clabel, ver_tag

    # Fallback for wl3_extra01..08 or future sub_* models
    m_wl = re.match(r"^wl3_extra(\d+)(.*)$", stripped)
    if m_wl:
        num = int(m_wl.group(1))
        suf = m_wl.group(2).lstrip("_")
        clabel = f"Extra #{num:02d}" + (f" ({suf.title()})" if suf else "")
        return ("World Link NPC", "NPC_Sub", clabel, ver_tag)

    pretty = stripped.replace("_", " ").title()
    return (pretty, "NPC_Sub", "Default", ver_tag)


def extract_model_files_only(bundles: dict, model_key: str, motion_keys: set) -> tuple:
    """Extract .moc3, .physics3.json, textures, .model3.json, and per-model extra clips."""
    model_dir = os.path.join(OUT_ROOT, model_key)
    for sub in ("motions", "facials"):
        p = os.path.join(model_dir, sub)
        if os.path.exists(p):
            shutil.rmtree(p)
    os.makedirs(model_dir, exist_ok=True)

    tmp_m = os.path.join("scratch", f"temp_l2d_mod_{model_key}.bundle")
    try:
        if not pull_via_abi(bundles, f"live2d/model/{model_key}", tmp_m):
            return None
        with open(tmp_m, "rb") as fb:
            env_m = UnityPy.load(deobfuscate(fb.read()))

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

        motion_key = resolve_any_motion_base(model_key, motion_keys)
        extra_m, extra_f, extra_m_hands = extract_clips_from_env(env_m, crc_map, model_dir)
        char_name, unit, costume_label, ver_tag = classify_model_identity(model_key)

        return {
            "id": model_key,
            "character": char_name,
            "costumeLabel": costume_label,
            "version": ver_tag,
            "name": f"{char_name} ({costume_label} • {ver_tag})",
            "unit": unit,
            "model3": f"live2d/{model_key}/{model3_name}",
            "motionBase": motion_key,
            "extraMotions": extra_m,
            "extraMotionHands": extra_m_hands,
            "extraFacials": extra_f,
        }
    finally:
        if os.path.exists(tmp_m):
            os.remove(tmp_m)


def build_global_crc_map() -> dict:
    global_crc = {}
    moc_count = 0
    for root, _, files in os.walk(OUT_ROOT):
        for fn in files:
            if fn.endswith(".moc3"):
                fp = os.path.join(root, fn)
                with open(fp, "rb") as f:
                    global_crc.update(build_crc_map(f.read()))
                moc_count += 1
    print(f"[CRC] Built global union CRC map from {moc_count} .moc3 files ({len(global_crc)} entries)")
    return global_crc


def main():
    bundles = load_abi_bundles()
    all_model_keys = sorted(b[len("live2d/model/"):] for b in bundles if b.startswith("live2d/model/"))
    all_motion_keys = {b[len("live2d/motion/"):] for b in bundles if b.startswith("live2d/motion/")}

    catalog = json.load(open(CATALOG_PATH, encoding="utf-8"))
    existing_models = {m["id"]: m for m in catalog.get("models", [])}
    motion_sets = dict(catalog.get("motionSets", {}))

    # 1. Extract all missing Live2D models
    missing_models = [mk for mk in all_model_keys if mk not in existing_models]
    print(f"=== Extracting {len(missing_models)} new Live2D models (total target: {len(all_model_keys)}) ===")
    new_entries = []
    for idx, mk in enumerate(missing_models, 1):
        entry = extract_model_files_only(bundles, mk, all_motion_keys)
        if entry:
            existing_models[mk] = entry
            new_entries.append(entry)
            if idx % 20 == 0 or idx == len(missing_models):
                print(f"  [{idx}/{len(missing_models)}] {mk} -> {entry['name']} [{entry['unit']}]")

    # 2. Build Global Union CRC Map from ALL 684 .moc3 files
    global_crc = build_global_crc_map()

    # 3. Extract all missing motionSets + re-extract updated motionSets from v7.2.0.40
    updated_sets_to_refresh = {
        "03honami_motion_base",
        "08shizuku_motion_base",
        "21miku_motion_base",
        "v2_12touya_motion_base",
        "v2_13tsukasa_motion_base",
        "v2_14emu_motion_base",
        "v2_15nene_motion_base",
        "v2_16rui_motion_base",
    }
    target_motion_keys = sorted(mk for mk in all_motion_keys if mk not in motion_sets or mk in updated_sets_to_refresh)
    print(f"=== Extracting/Refreshing {len(target_motion_keys)} motionSets (total target: {len(all_motion_keys)}) ===")

    tmp_mot = os.path.join("scratch", "temp_l2d_mot_sync.bundle")
    try:
        for idx, mkey in enumerate(target_motion_keys, 1):
            out_dir = os.path.join(SHARED_MOTIONS_ROOT, mkey)
            if not pull_via_abi(bundles, f"live2d/motion/{mkey}", tmp_mot):
                continue
            with open(tmp_mot, "rb") as fb:
                env_a = UnityPy.load(deobfuscate(fb.read()))
            motions, facials, motion_hands = extract_clips_from_env(env_a, global_crc, out_dir)
            motion_sets[mkey] = {
                "motions": motions,
                "facials": facials,
                "motionHands": motion_hands,
            }
            if idx % 20 == 0 or idx == len(target_motion_keys) or mkey in updated_sets_to_refresh:
                print(f"  [{idx}/{len(target_motion_keys)}] {mkey}: {len(motions)}m, {len(facials)}f")
    finally:
        if os.path.exists(tmp_mot):
            os.remove(tmp_mot)

    # 4. Deduplicate per-model extraMotions/extraFacials against their resolved motionBase
    for entry in new_entries:
        base = motion_sets.get(entry["motionBase"], {})
        base_m = set(base.get("motions", []))
        base_f = set(base.get("facials", []))
        mdir = os.path.join(OUT_ROOT, entry["id"])

        uniq_m = []
        uniq_mh = {}
        for cname in entry.get("extraMotions", []):
            if cname in base_m:
                p = os.path.join(mdir, "motions", f"{cname}.motion3.json")
                if os.path.exists(p):
                    os.remove(p)
            else:
                uniq_m.append(cname)
                if cname in entry.get("extraMotionHands", {}):
                    uniq_mh[cname] = entry["extraMotionHands"][cname]
        entry["extraMotions"] = uniq_m
        entry["extraMotionHands"] = uniq_mh

        uniq_f = []
        for cname in entry.get("extraFacials", []):
            if cname in base_f:
                p = os.path.join(mdir, "facials", f"{cname}.motion3.json")
                if os.path.exists(p):
                    os.remove(p)
            else:
                uniq_f.append(cname)
        entry["extraFacials"] = uniq_f

    # 5. Sort models cleanly by unit order -> character -> version -> costume
    unit_rank = {
        "Leo_need": 1,
        "More_More_Jump": 2,
        "Vivid_Bad_Squad": 3,
        "Wonderlands_Showtime": 4,
        "Nightcord_25ji": 5,
        "Virtual_Singer": 6,
        "Collab": 7,
        "NPC_Sub": 8,
    }
    char_order = {cname: idx for idx, (cname, _, _) in enumerate(CHARACTER_REGISTRY.values())}
    ver_rank = {"v2": 1, "v1": 2, "sub": 3}

    sorted_models = sorted(
        existing_models.values(),
        key=lambda m: (
            unit_rank.get(m.get("unit", ""), 99),
            char_order.get(m.get("character", ""), 500),
            m.get("character", ""),
            ver_rank.get(m.get("version", "v2"), 9),
            "00" if m.get("costumeLabel") in ("Original", "Casual", "Default") else m.get("costumeLabel", ""),
            m.get("id", ""),
        ),
    )

    catalog["motionSets"] = motion_sets
    catalog["models"] = sorted_models
    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"\nSaved {CATALOG_PATH}: {len(sorted_models)} models, {len(motion_sets)} motionSets.")


if __name__ == "__main__":
    main()
