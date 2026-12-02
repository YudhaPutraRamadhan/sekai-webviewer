import re
from pathlib import Path

html_path = Path("web_viewer/index.html")
content = html_path.read_text(encoding="utf-8")

# 1. Read characterExpressionCatalog JS code
catalog_js = Path("scratch/character_expression_catalog.js").read_text(encoding="utf-8")

# Replacement block for lines 623-741:
new_expression_system = f"""{catalog_js}

    const openEyeList = ['netral', 'lembut', 'kaget', 'marah', 'ngantuk'];

    function toggleBreathing(enabled) {{
      isBreathing = enabled;
      if (!enabled && modelMySekai) {{
        modelMySekai.scale.set(1, 1, 1);
        modelMySekai.position.y = baseMySekaiPosY;
        modelMySekai.rotation.set(0, 0, 0);
      }}
    }}

    function getMoodOffsets(mood) {{
      if (mood === 'normal') mood = 'netral';
      if (mood === 'smile') mood = 'senyum_tutup';
      if (mood === 'sleepy') mood = 'tidur';
      if (mood === 'surprise') mood = 'kaget';

      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      if (charData && charData.eyes && charData.eyes[mood]) {{
        return {{ x: charData.eyes[mood].x, y: charData.eyes[mood].y }};
      }}
      if (charData && charData.eyes && charData.eyes['netral']) {{
        return {{ x: charData.eyes['netral'].x, y: charData.eyes['netral'].y }};
      }}
      return {{ x: 0.0, y: 0.0 }};
    }}

    function getMouthOffsets(mouth) {{
      if (mouth === 'neutral') mouth = 'diam';
      if (mouth === 'open' || mouth === 'speak') mouth = 'terbuka_dikit';
      if (mouth === 'smile') mouth = 'senyum_kecil';

      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      if (charData && charData.mouths && charData.mouths[mouth]) {{
        return {{ x: charData.mouths[mouth].x, y: charData.mouths[mouth].y }};
      }}
      if (charData && charData.mouths && charData.mouths['diam']) {{
        return {{ x: charData.mouths['diam'].x, y: charData.mouths['diam'].y }};
      }}
      return {{ x: 0.0, y: 0.0 }};
    }}

    function isOpenEyeMood(mood) {{
      return openEyeList.includes(mood);
    }}

    function getHalfBlinkOffset() {{
      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      if (charData && charData.eyes && charData.eyes['ngantuk']) {{
        return {{ x: charData.eyes['ngantuk'].x, y: charData.eyes['ngantuk'].y }};
      }}
      return {{ x: 0.0, y: 0.875 }};
    }}

    function updateAvailableExpressions() {{
      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      const availEyes = charData && charData.eyes ? charData.eyes : {{}};
      const availMouths = charData && charData.mouths ? charData.mouths : {{}};

      // Auto-fallback if current selected mood/mouth is not supported by newly loaded character
      if (!availEyes[currentMood]) {{
        currentMood = 'netral';
      }}
      if (!availMouths[currentMouth]) {{
        currentMouth = 'diam';
      }}

      // Update Eye buttons
      let eyeCount = 0;
      document.querySelectorAll('.mood-btn').forEach(btn => {{
        const moodKey = btn.id.replace('btn-mood-', '');
        const isAvail = !!availEyes[moodKey];
        if (isAvail) {{
          eyeCount++;
          btn.disabled = false;
          btn.classList.remove('opacity-20', 'cursor-not-allowed', 'pointer-events-none', 'border-dashed', 'line-through');
          if (moodKey === currentMood) {{
            btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-pink-600/30 border border-pink-500/50 text-pink-200 text-[10px] font-bold text-center truncate';
          }} else {{
            btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
          }}
        }} else {{
          btn.disabled = true;
          btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-slate-900/40 border border-dashed border-slate-800 text-slate-600 text-[10px] line-through opacity-20 cursor-not-allowed pointer-events-none text-center truncate';
        }}
      }});

      // Update Mouth buttons
      let mouthCount = 0;
      document.querySelectorAll('.mouth-btn').forEach(btn => {{
        const mouthKey = btn.id.replace('btn-mouth-', '');
        const isAvail = !!availMouths[mouthKey];
        if (isAvail) {{
          mouthCount++;
          btn.disabled = false;
          btn.classList.remove('opacity-20', 'cursor-not-allowed', 'pointer-events-none', 'border-dashed', 'line-through');
          if (mouthKey === currentMouth) {{
            btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-indigo-600/30 border border-indigo-500/50 text-indigo-200 text-[10px] font-bold text-center truncate';
          }} else {{
            btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
          }}
        }} else {{
          btn.disabled = true;
          btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-slate-900/40 border border-dashed border-slate-800 text-slate-600 text-[10px] line-through opacity-20 cursor-not-allowed pointer-events-none text-center truncate';
        }}
      }});

      // Update badges
      const moodBadge = document.getElementById('badge-mood-count');
      if (moodBadge) moodBadge.innerText = `${{eyeCount}} Variasi`;
      const mouthBadge = document.getElementById('badge-mouth-count');
      if (mouthBadge) mouthBadge.innerText = `${{mouthCount}} Variasi`;
    }}

    function toggleAutoBlink(enabled) {{
      isAutoBlink = enabled;
      isBlinking = false;
      nextBlinkTime = performance.now() + 5000;
      if (eyeMaterial && eyeMaterial.map) {{
        const off = getMoodOffsets(currentMood);
        eyeMaterial.map.offset.y = off.y;
        eyeMaterial.map.offset.x = off.x;
      }}
    }}

    function toggleLookAt(enabled) {{
      isLookAtCursor = enabled;
      if (!enabled && modelMySekai) {{
        modelMySekai.rotation.x = 0;
        modelMySekai.rotation.y = 0;
      }}
    }}

    function setMood(mood) {{
      if (mood === 'normal') mood = 'netral';
      if (mood === 'smile') mood = 'senyum_tutup';
      if (mood === 'sleepy') mood = 'tidur';
      if (mood === 'surprise') mood = 'kaget';

      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      if (charData && charData.eyes && !charData.eyes[mood]) return;

      currentMood = mood;
      document.querySelectorAll('.mood-btn').forEach(btn => {{
        const mKey = btn.id.replace('btn-mood-', '');
        if (charData && charData.eyes && !charData.eyes[mKey]) return;
        btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
      }});
      const activeBtn = document.getElementById(`btn-mood-${{mood}}`);
      if (activeBtn) {{
        activeBtn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-pink-600/30 border border-pink-500/50 text-pink-200 text-[10px] font-bold text-center truncate';
      }}

      isBlinking = false;
      nextBlinkTime = performance.now() + 5000;

      if (eyeMaterial && eyeMaterial.map) {{
        const off = getMoodOffsets(mood);
        eyeMaterial.map.offset.y = off.y;
        eyeMaterial.map.offset.x = off.x;
      }}
    }}

    function setMouth(mouth) {{
      if (mouth === 'neutral') mouth = 'diam';
      if (mouth === 'open' || mouth === 'speak') mouth = 'terbuka_dikit';
      if (mouth === 'smile') mouth = 'senyum_kecil';

      const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
      if (charData && charData.mouths && !charData.mouths[mouth]) return;

      currentMouth = mouth;
      document.querySelectorAll('.mouth-btn').forEach(btn => {{
        const mKey = btn.id.replace('btn-mouth-', '');
        if (charData && charData.mouths && !charData.mouths[mKey]) return;
        btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
      }});
      const activeBtn = document.getElementById(`btn-mouth-${{mouth}}`);
      if (activeBtn) {{
        activeBtn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-indigo-600/30 border border-indigo-500/50 text-indigo-200 text-[10px] font-bold text-center truncate';
      }}

      if (mouthMaterial && mouthMaterial.map) {{
        const off = getMouthOffsets(mouth);
        mouthMaterial.map.offset.y = off.y;
        mouthMaterial.map.offset.x = off.x;
      }}
    }}"""

