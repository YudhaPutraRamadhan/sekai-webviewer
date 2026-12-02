// Top-level section navigation & viewport UI toggles
function switchSection(sec) {
  currentSection = sec;

  // Update Navigation Tab Highlights
  ['home', 'mysekai', 'live3d', 'cards', 'stamps'].forEach(tab => {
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

  // Handle Resize / Init when switching to 3D sections
  if (sec === 'mysekai') {
    if (!rendererMySekai) initMySekaiThree();
    else onWindowResizeMySekai();
  } else if (sec === 'live3d') {
    if (!rendererLive3D) initLive3DThree();
    else onWindowResizeLive3D();
  } else if (sec === 'cards') {
    ensureCatalogLoaded().then(() => renderCardsSection());
  } else if (sec === 'stamps') {
    ensureCatalogLoaded().then(() => renderStampsSection());
  }
}

function toggleSidebars() {
  sidebarsVisible = !sidebarsVisible;
  const l = document.getElementById('panel-mysekai-left');
  const r = document.getElementById('panel-mysekai-right');
  if (l && r) {
    if (sidebarsVisible) {
      l.classList.remove('-translate-x-[120%]');
      r.classList.remove('translate-x-[120%]');
    } else {
      l.classList.add('-translate-x-[120%]');
      r.classList.add('translate-x-[120%]');
    }
  }
}

function toggleFullscreen() {
  if (!document.fullscreenElement) document.documentElement.requestFullscreen();
  else document.exitFullscreen();
}
