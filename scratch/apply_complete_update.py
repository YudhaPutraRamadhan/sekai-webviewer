import json
import re

# 1. Load complete catalog
with open('scratch/complete_catalog.json', encoding='utf-8') as f:
    catalog = json.load(f)

# Format catalog as JS code
lines = ["    const characterExpressionCatalog = {"]
char_keys = sorted(list(catalog.keys()))
for idx, char_key in enumerate(char_keys):
    char_data = catalog[char_key]
    lines.append(f'      "{char_key}": {{')
    
    # eyes
    lines.append('        eyes: {')
    eye_items = list(char_data['eyes'].items())
    for e_idx, (k, v) in enumerate(eye_items):
        comma = ',' if e_idx < len(eye_items) - 1 else ''
        lines.append(f'          "{k}": {{ x: {v["x"]:.2f}, y: {v["y"]:.3f} }}{comma}')
    lines.append('        },')
    
    # mouths
    lines.append('        mouths: {')
    mouth_items = list(char_data['mouths'].items())
    for m_idx, (k, v) in enumerate(mouth_items):
        comma = ',' if m_idx < len(mouth_items) - 1 else ''
        lines.append(f'          "{k}": {{ x: {v["x"]:.2f}, y: {v["y"]:.2f} }}{comma}')
    lines.append('        }')
    
    char_comma = ',' if idx < len(char_keys) - 1 else ''
    lines.append(f'      }}{char_comma}')

lines.append('    };')

js_catalog = '\n'.join(lines)