# Find target block from `// All 9 Eye Expressions` to `setMouth(mouth) { ... }`
pattern_start = "    // All 9 Eye Expressions (8 from Ena_Eye Expression + 1 Wink)"
pattern_end = "      if (mouthMaterial && mouthMaterial.map) {\n        const off = mouthOffsets[mouth] || { x: 0.0, y: 0.0 };\n        mouthMaterial.map.offset.y = off.y;\n        mouthMaterial.map.offset.x = off.x;\n      }\n    }"

start_pos = content.find(pattern_start)
end_pos = content.find(pattern_end) + len(pattern_end)

if start_pos == -1 or end_pos == -1:
    print(f"Error finding pattern: start={start_pos}, end={end_pos}")
    exit(1)

content = content[:start_pos] + new_expression_system.strip() + content[end_pos:]

# 2. Update `loadMySekaiModel` to derive `activeMySekaiCode` and call `updateAvailableExpressions()`
target_load = """    function loadMySekaiModel(filePath, displayName) {
      const loader = new THREE.GLTFLoader();
      const actualPath = filePath.startsWith('models/') ? filePath : `models/${filePath}`;
      currentMySekaiFile = actualPath;
      currentMySekaiName = displayName;
      eyeMaterial = null;
      mouthMaterial = null;"""

