import json
from pathlib import Path

with open("scratch/mmj_match_results.json", "r", encoding="utf-8") as f:
    mmj_data = json.load(f)

# Name mapping function
def map_eye_name(filename):
    fn = filename.lower()
    if "kaget2" in fn:
        return "kaget2"
    if "malu" in fn or "semangat" in fn:
        return "malu_semangat"
    if "diam" in fn or "netral" in fn:
        return "netral"
    if "lembut" in fn:
        return "lembut"
    if "kaget" in fn:
        return "kaget"
    if "marah" in fn and ("nutup" in fn or "tutup" in fn):
        return "marah_tutup"
    if "marah" in fn:
        return "marah"
    if "senyum" in fn and ("nutup" in fn or "tutup" in fn):
        return "senyum_tutup"
    if "tidur" in fn or "pejam" in fn:
        return "tidur"
    if "lega" in fn:
        return "lega"
    if "ngantuk" in fn:
        return "ngantuk"
    if "wink" in fn:
        return "wink"
    return fn.replace(".png", "")

def map_mouth_name(filename):
    fn = filename.lower().replace(" ", "").replace("_", "")
    if "menganga" in fn:
        return "menganga"
    if "bengong" in fn:
        return "bengong"
    if "cemberutkecil" in fn:
        return "cemberut_kecil"
    if "cemberutlebar" in fn:
        return "cemberut_lebar"
    if "diam" in fn:
        return "diam"
    if "kaget" in fn:
        return "kaget"
    if "marah" in fn:
        return "marah"
    if "mulutterbukakecil" in fn or "mulutterbukadikit" in fn:
        return "terbuka_dikit"
    if "mulutterbukalebar" in fn:
        return "terbuka_lebar"
    if "senyumkecil(bukamulut)" in fn:
        return "senyum_buka_kecil"
    if "senyumkecil" in fn:
        return "senyum_kecil"
    if "senyumlebar(bukamulut)" in fn:
        return "senyum_buka_lebar"
    if "senyumlebar" in fn:
        return "senyum_lebar"
    return fn.replace(".png", "")

formatted_mmj = {}
for char_name, char_data in mmj_data.items():
    formatted_mmj[char_name] = {"eyes": {}, "mouths": {}}
    for orig_f, d in char_data["eyes"].items():
        k = map_eye_name(orig_f)
        formatted_mmj[char_name]["eyes"][k] = {
            "x": d["x"],
            "y": d["y"],
            "file": orig_f
        }
    for orig_f, d in char_data["mouths"].items():
        k = map_mouth_name(orig_f)
        formatted_mmj[char_name]["mouths"][k] = {
            "x": d["x"],
            "y": d["y"],
            "file": orig_f
        }

print("=== MAPPED MMJ SUMMARY ===")
for char_name, d in formatted_mmj.items():
    print(f"\n{char_name}:")
    print(f"  Eyes ({len(d['eyes'])}): {list(d['eyes'].keys())}")
    print(f"  Mouths ({len(d['mouths'])}): {list(d['mouths'].keys())}")

with open("scratch/mmj_offsets_formatted.json", "w", encoding="utf-8") as f:
    json.dump(formatted_mmj, f, indent=2)

print("\nSaved scratch/mmj_offsets_formatted.json successfully!")