# 2. Prepare HTML buttons
new_buttons_html = '''<!-- Face Mood / Expression Selector (Master Expressions) -->
          <div class="space-y-1.5 pt-2 border-t border-slate-800/60">
            <div class="flex items-center justify-between">
              <label class="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Facial Expression (Mata)</label>
              <span id="badge-mood-count" class="text-[9px] font-mono text-pink-400/80 bg-pink-500/10 px-1.5 py-0.5 rounded">23 Variasi</span>
            </div>
            <div class="grid grid-cols-3 gap-1">
              <button onclick="setMood('netral')" id="btn-mood-netral" class="mood-btn px-1.5 py-1 rounded-lg bg-pink-600/30 border border-pink-500/50 text-pink-200 text-[10px] font-bold text-center truncate" title="Netral">Netral</button>
              <button onclick="setMood('netral2')" id="btn-mood-netral2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Netral 2">Netral 2</button>
              <button onclick="setMood('netral3')" id="btn-mood-netral3" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Netral 3">Netral 3</button>
              <button onclick="setMood('netral4')" id="btn-mood-netral4" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Netral 4">Netral 4</button>
              <button onclick="setMood('netral5')" id="btn-mood-netral5" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Netral 5">Netral 5</button>
              <button onclick="setMood('lembut')" id="btn-mood-lembut" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Lembut">Lembut</button>
              <button onclick="setMood('lembut2')" id="btn-mood-lembut2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Lembut 2">Lembut 2</button>
              <button onclick="setMood('kaget')" id="btn-mood-kaget" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Kaget">Kaget</button>
              <button onclick="setMood('kaget2')" id="btn-mood-kaget2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Kaget 2 (Mata Bulat)">Kaget 2</button>
              <button onclick="setMood('kaget3')" id="btn-mood-kaget3" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Kaget 3 (Tsukasa Shock)">Kaget 3</button>
              <button onclick="setMood('marah')" id="btn-mood-marah" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Marah">Marah</button>
              <button onclick="setMood('marah2')" id="btn-mood-marah2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Marah 2">Marah 2</button>
              <button onclick="setMood('marah_tutup')" id="btn-mood-marah_tutup" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Marah (Nutup Mata)">Marah Tutup</button>
              <button onclick="setMood('senyum_tutup')" id="btn-mood-senyum_tutup" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum (Nutup Mata)">Senyum</button>
              <button onclick="setMood('senyum2')" id="btn-mood-senyum2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum 2 (Nutup Mata)">Senyum 2</button>
              <button onclick="setMood('senyum3')" id="btn-mood-senyum3" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum 3 (Nutup Mata)">Senyum 3</button>
              <button onclick="setMood('tidur')" id="btn-mood-tidur" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Tidur / Pejam">Tidur</button>
              <button onclick="setMood('lega')" id="btn-mood-lega" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Lega">Lega</button>
              <button onclick="setMood('wink')" id="btn-mood-wink" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Wink">Wink</button>
              <button onclick="setMood('ngantuk')" id="btn-mood-ngantuk" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Ngantuk">Ngantuk</button>
              <button onclick="setMood('malu_semangat')" id="btn-mood-malu_semangat" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Malu / Semangat (> <)">Malu</button>
              <button onclick="setMood('malu_semangat2')" id="btn-mood-malu_semangat2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Malu 2 (> <)">Malu 2</button>
              <button onclick="setMood('semangat_mata')" id="btn-mood-semangat_mata" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Semangat (Wonderhoi Eyes)">Semangat</button>
            </div>
          </div>

          <!-- Mouth Shape Selector (Master Shapes) -->
          <div class="space-y-1.5 pt-1">
            <div class="flex items-center justify-between">
              <label class="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Mouth Shape (Mulut)</label>
              <span id="badge-mouth-count" class="text-[9px] font-mono text-indigo-400/80 bg-indigo-500/10 px-1.5 py-0.5 rounded">20 Variasi</span>
            </div>
            <div class="grid grid-cols-3 gap-1">
              <button onclick="setMouth('diam')" id="btn-mouth-diam" class="mouth-btn px-1.5 py-1 rounded-lg bg-indigo-600/30 border border-indigo-500/50 text-indigo-200 text-[10px] font-bold text-center truncate" title="Diam">Diam</button>
              <button onclick="setMouth('senyum_kecil')" id="btn-mouth-senyum_kecil" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum Kecil">Senyum Kecil</button>
              <button onclick="setMouth('senyum_lebar')" id="btn-mouth-senyum_lebar" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum Lebar">Senyum Lebar</button>
              <button onclick="setMouth('senyum_buka_kecil')" id="btn-mouth-senyum_buka_kecil" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum Buka Kecil">Senyum Buka Kecil</button>
              <button onclick="setMouth('senyum_buka_lebar')" id="btn-mouth-senyum_buka_lebar" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum Buka Lebar">Senyum Buka Lebar</button>
              <button onclick="setMouth('terbuka_dikit')" id="btn-mouth-terbuka_dikit" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Buka Dikit">Buka Dikit</button>
              <button onclick="setMouth('terbuka_lebar')" id="btn-mouth-terbuka_lebar" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Buka Lebar">Buka Lebar</button>
              <button onclick="setMouth('cemberut_kecil')" id="btn-mouth-cemberut_kecil" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Cemberut Kecil">Cemberut Kecil</button>
              <button onclick="setMouth('cemberut_lebar')" id="btn-mouth-cemberut_lebar" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Cemberut Lebar">Cemberut Lebar</button>
              <button onclick="setMouth('marah')" id="btn-mouth-marah" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Marah">Marah</button>
              <button onclick="setMouth('marah2')" id="btn-mouth-marah2" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Marah 2">Marah 2</button>
              <button onclick="setMouth('bengong')" id="btn-mouth-bengong" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Bengong">Bengong</button>
              <button onclick="setMouth('kaget')" id="btn-mouth-kaget" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Kaget">Kaget</button>
              <button onclick="setMouth('menganga')" id="btn-mouth-menganga" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Menganga">Menganga</button>
              <button onclick="setMouth('semangat')" id="btn-mouth-semangat" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Semangat">Semangat</button>
              <button onclick="setMouth('mulut_kucing')" id="btn-mouth-mulut_kucing" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Mulut Kucing (:3)">Mulut Kucing</button>
              <button onclick="setMouth('mulut_kucing2')" id="btn-mouth-mulut_kucing2" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Kucing 2 (:3c)">Kucing 2</button>
              <button onclick="setMouth('smug')" id="btn-mouth-smug" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Smug (:>)">Smug</button>
              <button onclick="setMouth('senyum_smug')" id="btn-mouth-senyum_smug" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum Smug">Senyum Smug</button>
              <button onclick="setMouth('smug_buka')" id="btn-mouth-smug_buka" class="mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Smug Buka">Smug Buka</button>
            </div>
          </div>
        </div>

        <!-- Background Presets -->'''

# 3. Read current index.html
with open('web_viewer/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace catalog
catalog_regex = r'const characterExpressionCatalog = \{[\s\S]*?\n    \};'
content = re.sub(catalog_regex, js_catalog.strip(), content, count=1)
print("Replaced catalog with 31 characters!")

# Replace openEyeList
openeye_regex = r'const openEyeList = \[.*?\];'
new_openeye = "const openEyeList = ['netral', 'netral2', 'netral3', 'netral4', 'netral5', 'lembut', 'lembut2', 'kaget', 'marah', 'marah2', 'ngantuk'];"
content = re.sub(openeye_regex, new_openeye, content, count=1)
print("Replaced openEyeList!")

# Replace buttons HTML
buttons_pattern = r'<!-- Face Mood / Expression Selector[\s\S]*?<!-- Background Presets -->'
content = re.sub(buttons_pattern, new_buttons_html, content, count=1)
print("Replaced buttons HTML!")

# Save
with open('web_viewer/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("web_viewer/index.html updated successfully with complete 31-character roster!")
