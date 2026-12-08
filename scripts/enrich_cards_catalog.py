import json
import re
import urllib.request

CHAR_ID_MAP = {
    "Ichika_Hoshino": 1, "Saki_Tenma": 2, "Honami_Mochizuki": 3, "Shiho_Hinomori": 4,
    "Minori_Hanasato": 5, "Haruka_Kiritani": 6, "Airi_Momoi": 7, "Shizuku_Hinomori": 8,
    "Kohane_Azusawa": 9, "An_Shiraishi": 10, "Akito_Shinonome": 11, "Toya_Aoyagi": 12,
    "Tsukasa_Tenma": 13, "Emu_Otori": 14, "Nene_Kusanagi": 15, "Rui_Kamishiro": 16,
    "Kanade_Yoisaki": 17, "Mafuyu_Asahina": 18, "Ena_Shinonome": 19, "Mizuki_Akiyama": 20,
    "Hatsune_Miku": 21, "Kagamine_Rin": 22, "Kagamine_Len": 23,
    "Megurine_Luka": 24, "MEIKO": 25, "KAITO": 26,
}

def main():
    req = urllib.request.Request(
        "https://raw.githubusercontent.com/Sekai-World/sekai-master-db-diff/main/cards.json",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    cards_db = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))

    by_bundle = {}
    for c in cards_db:
        ab = c.get("assetbundleName")
        if ab:
            by_bundle[ab] = {
                "rarity": c.get("cardRarityType", ""),
                "attr": c.get("attr", ""),
                "prefix": c.get("prefix", ""),
            }

    with open("web_viewer/cards_catalog.json", "r", encoding="utf-8") as f:
        catalog = json.load(f)

    matched = 0
    total_files = 0
    for unit_name, chars in catalog.get("units", {}).items():
        for char_name, char_obj in chars.items():
            cid = CHAR_ID_MAP.get(char_name)
            if not cid:
                continue
            meta = {}
            for fn in char_obj.get("cards", []):
                total_files += 1
                m = re.match(r"^card_(\d+)_card_", fn)
                if not m:
                    continue
                no_str = m.group(1)
                ab = f"res{cid:03d}_no{no_str}"
                if ab in by_bundle:
                    meta[no_str] = by_bundle[ab]
                    matched += 1
            char_obj["meta"] = meta

    # Enrich stamps metadata with unit & title
    req_st = urllib.request.Request(
        "https://raw.githubusercontent.com/Sekai-World/sekai-master-db-diff/main/stamps.json",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    stamps_db = json.loads(urllib.request.urlopen(req_st, timeout=20).read().decode("utf-8"))
    st_by_ab = {s.get("assetbundleName"): s for s in stamps_db if s.get("assetbundleName")}

    def cid_to_unit(cid):
        if not cid:
            return "Other"
        if 1 <= cid <= 4:
            return "Leo_need"
        if 5 <= cid <= 8:
            return "More_More_Jump"
        if 9 <= cid <= 12:
            return "Vivid_Bad_Squad"
        if 13 <= cid <= 16:
            return "Wonderlands_Showtime"
        if 17 <= cid <= 20:
            return "Nightcord_25ji"
        if 21 <= cid <= 26:
            return "Virtual_Singer"
        return "Other"

    st_meta = {}
    st_matched = 0
    for fn in catalog.get("stamps", {}).get("stamps", []):
        ab = fn.replace("stamp_", "stamp").replace(".png", "")
        info = st_by_ab.get(ab)
        if info:
            st_matched += 1
            st_meta[fn] = {
                "unit": cid_to_unit(info.get("characterId1")),
                "name": info.get("name", ""),
            }
        else:
            st_meta[fn] = {"unit": "Other", "name": ""}
    if "stamps" in catalog:
        catalog["stamps"]["meta"] = st_meta

    with open("web_viewer/cards_catalog.json", "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

    print(f"Enriched cards_catalog.json: matched {matched} / {total_files} card files, {st_matched} / {len(st_meta)} stamps.")

if __name__ == "__main__":
    main()
