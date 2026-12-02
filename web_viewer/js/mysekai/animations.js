// MySEKAI Chibi animation playback, timeline, presets & shareable URL
function syncUrlState() {
  if (typeof window === 'undefined' || !window.history || !window.history.replaceState) return;
  const params = new URLSearchParams(window.location.search);
  if (activeMySekaiCode) params.set('char', activeMySekaiCode);
  if (currentAnimNameMySekai) params.set('anim', currentAnimNameMySekai);
  if (currentMood) params.set('eye', currentMood);
  if (currentMouth) params.set('mouth', currentMouth);
  const newUrl = `${window.location.pathname}?${params.toString()}`;
  window.history.replaceState(null, '', newUrl);
}

function copyShareableUrl() {
  syncUrlState();
  const url = window.location.href;
  const btn = document.getElementById('btn-copy-link');
  const setCopied = () => {
    if (!btn) return;
    const orig = btn.dataset.origHtml || btn.innerHTML;
    btn.dataset.origHtml = orig;
    btn.innerHTML = '<span>Link Tersalin!</span>';
    setTimeout(() => { btn.innerHTML = orig; }, 1600);
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(url).then(setCopied).catch(() => {
      window.prompt('Salin link pose ini:', url);
    });
  } else {
    window.prompt('Salin link pose ini:', url);
  }
}

function updateTimelineUI() {
  const playBtn = document.getElementById('btn-timeline-playpause');
  const scrub = document.getElementById('slider-anim-scrub');
  const timeLabel = document.getElementById('label-anim-time');

  if (playBtn) {
    playBtn.textContent = isAnimPaused ? 'Play' : 'Pause';
    playBtn.className = isAnimPaused
      ? 'h-7 px-3 rounded-lg bg-emerald-600/30 border border-emerald-500/50 text-emerald-200 text-[11px] font-bold transition-colors flex items-center justify-center shrink-0'
      : 'h-7 px-3 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 text-[11px] font-bold transition-colors flex items-center justify-center shrink-0';
  }
  document.querySelectorAll('.speed-btn').forEach(btn => {
    const sp = parseFloat(btn.dataset.speed);
    const active = Math.abs(sp - animSpeed) < 0.01;
    btn.className = active
      ? 'speed-btn px-1.5 py-1 rounded-md text-[10px] font-mono bg-sky-600/30 text-sky-200 font-bold transition-colors'
      : 'speed-btn px-1.5 py-1 rounded-md text-[10px] font-mono text-slate-400 hover:text-white transition-colors';
  });

  if (currentActionMySekai && scrub && timeLabel) {
    const clip = currentActionMySekai.getClip();
    const dur = clip ? clip.duration : 0;
    const t = dur > 0 ? (currentActionMySekai.time % dur) : 0;
    scrub.value = dur > 0 ? String(Math.round((t / dur) * 1000)) : '0';
    timeLabel.textContent = `${t.toFixed(2)}s / ${dur.toFixed(2)}s`;
  }
}

function toggleAnimPause() {
  isAnimPaused = !isAnimPaused;
  if (currentActionMySekai) {
    currentActionMySekai.paused = isAnimPaused || !isBreathing;
  }
  updateTimelineUI();
}

function setAnimSpeed(val) {
  animSpeed = parseFloat(val) || 1.0;
  if (mixerMySekai) {
    mixerMySekai.timeScale = animSpeed;
  }
  updateTimelineUI();
}

function scrubAnimTimeline(val) {
  if (!mixerMySekai || !currentActionMySekai) return;
  const clip = currentActionMySekai.getClip();
  const dur = clip ? clip.duration : 0;
  if (dur <= 0) return;
  isAnimPaused = true;
  currentActionMySekai.paused = true;
  currentActionMySekai.time = (parseFloat(val) / 1000) * dur;
  mixerMySekai.update(0);
  updateTimelineUI();
}

function renderCharacterPresets() {
  const section = document.getElementById('section-preset-selector');
  const grid = document.getElementById('preset-buttons-grid');
  if (!section || !grid) return;

  const list = (typeof CHARACTER_PRESETS !== 'undefined' && CHARACTER_PRESETS[activeMySekaiCode]) || [];
  grid.innerHTML = '';
  if (!list.length) {
    section.classList.add('hidden');
    return;
  }

  section.classList.remove('hidden');
  list.forEach((preset, idx) => {
    const btn = document.createElement('button');
    btn.id = `btn-preset-${idx}`;
    btn.onclick = () => applyEmotePreset(idx);
    btn.className = 'preset-btn px-2 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-[10px] font-medium transition-colors';
    btn.textContent = preset.label;
    grid.appendChild(btn);
  });
}

