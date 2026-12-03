// MySEKAI Chibi eye/mouth expressions, auto-blink & look-at-cursor
function getMoodOffsets(mood) {
  if (mood === 'normal') mood = 'netral';
  if (mood === 'smile') mood = 'senyum_tutup';
  if (mood === 'sleepy') mood = 'tidur';
  if (mood === 'surprise') mood = 'kaget';

  const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
  if (charData && charData.eyes && charData.eyes[mood]) {
    return { x: charData.eyes[mood].x, y: charData.eyes[mood].y };
  }
  if (charData && charData.eyes && charData.eyes['netral']) {
    return { x: charData.eyes['netral'].x, y: charData.eyes['netral'].y };
  }
  return { x: 0.0, y: 0.0 };
}

function getMouthOffsets(mouth) {
  if (mouth === 'neutral') mouth = 'diam';
  if (mouth === 'open' || mouth === 'speak') mouth = 'terbuka_dikit';
  if (mouth === 'smile') mouth = 'senyum_kecil';

  const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
  if (charData && charData.mouths && charData.mouths[mouth]) {
    return { x: charData.mouths[mouth].x, y: charData.mouths[mouth].y };
  }
  if (charData && charData.mouths && charData.mouths['diam']) {
    return { x: charData.mouths['diam'].x, y: charData.mouths['diam'].y };
  }
  return { x: 0.0, y: 0.0 };
}

function isOpenEyeMood(mood) {
  return openEyeList.includes(mood);
}

function getHalfBlinkOffset() {
  const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
  if (charData && charData.eyes && charData.eyes['ngantuk']) {
    return { x: charData.eyes['ngantuk'].x, y: charData.eyes['ngantuk'].y };
  }
  if (charData && charData.eyes && charData.eyes['tidur']) {
    return { x: charData.eyes['tidur'].x, y: charData.eyes['tidur'].y };
  }
  return getMoodOffsets('tidur');
}

function updateAvailableExpressions() {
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

  // Update Eye buttons (only show expressions supported by current character)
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
      btn.className = 'mood-btn hidden';
    }
  });

  // Update Mouth buttons (only show mouth shapes supported by current character)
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
      btn.className = 'mouth-btn hidden';
    }
  });

  // Update badges
  const moodBadge = document.getElementById('badge-mood-count');
  if (moodBadge) moodBadge.innerText = `${eyeCount} Variasi`;
  const mouthBadge = document.getElementById('badge-mouth-count');
  if (mouthBadge) mouthBadge.innerText = `${mouthCount} Variasi`;
}

function toggleAutoBlink(enabled) {
  isAutoBlink = enabled;
  isBlinking = false;
  nextBlinkTime = performance.now() + 5000;
  if (eyeMaterial && eyeMaterial.map) {
    const off = getMoodOffsets(currentMood);
    eyeMaterial.map.offset.y = off.y;
    eyeMaterial.map.offset.x = off.x;
  }
}

function toggleLookAt(enabled) {
  isLookAtCursor = enabled;
  if (!enabled && modelMySekai) {
    modelMySekai.rotation.x = 0;
    modelMySekai.rotation.y = 0;
  }
}

function setMood(mood, autoResume = true) {
  if (mood === 'normal') mood = 'netral';
  if (mood === 'smile') mood = 'senyum_tutup';
  if (mood === 'sleepy') mood = 'tidur';
  if (mood === 'surprise') mood = 'kaget';

  const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
  if (charData && charData.eyes && !charData.eyes[mood]) return;

  currentMood = mood;
  document.querySelectorAll('.mood-btn').forEach(btn => {
    const mKey = btn.id.replace('btn-mood-', '');
    if (charData && charData.eyes && !charData.eyes[mKey]) return;
    btn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
  });
  const activeBtn = document.getElementById(`btn-mood-${mood}`);
  if (activeBtn) {
    activeBtn.className = 'mood-btn px-1.5 py-1 rounded-lg bg-pink-600/30 border border-pink-500/50 text-pink-200 text-[10px] font-bold text-center truncate';
  }

  isBlinking = false;
  nextBlinkTime = performance.now() + 5000;

  if (eyeMaterial && eyeMaterial.map) {
    const off = getMoodOffsets(mood);
    eyeMaterial.map.offset.y = off.y;
    eyeMaterial.map.offset.x = off.x;
  }
  if (autoResume && typeof resumeMySekaiPlayback === 'function') {
    resumeMySekaiPlayback();
  }
  syncUrlState();
}

function setMouth(mouth, autoResume = true) {
  if (mouth === 'neutral') mouth = 'diam';
  if (mouth === 'open' || mouth === 'speak') mouth = 'terbuka_dikit';
  if (mouth === 'smile') mouth = 'senyum_kecil';

  const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
  if (charData && charData.mouths && !charData.mouths[mouth]) return;

  currentMouth = mouth;
  document.querySelectorAll('.mouth-btn').forEach(btn => {
    const mKey = btn.id.replace('btn-mouth-', '');
    if (charData && charData.mouths && !charData.mouths[mKey]) return;
    btn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium text-center truncate';
  });
  const activeBtn = document.getElementById(`btn-mouth-${mouth}`);
  if (activeBtn) {
    activeBtn.className = 'mouth-btn px-1.5 py-1 rounded-lg bg-indigo-600/30 border border-indigo-500/50 text-indigo-200 text-[10px] font-bold text-center truncate';
  }

  if (mouthMaterial && mouthMaterial.map) {
    const off = getMouthOffsets(mouth);
    mouthMaterial.map.offset.y = off.y;
    mouthMaterial.map.offset.x = off.x;
  }
  if (autoResume && typeof resumeMySekaiPlayback === 'function') {
    resumeMySekaiPlayback();
  }
  syncUrlState();
}

window.addEventListener('mousemove', (e) => {
  mousePos.x = (e.clientX / window.innerWidth) * 2 - 1;
  mousePos.y = (e.clientY / window.innerHeight) * 2 - 1;
});
