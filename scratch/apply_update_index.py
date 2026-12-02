import re

with open('web_viewer/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Read catalog JS snippet
with open('scratch/catalog_snippet.js', 'r', encoding='utf-8') as f:
    new_catalog_js = f.read()

# 2. Replace characterExpressionCatalog
catalog_regex = r'const characterExpressionCatalog = \{[\s\S]*?\n    \};'
if not re.search(catalog_regex, content):
    print("ERROR: catalog regex not matched!")
else:
    content = re.sub(catalog_regex, new_catalog_js.strip(), content, count=1)
    print("Catalog replaced successfully!")

# 3. Replace openEyeList
openeye_regex = r'const openEyeList = \[.*?\];'
new_openeye = "const openEyeList = ['netral', 'netral2', 'netral3', 'netral4', 'lembut', 'kaget', 'marah', 'marah2', 'ngantuk'];"
if not re.search(openeye_regex, content):
    print("ERROR: openEyeList regex not matched!")
else:
    content = re.sub(openeye_regex, new_openeye, content, count=1)
    print("openEyeList replaced successfully!")

# 4. Replace Buttons in HTML
buttons_pattern = r'<!-- Face Mood / Expression Selector[\s\S]*?<!-- Background Presets -->'

new_buttons_html = '''<!-- Face Mood / Expression Selector (17 Master Expressions) -->
          <div class="space-y-1.5 pt-2 border-t border-slate-800/60">
            <div class="flex items-center justify-between">
              <label class="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Facial Expression (Mata)</label>
              <span id="badge-mood-count" class="text-[9px] font-mono text-pink-400/80 bg-pink-500/10 px-1.5 py-0.5 rounded">17 Variasi</span>
            </div>
            <div class="grid grid-cols-3 gap-1">
              <button onclick="setMood('netral')" id="btn-mood-netral" class="mood-btn px-1.5 py-1 rounded-lg bg-pink-600/30 border border-pink-500/50 text-pink-200 text-[10px] font-bold text-center truncate" title="Netral">Netral</button>
              <button onclick="setMood('netral2')" id="btn-mood-netral2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Netral 2">Netral 2</button>
              <button onclick="setMood('netral3')" id="btn-mood-netral3" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Netral 3">Netral 3</button>
              <button onclick="setMood('netral4')" id="btn-mood-netral4" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Netral 4">Netral 4</button>
              <button onclick="setMood('lembut')" id="btn-mood-lembut" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Lembut">Lembut</button>
              <button onclick="setMood('kaget')" id="btn-mood-kaget" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Kaget">Kaget</button>
              <button onclick="setMood('kaget2')" id="btn-mood-kaget2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Kaget 2 (Mata Bulat)">Kaget 2</button>
              <button onclick="setMood('marah')" id="btn-mood-marah" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Marah">Marah</button>
              <button onclick="setMood('marah2')" id="btn-mood-marah2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Marah 2">Marah 2</button>
              <button onclick="setMood('marah_tutup')" id="btn-mood-marah_tutup" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Marah (Nutup Mata)">Marah Tutup</button>
              <button onclick="setMood('senyum_tutup')" id="btn-mood-senyum_tutup" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum (Nutup Mata)">Senyum</button>
              <button onclick="setMood('senyum2')" id="btn-mood-senyum2" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Senyum 2 (Nutup Mata)">Senyum 2</button>
              <button onclick="setMood('tidur')" id="btn-mood-tidur" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Tidur / Pejam">Tidur</button>
              <button onclick="setMood('lega')" id="btn-mood-lega" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Lega">Lega</button>
              <button onclick="setMood('wink')" id="btn-mood-wink" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Wink">Wink</button>
              <button onclick="setMood('ngantuk')" id="btn-mood-ngantuk" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Ngantuk">Ngantuk</button>
              <button onclick="setMood('malu_semangat')" id="btn-mood-malu_semangat" class="mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Malu / Semangat (> <)">Malu</button>
            </div>
          </div>

          <!-- Mouth Shape Selector (15 Master Shapes) -->
          <div class="space-y-1.5 pt-1">
            <div class="flex items-center justify-between">
              <label class="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Mouth Shape (Mulut)</label>
              <span id="badge-mouth-count" class="text-[9px] font-mono text-indigo-400/80 bg-indigo-500/10 px-1.5 py-0.5 rounded">15 Variasi</span>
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
            </div>
          </div>
        </div>

        <!-- Background Presets -->'''

if not re.search(buttons_pattern, content):
    print("ERROR: buttons pattern not matched!")
else:
    content = re.sub(buttons_pattern, new_buttons_html, content, count=1)
    print("Buttons HTML replaced successfully!")

# Save updated HTML
with open('web_viewer/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("web_viewer/index.html updated successfully!")
