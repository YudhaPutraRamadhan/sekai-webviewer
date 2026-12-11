import hashlib
import json
import os
import re
import subprocess
import sys
import msgpack
import UnityPy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.extract_live2d import (
    ADB,
    CATALOG_PATH as L2D_CATALOG_PATH,
    CHARACTER_REGISTRY,
    REMOTE_ABI,
    deobfuscate,
    extract_single_model,
    pull_bundle,
)

REMOTE_DATA = "/sdcard/Android/data/com.sega.pjsekai/files/data"
CARDS_CATALOG_PATH = os.path.join("web_viewer", "cards_catalog.json")
STAMPS_DIR = os.path.join("output", "2D_Assets", "Stamps")
CARDS_ROOT = os.path.join("output", "2D_Assets", "Cards")

CHAR_ID_TO_INFO = {
    1: ("Leo_need", "Ichika_Hoshino"),
    2: ("Leo_need", "Saki_Tenma"),
    3: ("Leo_need", "Honami_Mochizuki"),
    4: ("Leo_need", "Shiho_Hinomori"),
    5: ("More_More_Jump", "Minori_Hanasato"),
    6: ("More_More_Jump", "Haruka_Kiritani"),
    7: ("More_More_Jump", "Airi_Momoi"),
    8: ("More_More_Jump", "Shizuku_Hinomori"),
    9: ("Vivid_Bad_Squad", "Kohane_Azusawa"),
    10: ("Vivid_Bad_Squad", "An_Shiraishi"),
    11: ("Vivid_Bad_Squad", "Akito_Shinonome"),
    12: ("Vivid_Bad_Squad", "Toya_Aoyagi"),
    13: ("Wonderlands_Showtime", "Tsukasa_Tenma"),
    14: ("Wonderlands_Showtime", "Emu_Otori"),
    15: ("Wonderlands_Showtime", "Nene_Kusanagi"),
    16: ("Wonderlands_Showtime", "Rui_Kamishiro"),
    17: ("Nightcord_25ji", "Kanade_Yoisaki"),
    18: ("Nightcord_25ji", "Mafuyu_Asahina"),
    19: ("Nightcord_25ji", "Ena_Shinonome"),
    20: ("Nightcord_25ji", "Mizuki_Akiyama"),
    21: ("Virtual_Singer", "Hatsune_Miku"),
    22: ("Virtual_Singer", "Kagamine_Rin"),
    23: ("Virtual_Singer", "Kagamine_Len"),
    24: ("Virtual_Singer", "Megurine_Luka"),
    25: ("Virtual_Singer", "MEIKO"),
    26: ("Virtual_Singer", "KAITO"),
}


