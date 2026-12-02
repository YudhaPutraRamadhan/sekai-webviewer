import json
import re
from pathlib import Path

# Load correct MMJ
with open("scratch/mmj_match_correct_y.json", "r", encoding="utf-8") as f:
    mmj_raw = json.load(f)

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
for char_name, char_data in mmj_raw.items():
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

# Combine with Nightcord
with open("scratch/nightcord_offsets_formatted.json", "r", encoding="utf-8") as f:
    nightcord = json.load(f)

combined = {}
combined.update(nightcord)
combined.update(formatted_mmj)

# Build JS
lines = ["    const characterExpressionCatalog = {"]
for char_idx, (char_name, data) in enumerate(combined.items()):
    lines.append(f'      "{char_name}": {{')
    lines.append('        eyes: {')
    eye_items = []
    for k, v in data["eyes"].items():
        eye_items.append(f'          "{k}": {{ x: {v["x"]:.2f}, y: {v["y"]:.3f} }}')
    lines.append(",\n".join(eye_items))
    lines.append('        },')
    lines.append('        mouths: {')
    mouth_items = []
    for k, v in data["mouths"].items():
        mouth_items.append(f'          "{k}": {{ x: {v["x"]:.2f}, y: {v["y"]:.2f} }}')
    lines.append(",\n".join(mouth_items))
    lines.append('        }')
    comma = "," if char_idx < len(combined) - 1 else ""
    lines.append(f'      }}{comma}')
lines.append("    };")
new_js = "\n".join(lines)

# Apply to index.html
html_path = Path("web_viewer/index.html")
content = html_path.read_text(encoding="utf-8")

start_idx = content.find("const characterExpressionCatalog = {")
if start_idx == -1:
    start_idx = content.find("    const characterExpressionCatalog = {")

end_needle = "    const openEyeList = ['netral', 'lembut', 'kaget', 'kaget2', 'marah', 'ngantuk'];"
end_idx = content.find(end_needle)

content = content[:start_idx] + new_js.strip() + "\n\n" + content[end_idx:]

target_halfblink = """    function getHalfBlinkOffset() {
      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      if (charData && charData.eyes && charData.eyes['ngantuk']) {
        return { x: charData.eyes['ngantuk'].x, y: charData.eyes['ngantuk'].y };
      }
      return { x: 0.0, y: 0.875 };
    }"""

content = re.sub(r'function getHalfBlinkOffset\(\) \{[\s\S]*?return \{ x: 0\.0, y: 0\.875 \};\s*\}', target_halfblink.strip(), content)

html_path.write_text(content, encoding="utf-8")
print("Successfully applied correct MMJ catalog to web_viewer/index.html!")
