import re
from pathlib import Path

html_path = Path("web_viewer/index.html")
content = html_path.read_text(encoding="utf-8")

old_func_pattern = """    function updateAvailableExpressions() {
      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      const availEyes = charData && charData.eyes ? charData.eyes : {};
      const availMouths = charData && charData.mouths ? charData.mouths : {};

      // Auto-fallback if current selected mood/mouth is not supported by newly loaded character
      if (!availEyes[currentMood]) {
        currentMood = 'netral';
      }
      if (!availMouths[currentMouth]) {
        currentMouth = 'diam';
      }

      // Update Eye buttons
      let eyeCount = 0;
      document.querySelectorAll('.mood-btn').forEach(btn => {
        const moodKey = btn.id.replace('btn-mood-', '');
        const isAvail = !!availEyes[moodKey];
        if (isAvail) {
          eyeCount++;
          btn.disabled = false;
          btn.classList.remove('opacity-20', 'cursor-not-allowed', 'pointer-events-none', 'border-dashed', 'line-through');
          if (moodKey === currentMood) {
            btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-pink-600/30 border border-pink-500/50 text-pink-200 text-[10px] font-bold text-center truncate';
          } else {
            btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
          }
        } else {
          btn.disabled = true;
          btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-slate-900/40 border border-dashed border-slate-800 text-slate-600 text-[10px] line-through opacity-20 cursor-not-allowed pointer-events-none text-center truncate';
        }
      });

      // Update Mouth buttons
      let mouthCount = 0;
      document.querySelectorAll('.mouth-btn').forEach(btn => {
        const mouthKey = btn.id.replace('btn-mouth-', '');
        const isAvail = !!availMouths[mouthKey];
        if (isAvail) {
          mouthCount++;
          btn.disabled = false;
          btn.classList.remove('opacity-20', 'cursor-not-allowed', 'pointer-events-none', 'border-dashed', 'line-through');
          if (mouthKey === currentMouth) {
            btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-indigo-600/30 border border-indigo-500/50 text-indigo-200 text-[10px] font-bold text-center truncate';
          } else {
            btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
          }
        } else {
          btn.disabled = true;
          btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-slate-900/40 border border-dashed border-slate-800 text-slate-600 text-[10px] line-through opacity-20 cursor-not-allowed pointer-events-none text-center truncate';
        }
      });

      // Update badges
      const moodBadge = document.getElementById('badge-mood-count');
      if (moodBadge) moodBadge.innerText = `${eyeCount} Variasi`;
      const mouthBadge = document.getElementById('badge-mouth-count');
      if (mouthBadge) mouthBadge.innerText = `${mouthCount} Variasi`;
    }"""

new_func = """    function updateAvailableExpressions() {
      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      const availEyes = charData && charData.eyes ? charData.eyes : {};
      const availMouths = charData && charData.mouths ? charData.mouths : {};

      // Auto-fallback if current selected mood/mouth is not supported by newly loaded character
      if (!availEyes[currentMood]) {
        currentMood = 'netral';
      }
      if (!availMouths[currentMouth]) {
        currentMouth = 'diam';
      }

      const charName = currentMySekaiName || 'karakter ini';

      // Update Eye buttons
      let eyeCount = 0;
      document.querySelectorAll('.mood-btn').forEach(btn => {
        const moodKey = btn.id.replace('btn-mood-', '');
        if (!btn.dataset.baseTitle) {
          btn.dataset.baseTitle = btn.getAttribute('title') || btn.innerText.trim();
        }
        const baseTitle = btn.dataset.baseTitle;
        const isAvail = !!availEyes[moodKey];

        if (isAvail) {
          eyeCount++;
          btn.disabled = false;
          btn.title = baseTitle;
          if (moodKey === currentMood) {
            btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-pink-600/30 border border-pink-500/50 text-pink-200 text-[10px] font-bold text-center truncate';
          } else {
            btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
          }
        } else {
          btn.disabled = true;
          btn.title = `${baseTitle} (Tidak tersedia untuk ${charName})`;
          btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-slate-900/60 border-2 border-dashed border-slate-500/70 text-slate-400 text-[10px] line-through cursor-not-allowed text-center truncate select-none shadow-inner';
        }
      });

      // Update Mouth buttons
      let mouthCount = 0;
      document.querySelectorAll('.mouth-btn').forEach(btn => {
        const mouthKey = btn.id.replace('btn-mouth-', '');
        if (!btn.dataset.baseTitle) {
          btn.dataset.baseTitle = btn.getAttribute('title') || btn.innerText.trim();
        }
        const baseTitle = btn.dataset.baseTitle;
        const isAvail = !!availMouths[mouthKey];

        if (isAvail) {
          mouthCount++;
          btn.disabled = false;
          btn.title = baseTitle;
          if (mouthKey === currentMouth) {
            btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-indigo-600/30 border border-indigo-500/50 text-indigo-200 text-[10px] font-bold text-center truncate';
          } else {
            btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
          }
        } else {
          btn.disabled = true;
          btn.title = `${baseTitle} (Tidak tersedia untuk ${charName})`;
          btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-slate-900/60 border-2 border-dashed border-slate-500/70 text-slate-400 text-[10px] line-through cursor-not-allowed text-center truncate select-none shadow-inner';
        }
      });

      // Update badges
      const moodBadge = document.getElementById('badge-mood-count');
      if (moodBadge) moodBadge.innerText = `${eyeCount} Variasi`;
      const mouthBadge = document.getElementById('badge-mouth-count');
      if (mouthBadge) mouthBadge.innerText = `${mouthCount} Variasi`;
    }"""

if old_func_pattern in content:
    content = content.replace(old_func_pattern, new_func, 1)
    html_path.write_text(content, encoding="utf-8")
    print("Successfully updated updateAvailableExpressions in web_viewer/index.html")
else:
    print("Error: old_func_pattern not found!")
