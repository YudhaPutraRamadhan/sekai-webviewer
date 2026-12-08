// Top-level section navigation & viewport UI toggles
function switchSection(sec) {
  currentSection = sec;

  // Update Navigation Tab Highlights
  ['home', 'mysekai', 'live2d', 'live3d', 'cards', 'stamps', 'music'].forEach(tab => {
    const btn = document.getElementById(`nav-btn-${tab}`);
    const view = document.getElementById(`section-${tab}`);
    if (!btn || !view) return;

    if (tab === sec) {
      btn.className = 'nav-tab px-3.5 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all bg-indigo-600 text-white shadow-md';
      view.classList.remove('hidden');
    } else {
      btn.className = 'nav-tab px-3.5 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all text-slate-400 hover:text-white';
      view.classList.add('hidden');
    }
  });

  if (sec !== 'live2d' && typeof pauseLive2DLoop === 'function') {
    pauseLive2DLoop();
  }

  // Handle Resize / Init when switching to sections
  if (sec === 'mysekai') {
    if (!rendererMySekai) initMySekaiThree();
    else onWindowResizeMySekai();
  } else if (sec === 'live2d') {
    if (typeof initLive2DViewer === 'function') initLive2DViewer();
  } else if (sec === 'live3d') {
    if (!rendererLive3D) initLive3DThree();
    else onWindowResizeLive3D();
  } else if (sec === 'cards') {
    ensureCatalogLoaded().then(() => renderCardsSection());
  } else if (sec === 'stamps') {
    ensureCatalogLoaded().then(() => renderStampsSection());
  } else if (sec === 'music') {
    if (typeof renderMusicSection === 'function') renderMusicSection();
  }
}

function toggleSidebars() {
  sidebarsVisible = !sidebarsVisible;
  const l = document.getElementById('panel-mysekai-left');
  const r = document.getElementById('panel-mysekai-right');
  const t = document.getElementById('panel-mysekai-timeline');
  if (l && r) {
    if (sidebarsVisible) {
      l.classList.remove('-translate-x-[120%]');
      r.classList.remove('translate-x-[120%]');
      if (t) t.classList.remove('translate-y-[150%]', 'opacity-0', 'pointer-events-none');
    } else {
      l.classList.add('-translate-x-[120%]');
      r.classList.add('translate-x-[120%]');
      if (t) t.classList.add('translate-y-[150%]', 'opacity-0', 'pointer-events-none');
    }
  }
}

function toggleFullscreen() {
  if (!document.fullscreenElement) document.documentElement.requestFullscreen();
  else document.exitFullscreen();
}
