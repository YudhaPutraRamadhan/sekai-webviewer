import json
import os
import re
import subprocess
import sys
import msgpack
import UnityPy
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.extract_live2d import ADB, REMOTE_ABI, deobfuscate

REMOTE_DATA = "/sdcard/Android/data/com.sega.pjsekai/files/data"
ICONS_DIR = os.path.join("web_viewer", "live2d", "_icons")
SCENES_DIR = os.path.join("web_viewer", "live2d", "_scenes")
THUMBS_DIR = os.path.join(SCENES_DIR, "thumbs")
SCENES_CATALOG = os.path.join("web_viewer", "live2d_scenes.json")

AREA_NAMES = {
    "1": "Kamiyama High School",
    "2": "Phoenix Wonderland",
    "3": "Miyamasuzaka Girls Academy",
    "4": "Empty SEKAI",
    "5": "Scramble Crossing",
    "7": "Stage SEKAI",
    "8": "Street SEKAI",
    "9": "Wonderland SEKAI",
    "10": "School SEKAI",
    "11": "Shopping Mall",
    "12": "Music Shop",
    "13": "vivid STREET",
    "17": "Kamiyama High ( courtyard )",
    "18": "Miyamasuzaka ( Courtyard )",
    "19": "Live House",
    "20": "Park / Waterfront",
    "21": "Empty SEKAI (Fragment)",
    "24": "SEKAI Meadow",
    "25": "Indoor Cafe / Room",
    "26": "Harbor / Sky Plaza",
    "27": "Tree of Feelings SEKAI",
}


def load_abi_bundles() -> dict:
    tmp = os.path.join("scratch", "temp_ui_abi.bin")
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


def save_scene_image(img: Image.Image, scene_id: str, label: str, category: str, scenes_out: list):
    full_path = os.path.join(SCENES_DIR, f"{scene_id}.jpg")
    thumb_path = os.path.join(THUMBS_DIR, f"{scene_id}.jpg")
    if not (os.path.exists(full_path) and os.path.exists(thumb_path)):
        rgb = img.convert("RGB")
        rgb.save(full_path, "JPEG", quality=90, optimize=True)
        thumb = rgb.copy()
        thumb.thumbnail((320, 180), Image.Resampling.LANCZOS)
        thumb.save(thumb_path, "JPEG", quality=80, optimize=True)
    scenes_out.append({
        "id": scene_id,
        "label": label,
        "category": category,
        "file": f"live2d/_scenes/{scene_id}.jpg",
        "thumb": f"live2d/_scenes/thumbs/{scene_id}.jpg",
    })