function applyEmotePreset(presetIndex) {
  const list = (typeof CHARACTER_PRESETS !== 'undefined' && CHARACTER_PRESETS[activeMySekaiCode]) || [];
  const preset = list[presetIndex];
  if (!preset) return;
  const charData = characterExpressionCatalog[activeMySekaiCode] || characterExpressionCatalog['Ena_Shinonome'];
  const availEyes = (charData && charData.eyes) || {};
  const availMouths = (charData && charData.mouths) || {};

  if (preset.anim && availableAnimationsMySekai[preset.anim]) {
    playMySekaiAnim(preset.anim);
  }
  if (preset.mood && availEyes[preset.mood]) {
    setMood(preset.mood);
  }
  if (preset.mouth && availMouths[preset.mouth]) {
    setMouth(preset.mouth);
  }

  document.querySelectorAll('.preset-btn').forEach(btn => {
    btn.classList.remove('ring-1', 'ring-amber-400/70', 'bg-amber-500/20', 'text-amber-200');
  });
  const activeBtn = document.getElementById(`btn-preset-${presetIndex}`);
  if (activeBtn) {
    activeBtn.classList.add('ring-1', 'ring-amber-400/70', 'bg-amber-500/20', 'text-amber-200');
  }
  syncUrlState();
}

function toggleBreathing(enabled) {
  isBreathing = enabled;
  if (mixerMySekai && currentActionMySekai) {
    currentActionMySekai.paused = isAnimPaused || !enabled;
  }
  if (!enabled && modelMySekai) {
    modelMySekai.scale.set(1, 1, 1);
    modelMySekai.position.y = baseMySekaiPosY;
    modelMySekai.rotation.set(0, 0, 0);
  }
}

function playMySekaiAnim(name) {
  if (!mixerMySekai || !availableAnimationsMySekai[name]) {
    console.warn('[MySEKAI] Animation not available:', name);
    return;
  }
  const nextAction = availableAnimationsMySekai[name];
  if (nextAction === currentActionMySekai) return;

  if (currentActionMySekai) {
    currentActionMySekai.fadeOut(0.25);
  }
  nextAction.reset().fadeIn(0.25).play();
  nextAction.paused = isAnimPaused || !isBreathing;
  mixerMySekai.timeScale = animSpeed;
  currentActionMySekai = nextAction;
  currentAnimNameMySekai = name;

  updateAnimButtonsUI();
  updateTimelineUI();
  syncUrlState();
}

function updateAnimButtonsUI() {
  renderCharacterPresets();
  const animSection = document.getElementById('section-anim-selector');
  const animGrid = document.getElementById('anim-buttons-grid');
  const badgeCount = document.getElementById('badge-anim-count');
  if (!animGrid) return;

  const availNames = Object.keys(availableAnimationsMySekai);
  const hasAnims = !!(mixerMySekai && availNames.length > 0);

  if (animSection) {
    if (!hasAnims) {
      animSection.classList.add('hidden');
    } else {
      animSection.classList.remove('hidden');
    }
  }

  if (badgeCount) {
    badgeCount.textContent = hasAnims ? `${availNames.length} Variasi` : 'Statis';
  }

  animGrid.innerHTML = '';
  if (!hasAnims) return;

  const sortedNames = [...availNames].sort((a, b) => {
    const ia = ANIM_ORDER.indexOf(a);
    const ib = ANIM_ORDER.indexOf(b);
    if (ia !== -1 && ib !== -1) return ia - ib;
    if (ia !== -1) return (a === 'TPose') ? 1 : -1;
    if (ib !== -1) return (b === 'TPose') ? -1 : 1;
    return a.localeCompare(b);
  });

  sortedNames.forEach(animName => {
    const meta = ANIM_META[animName] || { label: animName, title: animName };
    const btn = document.createElement('button');
    btn.id = `btn-anim-${animName}`;
    btn.onclick = () => playMySekaiAnim(animName);
    btn.title = meta.title;
    btn.textContent = meta.label;
    if (animName === currentAnimNameMySekai) {
      btn.className = 'anim-btn px-2 py-1.5 rounded-lg bg-sky-600/30 border border-sky-500/50 text-sky-200 text-xs font-bold text-center truncate flex items-center justify-center gap-1.5 shadow-sm shadow-sky-500/20';
    } else {
      btn.className = 'anim-btn px-2 py-1.5 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-xs font-medium text-center truncate flex items-center justify-center gap-1.5';
    }
    animGrid.appendChild(btn);
  });
}