def load_fresh_device_state():
    tmp_abi = os.path.join("scratch", "temp_sync_abi.bin")
    try:
        subprocess.run([ADB, "pull", REMOTE_ABI, tmp_abi], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(tmp_abi, "rb") as f:
            raw = f.read()
        unpacker = msgpack.Unpacker(raw=False, strict_map_key=False)
        unpacker.feed(raw)
        bundles = next(unpacker).get("bundles", {})
        all_bundles = set(str(k) for k in bundles.keys())
        md5_to_name = {hashlib.md5(b.encode()).hexdigest(): b for b in all_bundles}

        out = subprocess.check_output([ADB, "shell", f"find {REMOTE_DATA} -type f"], text=True, errors="ignore")
        device_fmap = {}
        for line in out.splitlines():
            p = line.strip()
            if p:
                device_fmap[p.split("/")[-1]] = p
        return device_fmap, all_bundles, md5_to_name
    finally:
        if os.path.exists(tmp_abi):
            os.remove(tmp_abi)


def main():
    device_fmap, all_bundles, md5_to_name = load_fresh_device_state()
    with open("files_list.txt", encoding="utf-8", errors="ignore") as f:
        old_hashes = {line.strip().split("/")[-1] for line in f if line.strip()}
    new_names = sorted(md5_to_name[h] for h in (set(device_fmap.keys()) - old_hashes) if h in md5_to_name)

    # 1. Extract 2 new Live2D models
    new_l2d = [n.replace("live2d/model/", "") for n in new_names if n.startswith("live2d/model/")]
    print(f"=== New Live2D models ({len(new_l2d)}): {new_l2d} ===")
    if new_l2d:
        l2d_cat = json.load(open(L2D_CATALOG_PATH, encoding="utf-8"))
        extracted_sets = dict(l2d_cat.get("motionSets", {}))
        existing_ids = {m["id"] for m in l2d_cat.get("models", [])}
        added_l2d = 0
        for mkey in new_l2d:
            if mkey in existing_ids:
                continue
            mc = re.match(r"^(?:v2_)?(\d{2}[a-z]+)_", mkey)
            if not mc or mc.group(1) not in CHARACTER_REGISTRY:
                print(f"  SKIP unknown char for {mkey}")
                continue
            ccode = mc.group(1)
            char_name, unit, _ = CHARACTER_REGISTRY[ccode]
            res = extract_single_model(device_fmap, all_bundles, mkey, ccode, char_name, unit, extracted_sets)
            if res:
                _, entry = res
                l2d_cat["models"].append(entry)
                added_l2d += 1
        l2d_cat["motionSets"] = extracted_sets
        with open(L2D_CATALOG_PATH, "w", encoding="utf-8") as f:
            json.dump(l2d_cat, f, ensure_ascii=False, indent=2)
        print(f"Updated {L2D_CATALOG_PATH}: +{added_l2d} models -> total {len(l2d_cat['models'])}")

    # 2. Extract new Stamps & Cards into cards_catalog.json
    cards_cat = json.load(open(CARDS_CATALOG_PATH, encoding="utf-8"))
    os.makedirs(STAMPS_DIR, exist_ok=True)
    tmp = os.path.join("scratch", "temp_sync_2d.bundle")

    # 2a. Stamps
    new_stamps = [n for n in new_names if n.startswith("stamp/")]
    print(f"=== New Stamps ({len(new_stamps)}) ===")
    st_list = cards_cat["stamps"]["stamps"]
    st_meta = cards_cat["stamps"].setdefault("meta", {})
    st_set = set(st_list)
    added_stamps = 0
    try:
        for bname in new_stamps:
            slug = bname.split("/")[-1]
            if not pull_bundle(device_fmap, bname, tmp):
                continue
            env = UnityPy.load(deobfuscate(open(tmp, "rb").read()))
            for obj in env.objects:
                if obj.type.name == "Texture2D":
                    d = obj.read()
                    m_num = re.match(r"^stamp(\d+)$", slug)
                    fname = f"stamp_{int(m_num.group(1)):04d}.png" if m_num else f"{slug}.png"
                    d.image.save(os.path.join(STAMPS_DIR, fname))
                    if fname not in st_set:
                        st_list.append(fname)
                        st_set.add(fname)
                        unit_guess = "All"
                        if "sp_live_trilogy" in slug:
                            unit_guess = "Special"
                        st_meta[fname] = {"unit": unit_guess, "name": slug.replace("_", " ").title()}
                        added_stamps += 1
                    break
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    st_list.sort()
    cards_cat["stamps"]["count"] = len(st_list)
    print(f"Updated stamps: +{added_stamps} -> total {len(st_list)}")

    # 2b. Cards (character/member/resXXX_noYYY)
    new_cards = [n for n in new_names if n.startswith("character/member/res")]
    print(f"=== New Cards ({len(new_cards)}): {new_cards} ===")
    added_cards = 0
    try:
        for bname in new_cards:
            slug = bname.split("/")[-1]
            mc = re.match(r"^res(\d{3})_no(\d{3})$", slug)
            if not mc:
                continue
            cid, cno = int(mc.group(1)), int(mc.group(2))
            if cid not in CHAR_ID_TO_INFO:
                continue
            unit_key, char_key = CHAR_ID_TO_INFO[cid]
            char_entry = cards_cat["units"].setdefault(unit_key, {}).setdefault(char_key, {
                "count": 0,
                "dir": f"..\\output\\2D_Assets\\Cards\\{unit_key}\\{char_key}\\Cards",
                "cards": [],
                "meta": {},
            })
            out_dir = os.path.join(CARDS_ROOT, unit_key, char_key, "Cards")
            os.makedirs(out_dir, exist_ok=True)
            c_set = set(char_entry["cards"])
            if not pull_bundle(device_fmap, bname, tmp):
                continue
            env = UnityPy.load(deobfuscate(open(tmp, "rb").read()))
            for obj in env.objects:
                if obj.type.name == "Texture2D":
                    d = obj.read()
                    if d.m_Width < 512:
                        continue
                    fname = f"card_{cno:03d}_{d.m_Name}.png"
                    d.image.save(os.path.join(out_dir, fname))
                    if fname not in c_set:
                        char_entry["cards"].append(fname)
                        c_set.add(fname)
                        char_entry.setdefault("meta", {})[fname] = {
                            "title": f"Card #{cno:03d}",
                            "trained": "after_training" in d.m_Name,
                        }
                        added_cards += 1
            char_entry["cards"].sort()
            char_entry["count"] = len(char_entry["cards"])
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print(f"Updated cards: +{added_cards} card images")

    with open(CARDS_CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(cards_cat, f, ensure_ascii=False, indent=2)
    print(f"Saved {CARDS_CATALOG_PATH}")


if __name__ == "__main__":
    main()