replace_load = """    function loadMySekaiModel(filePath, displayName) {
      const loader = new THREE.GLTFLoader();
      const actualPath = filePath.startsWith('models/') ? filePath : `models/${filePath}`;
      currentMySekaiFile = actualPath;
      currentMySekaiName = displayName;
      const pathParts = actualPath.split('/');
      const fileNameWithExt = pathParts[pathParts.length - 1];
      activeMySekaiCode = fileNameWithExt.replace(/\\.[^/.]+$/, "");
      eyeMaterial = null;
      mouthMaterial = null;"""

if target_load in content:
    content = content.replace(target_load, replace_load, 1)
else:
    print("Warning: target_load not found")

target_apply = """        document.getElementById('poly-badge-mysekai').innerText = `${totalVerts.toLocaleString()} verts`;
        applyWarmthMySekai();
        setMood(currentMood);
        setMouth(currentMouth);"""

replace_apply = """        document.getElementById('poly-badge-mysekai').innerText = `${totalVerts.toLocaleString()} verts`;
        applyWarmthMySekai();
        updateAvailableExpressions();
        setMood(currentMood);
        setMouth(currentMouth);"""

if target_apply in content:
    content = content.replace(target_apply, replace_apply, 1)
else:
    print("Warning: target_apply not found")

# 3. Update `animate()` auto-blinking Stage 1, 2, 3
target_blink = """                if (elapsed < 35) {
                  // Stage 1: Half-closed eyelid (R7 C0)
                  eyeMaterial.map.offset.y = 0.875;
                  eyeMaterial.map.offset.x = 0.0;
                } else if (elapsed < 110) {
                  // Stage 2: Fully closed eye line (R1 C0)
                  eyeMaterial.map.offset.y = 0.125;
                  eyeMaterial.map.offset.x = 0.0;
                } else if (elapsed < 145) {
                  // Stage 3: Half-closed eyelid (R7 C0)
                  eyeMaterial.map.offset.y = 0.875;
                  eyeMaterial.map.offset.x = 0.0;"""

replace_blink = """                if (elapsed < 35) {
                  // Stage 1: Half-closed eyelid
                  const halfOff = getHalfBlinkOffset();
                  eyeMaterial.map.offset.y = halfOff.y;
                  eyeMaterial.map.offset.x = halfOff.x;
                } else if (elapsed < 110) {
                  // Stage 2: Dynamic fully closed eye line
                  const closedOff = getMoodOffsets('tidur');
                  eyeMaterial.map.offset.y = closedOff.y;
                  eyeMaterial.map.offset.x = closedOff.x;
                } else if (elapsed < 145) {
                  // Stage 3: Half-closed eyelid
                  const halfOff = getHalfBlinkOffset();
                  eyeMaterial.map.offset.y = halfOff.y;
                  eyeMaterial.map.offset.x = halfOff.x;"""

if target_blink in content:
    content = content.replace(target_blink, replace_blink, 1)
else:
    print("Warning: target_blink not found")

html_path.write_text(content, encoding="utf-8")
print("Successfully updated web_viewer/index.html!")
