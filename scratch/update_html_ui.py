with open("web_viewer/index.html", "r", encoding="utf-8") as f:
    content = f.read()

old_block = '''          <!-- Pose & Motion Selector -->
          <div class="space-y-1.5 pt-2 border-t border-slate-800/60" id="section-anim-selector">
            <div class="flex items-center justify-between">
              <label class="text-[10px] font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                <i data-lucide="play-circle" class="w-3.5 h-3.5 text-sky-400"></i>
                Pose & Motion
              </label>
              <span id="badge-anim-count" class="text-[9px] font-mono text-sky-400/80 bg-sky-500/10 px-1.5 py-0.5 rounded">6 Gerakan</span>
            </div>
            <div class="grid grid-cols-3 gap-1" id="anim-buttons-grid">
              <button onclick="playMySekaiAnim('Idle')" id="btn-anim-Idle" class="anim-btn px-1 py-1 rounded-lg bg-sky-600/30 border border-sky-500/50 text-sky-200 text-[10px] font-bold text-center truncate" title="Santai / Bernapas">🌸 Santai</button>
              <button onclick="playMySekaiAnim('Wave')" id="btn-anim-Wave" class="anim-btn px-1 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Melambai">👋 Lambai</button>
              <button onclick="playMySekaiAnim('Thinking')" id="btn-anim-Thinking" class="anim-btn px-1 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Berpikir / Merenung">🤔 Pikir</button>
              <button onclick="playMySekaiAnim('Joy')" id="btn-anim-Joy" class="anim-btn px-1 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Gembira / Loncat">✨ Senang</button>
              <button onclick="playMySekaiAnim('Bow')" id="btn-anim-Bow" class="anim-btn px-1 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="Membungkuk Sopan">🙇‍♀️ Hormat</button>
              <button onclick="playMySekaiAnim('TPose')" id="btn-anim-TPose" class="anim-btn px-1 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate" title="T-Pose (Rest)">🧍‍♀️ T-Pose</button>
            </div>
          </div>'''

new_block = '''          <!-- Pose & Motion Selector -->
          <div class="space-y-1.5 pt-2 border-t border-slate-800/60" id="section-anim-selector">
            <div class="flex items-center justify-between">
              <label class="text-[10px] font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                <i data-lucide="play-circle" class="w-3.5 h-3.5 text-sky-400"></i>
                Pose Karakter (Anti T-Pose)
              </label>
              <span id="badge-anim-count" class="text-[9px] font-mono text-sky-400/80 bg-sky-500/10 px-1.5 py-0.5 rounded">Pose Santai Aktif</span>
            </div>
            <div class="grid grid-cols-2 gap-1.5" id="anim-buttons-grid">
              <button onclick="playMySekaiAnim('Idle')" id="btn-anim-Idle" class="anim-btn px-2 py-1.5 rounded-lg bg-sky-600/30 border border-sky-500/50 text-sky-200 text-xs font-bold text-center truncate flex items-center justify-center gap-1.5" title="Pose Berdiri Santai & Bernapas Alami">
                🌸 Santai (Alami)
              </button>
              <button onclick="playMySekaiAnim('TPose')" id="btn-anim-TPose" class="anim-btn px-2 py-1.5 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-xs font-medium text-center truncate flex items-center justify-center gap-1.5" title="T-Pose Awal (Kaku)">
                🧍 T-Pose (Awal)
              </button>
            </div>
          </div>'''

assert old_block in content, "old_block not found in content!"
content = content.replace(old_block, new_block, 1)

with open("web_viewer/index.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Updated web_viewer/index.html successfully!")
