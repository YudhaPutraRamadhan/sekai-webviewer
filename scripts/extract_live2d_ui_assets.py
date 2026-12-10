import json
import os
import re
import sys
import UnityPy
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.extract_live2d import load_files_map, load_bundle_names_from_device, pull_bundle, deobfuscate

ICONS_DIR = os.path.join("web_viewer", "live2d", "_icons")
SCENES_DIR = os.path.join("web_viewer", "live2d", "_scenes")
THUMBS_DIR = os.path.join(SCENES_DIR, "thumbs")
SCENES_CATALOG = os.path.join("web_viewer", "live2d_scenes.json")


def save_scene_image(img: Image.Image, scene_id: str, label: str, category: str, scenes_out: list):
    rgb = img.convert("RGB")
    full_path = os.path.join(SCENES_DIR, f"{scene_id}.jpg")
    thumb_path = os.path.join(THUMBS_DIR, f"{scene_id}.jpg")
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


def extract_icons(fmap: dict):
    os.makedirs(ICONS_DIR, exist_ok=True)
    tmp = os.path.join("scratch", "temp_ui_icons.bundle")
    try:
        if pull_bundle(fmap, "character/character_select_small", tmp):
            env = UnityPy.load(deobfuscate(open(tmp, "rb").read()))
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
            if pull_bundle(fmap, bname, tmp):
                env = UnityPy.load(deobfuscate(open(tmp, "rb").read()))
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


def extract_scenes(fmap: dict, all_bundles: set):
    os.makedirs(SCENES_DIR, exist_ok=True)
    os.makedirs(THUMBS_DIR, exist_ok=True)
    scenes = []
    seen_ids = set()
    tmp = os.path.join("scratch", "temp_ui_scene.bundle")

    def add_bundle(bname: str, category: str, prefix: str = ""):
        if not pull_bundle(fmap, bname, tmp):
            return
        env = UnityPy.load(deobfuscate(open(tmp, "rb").read()))
        for obj in env.objects:
            if obj.type.name == "Texture2D":
                d = obj.read()
                if d.m_Width < 512 or d.m_Height < 400:
                    continue
                raw_name = d.m_Name if d.m_Name != "background" else os.path.basename(bname)
                sid = re.sub(r"[^a-zA-Z0-9_]+", "_", f"{prefix}{raw_name}").strip("_").lower()
                if sid in seen_ids:
                    continue
                seen_ids.add(sid)
                lbl = raw_name.replace("profile_bg_story_", "Story ").replace("profile_bg_pattern_", "Pattern ")
                lbl = lbl.replace("bg_result_", "Live Stage ").replace("bg_", "").replace("_", " ").title()
                save_scene_image(d.image, sid, lbl, category, scenes)

    try:
        # 1. Unit SEKAI backgrounds
        add_bundle("unit_background", "SEKAI", "sekai_")

        # 2. Story & Scenario backgrounds
        for b in sorted(all_bundles):
            if b.startswith("story/background/") or b in (
                "scenario/background/bg_a000006",
                "live/2dmode/background/default",
                "worldmap/background/normal",
                "worldmap/background/april_fool_2022",
                "title_screen/anniversary_6th_bg",
            ):
                add_bundle(b, "Story")

        # 3. Custom Profile story & pattern backgrounds (56 scenes)
        add_bundle("custom_profile/bg", "Story")

        # 4. Live Result stage/area backgrounds
        for b in sorted(all_bundles):
            if b.startswith("live/result/bg/bg_result_"):
                add_bundle(b, "Stage")
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)

    scenes.sort(key=lambda s: ({"SEKAI": 0, "Story": 1, "Stage": 2}.get(s["category"], 9), s["label"]))
    with open(SCENES_CATALOG, "w", encoding="utf-8") as f:
        json.dump({"scenes": scenes}, f, ensure_ascii=False, indent=2)
    print(f"[Scenes] Extracted {len(scenes)} background scenes -> {SCENES_CATALOG}")


def main():
    fmap = load_files_map()
    all_bundles = load_bundle_names_from_device()
    extract_icons(fmap)
    extract_scenes(fmap, all_bundles)


if __name__ == "__main__":
    main()