def extract_icons(bundles: dict):
    os.makedirs(ICONS_DIR, exist_ok=True)
    tmp = os.path.join("scratch", "temp_ui_icons.bundle")
    try:
        if pull_via_abi(bundles, "character/character_select_small", tmp):
            with open(tmp, "rb") as fb:
                env = UnityPy.load(deobfuscate(fb.read()))
            count = 0
            for obj in env.objects:
                if obj.type.name == "Texture2D":
                    d = obj.read()
                    m = re.match(r"^chr_tl_(\d+)$", d.m_Name)
                    if m:
                        cid = int(m.group(1))
                        d.image.save(os.path.join(ICONS_DIR, f"chr_{cid:02d}.png"))
                        count += 1
            print(f"[Icons] Extracted {count} character portraits -> {ICONS_DIR}")

        unit_bundles = {
            "unit_vs": "mysekai/icon/category_icon/logo_unit_s_outline_01_vs",
            "unit_ln": "mysekai/icon/category_icon/logo_unit_s_outline_02_ln",
            "unit_mmj": "mysekai/icon/category_icon/logo_unit_s_outline_03_mj",
            "unit_vbs": "mysekai/icon/category_icon/logo_unit_s_outline_04_vb",
            "unit_wxs": "mysekai/icon/category_icon/logo_unit_s_outline_05_ws",
            "unit_25ji": "mysekai/icon/category_icon/logo_unit_s_outline_06_25",
        }
        ucount = 0
        for uid, bname in unit_bundles.items():
            if pull_via_abi(bundles, bname, tmp):
                with open(tmp, "rb") as fb:
                    env = UnityPy.load(deobfuscate(fb.read()))
                for obj in env.objects:
                    if obj.type.name == "Texture2D":
                        d = obj.read()
                        d.image.save(os.path.join(ICONS_DIR, f"{uid}.png"))
                        ucount += 1
                        break
        print(f"[Icons] Extracted {ucount} unit logos -> {ICONS_DIR}")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def extract_scenes(bundles: dict):
    os.makedirs(SCENES_DIR, exist_ok=True)
    os.makedirs(THUMBS_DIR, exist_ok=True)
    scenes = []
    seen_ids = set()
    tmp = os.path.join("scratch", "temp_ui_scene.bundle")

    def pull_env(bname: str):
        if not pull_via_abi(bundles, bname, tmp):
            return None
        with open(tmp, "rb") as fb:
            return UnityPy.load(deobfuscate(fb.read()))

    def add_bundle(bname: str, category: str, prefix: str = "", min_w: int = 512, min_h: int = 400, allowed_names=None, label_override: str = ""):
        env = pull_env(bname)
        if not env:
            return
        for obj in env.objects:
            if obj.type.name == "Texture2D":
                d = obj.read()
                if d.m_Width < min_w or d.m_Height < min_h:
                    continue
                if allowed_names and d.m_Name not in allowed_names:
                    continue
                raw_name = d.m_Name if d.m_Name not in ("background", "bg", "story_bg", "story_title_image") else os.path.basename(bname)
                sid = re.sub(r"[^a-zA-Z0-9_]+", "_", f"{prefix}{raw_name}").strip("_").lower()
                if sid in seen_ids:
                    continue
                seen_ids.add(sid)
                if label_override:
                    lbl = label_override
                else:
                    lbl = raw_name.replace("profile_bg_story_", "Story ").replace("profile_bg_pattern_", "Pattern ")
                    lbl = lbl.replace("vl_archive_bg_", "Virtual Live BG ").replace("vl_archive_icon_", "Virtual Live KV ")
                    lbl = lbl.replace("bg_result_", "Live Stage ").replace("bg_", "").replace("_", " ").title()
                save_scene_image(d.image, sid, lbl, category, scenes)

    try:
        all_keys = sorted(bundles.keys())

        # 1. Unit SEKAI backgrounds
        add_bundle("unit_background", "SEKAI", "sekai_")

        # 2. Area Common Backgrounds (20 full composited areas & SEKAIs) + MySEKAI Talk BG
        env_area = pull_env("area/common_bg")
        if env_area:
            for obj in env_area.objects:
                if obj.type.name == "Texture2D":
                    d = obj.read()
                    if d.m_Width < 1000 or d.m_Height < 500:
                        continue
                    m_num = re.match(r"^bg_area_(\d+)$", d.m_Name)
                    anum = m_num.group(1) if m_num else d.m_Name
                    sid = f"area_common_{d.m_Name}".lower()
                    if sid not in seen_ids:
                        seen_ids.add(sid)
                        base_lbl = AREA_NAMES.get(anum, f"Area {anum}")
                        cat = "SEKAI" if "SEKAI" in base_lbl else "Area"
                        save_scene_image(d.image, sid, f"{base_lbl} (Area {anum})", cat, scenes)

        add_bundle("character_archive/mysekai_talk/mysekai_talk_bg", "Area", "area_", label_override="MySEKAI Talk Background")

        # 3. Seasonal / Special full-frame Area backgrounds (New Year _ny, April Fools _af, etc.)
        for b in all_keys:
            if b.startswith("area/area") and b != "area/common_bg" and "/" not in b[len("area/"):]:
                slug = b.split("/")[-1]
                m_a = re.match(r"^area(\d+)(?:_(ny|af))?$", slug)
                if not m_a:
                    continue
                anum, variant = m_a.group(1), m_a.group(2)
                # If already covered by common_bg and not a seasonal variant, still add if unique (e.g. area24)
                if not variant and f"area_common_bg_area_{anum}" in seen_ids:
                    continue
                v_lbl = " • New Year" if variant == "ny" else (" • April Fools" if variant == "af" else "")
                base_lbl = AREA_NAMES.get(anum, f"Area {anum}")
                cat = "SEKAI" if "SEKAI" in base_lbl else "Area"
                add_bundle(
                    b,
                    cat,
                    f"area_sp_{slug}_",
                    min_w=1800,
                    min_h=700,
                    allowed_names={"background", "bg"},
                    label_override=f"{base_lbl}{v_lbl}",
                )

        # 4. All Scenario, Story, Event, Worldmap, Title & Gacha full-frame backgrounds
        for b in all_keys:
            if b.startswith("scenario/background/"):
                add_bundle(b, "Story", "scen_")
            elif b.startswith("story/background/"):
                add_bundle(b, "Story")
            elif b.startswith("story/title_image/"):
                slug = os.path.basename(b)
                add_bundle(b, "Story", f"story_title_{slug}_", min_w=1200, min_h=800, label_override=f"Story Art: {slug.replace('-', ' ').replace('_', ' ').title()}")
            elif b.startswith("event_story/") and b.endswith("/screen_image"):
                ev_name = b.split("/")[1].replace("event_", "").replace("_", " ").title()
                add_bundle(b, "Story", f"evstory_{b.split('/')[1]}_", min_w=1800, min_h=1000, allowed_names={"story_bg"}, label_override=f"Event Story: {ev_name}")
            elif b.startswith("event/") and b.endswith("/screen"):
                ev_name = b.split("/")[1].replace("event_", "").replace("_", " ").title()
                add_bundle(b, "Story", f"event_{b.split('/')[1]}_", min_w=1800, min_h=1000, allowed_names={"bg"}, label_override=f"Event BG: {ev_name}")
            elif b.startswith("worldmap/background/") or b.startswith("title_screen/"):
                add_bundle(b, "Story")
            elif b == "gacha/bg":
                add_bundle(b, "Story", "gacha_", min_w=1800, min_h=1000, label_override="Gacha Stage Background")
            elif b.startswith("gacha/ab_gacha_") and b.endswith("/screen"):
                gid = b.split("/")[1].replace("ab_gacha_", "")
                env_g = pull_env(b)
                if env_g:
                    for obj in env_g.objects:
                        if obj.type.name == "Texture2D":
                            d = obj.read()
                            if d.m_Width >= 1800 and d.m_Height >= 1000 and d.m_Name.startswith("bg_gacha"):
                                sid = f"gacha_{d.m_Name}".lower()
                                if sid not in seen_ids:
                                    seen_ids.add(sid)
                                    save_scene_image(d.image, sid, f"Gacha #{gid} Background", "Story", scenes)

        # 5. Custom Profile story & pattern backgrounds
        add_bundle("custom_profile/bg", "Story")
        add_bundle("custom_profile/other/bg", "Story", "profile_other_")

        # 6. Live Result, 2D Mode Default, Virtual Live Stage BGs & Virtual Live Key Visuals
        add_bundle("live/2dmode/background/default", "Stage", "live2dmode_", label_override="2D Mode Default Stage")
        for b in all_keys:
            if b.startswith("live/result/bg/bg_result_"):
                add_bundle(b, "Stage")
            elif b.startswith("paid_virtual_live/bg/"):
                add_bundle(b, "Stage", "vlbg_")
            elif b.startswith("paid_virtual_live/thumbnail/") and b.endswith("/key_visual"):
                add_bundle(b, "Stage", "vlkv_", min_w=900, min_h=450)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)

    cat_order = {"SEKAI": 0, "Area": 1, "Story": 2, "Stage": 3}
    scenes.sort(key=lambda s: (cat_order.get(s["category"], 9), s["label"]))
    with open(SCENES_CATALOG, "w", encoding="utf-8") as f:
        json.dump({"scenes": scenes}, f, ensure_ascii=False, indent=2)
    by_cat = {}
    for s in scenes:
        by_cat[s["category"]] = by_cat.get(s["category"], 0) + 1
    print(f"[Scenes] Extracted {len(scenes)} background scenes {by_cat} -> {SCENES_CATALOG}")


def main():
    bundles = load_abi_bundles()
    extract_icons(bundles)
    extract_scenes(bundles)


if __name__ == "__main__":
    main()
