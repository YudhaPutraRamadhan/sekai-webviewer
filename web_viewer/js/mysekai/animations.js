// MySEKAI Chibi animation playback & UI controls
function toggleBreathing(enabled) {
  isBreathing = enabled;
  if (mixerMySekai && currentActionMySekai) {
    currentActionMySekai.paused = !enabled;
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
  currentActionMySekai = nextAction;
  currentAnimNameMySekai = name;

  updateAnimButtonsUI();
}

function updateAnimButtonsUI() {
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
