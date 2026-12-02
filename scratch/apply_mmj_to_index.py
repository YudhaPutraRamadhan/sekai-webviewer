import re
from pathlib import Path

html_path = Path("web_viewer/index.html")
content = html_path.read_text(encoding="utf-8")

# 1. Update HTML buttons for Eyes to include Kaget 2 and Malu
old_buttons = """              <button onclick="setMood('wink')" id="btn-mood-wink" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Wink">Wink</button>
              <button onclick="setMood('ngantuk')" id="btn-mood-ngantuk" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Ngantuk">Ngantuk</button>
            </div>"""

new_buttons = """              <button onclick="setMood('wink')" id="btn-mood-wink" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Wink">Wink</button>
              <button onclick="setMood('ngantuk')" id="btn-mood-ngantuk" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Ngantuk">Ngantuk</button>
              <button onclick="setMood('kaget2')" id="btn-mood-kaget2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Kaget 2 (Mata Bulat)">Kaget 2</button>
              <button onclick="setMood('malu_semangat')" id="btn-mood-malu_semangat" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Malu / Semangat (> <)">Malu</button>
            </div>"""

if old_buttons in content:
    content = content.replace(old_buttons, new_buttons, 1)
    print("Updated eye buttons in HTML!")
else:
    print("Error: old_buttons not found in HTML!")

# 2. Replace characterExpressionCatalog with all 11 characters
combined_catalog_js = Path("scratch/all_characters_expression_catalog.js").read_text(encoding="utf-8")

# Find the start of characterExpressionCatalog to the end of it
start_idx = content.find("const characterExpressionCatalog = {")
if start_idx == -1:
    start_idx = content.find("    const characterExpressionCatalog = {")

end_needle = "    const openEyeList = ['netral', 'lembut', 'kaget', 'marah', 'ngantuk'];"
end_idx = content.find(end_needle)

if start_idx == -1 or end_idx == -1:
    print(f"Error finding catalog boundaries: start={start_idx}, end={end_idx}")
else:
    new_catalog_and_open = f"""{combined_catalog_js}

    const openEyeList = ['netral', 'lembut', 'kaget', 'kaget2', 'marah', 'ngantuk'];"""
    content = content[:start_idx] + new_catalog_and_open.strip() + "\n\n" + content[end_idx + len(end_needle):]
    print("Updated characterExpressionCatalog in JS!")

# 3. Update getHalfBlinkOffset
old_halfblink = """    function getHalfBlinkOffset() {
      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      if (charData && charData.eyes && charData.eyes['ngantuk']) {
        return { x: charData.eyes['ngantuk'].x, y: charData.eyes['ngantuk'].y };
      }
      return { x: 0.0, y: 0.875 };
    }"""

new_halfblink = """    function getHalfBlinkOffset() {
      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      if (charData && charData.eyes && charData.eyes['ngantuk']) {
        return { x: charData.eyes['ngantuk'].x, y: charData.eyes['ngantuk'].y };
      }
      if (charData && charData.eyes && charData.eyes['tidur'] && charData.eyes['tidur'].y === 0.75) {
        return { x: 0.0, y: 0.375 };
      }
      return { x: 0.0, y: 0.875 };
    }"""

if old_halfblink in content:
    content = content.replace(old_halfblink, new_halfblink, 1)
    print("Updated getHalfBlinkOffset!")
else:
    print("Warning: old_halfblink not found")

html_path.write_text(content, encoding="utf-8")
print("Finished writing web_viewer/index.html!")
