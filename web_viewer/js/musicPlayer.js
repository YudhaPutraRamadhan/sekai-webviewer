// Music Library Section & Floating Horizontal Now-Playing Pop-up
let musicCatalog = [];
let currentTrackIndex = -1;
let isMusicPlaying = false;
let isMusicShuffle = false;
let isMusicRepeat = false;
let isScrubbingMusic = false;
let activeMusicUnit = 'All';
let activeMusicSort = 'id_asc';
let musicTitleMode = 'jp';

const MUSIC_UNIT_LABELS = {
  All: 'Semua Unit',
  Leo_need: 'Leo/need',
  More_More_Jump: 'MORE MORE JUMP!',
  Vivid_Bad_Squad: 'Vivid BAD SQUAD',
  Wonderlands_Showtime: 'Wonderlands x Showtime',
  Nightcord_25ji: '25-ji, Nightcord de.',
  Virtual_Singer: 'VIRTUAL SINGER',
};

function formatMusicTime(sec) {
  if (!isFinite(sec) || sec < 0) return '0:00';
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${m}:${s < 10 ? '0' : ''}${s}`;
}

function formatReleaseDate(ts) {
  if (!ts) return '';
  const d = new Date(ts);
  if (isNaN(d.getTime())) return '';
  return d.toISOString().slice(0, 10);
}

async function initMusicPlayer() {
  const audio = document.getElementById('bgm-audio');
  if (!audio) return;
  audio.volume = 0.5;

  audio.addEventListener('timeupdate', () => {
    if (isScrubbingMusic) return;
    const scrub = document.getElementById('music-scrub');
    const curLbl = document.getElementById('music-time-cur');
    const durLbl = document.getElementById('music-time-dur');
    const dur = audio.duration || 0;
    const cur = audio.currentTime || 0;
    if (scrub && dur > 0) scrub.value = String(Math.round((cur / dur) * 1000));
    if (curLbl) curLbl.textContent = formatMusicTime(cur);
    if (durLbl) durLbl.textContent = formatMusicTime(dur);
  });

  audio.addEventListener('loadedmetadata', () => {
    const durLbl = document.getElementById('music-time-dur');
    if (durLbl) durLbl.textContent = formatMusicTime(audio.duration || 0);
  });

  audio.addEventListener('ended', () => {
    if (isMusicRepeat) {
      audio.currentTime = 0;
      audio.play().catch(() => {});
    } else {
      nextMusicTrack();
    }
  });

  audio.addEventListener('play', () => {
    isMusicPlaying = true;
    showMusicPopup();
    updateMusicUIState();
  });

  audio.addEventListener('pause', () => {
    isMusicPlaying = false;
    updateMusicUIState();
  });

  try {
    const res = await fetch('music_catalog.json?v=5');
    if (!res.ok) return;
    const data = await res.json();
    musicCatalog = data.tracks || [];
    if (typeof currentSection === 'undefined' || currentSection === 'music') {
      renderMusicSection();
    }
  } catch (e) {
    console.warn('[BGM] music_catalog.json not loaded:', e);
  }
}

function setMusicUnitFilter(unitKey) {
  activeMusicUnit = unitKey || 'All';
  renderMusicSection();
}

function setMusicSort(sortKey) {
  activeMusicSort = sortKey || 'id_asc';
  filterMusicLibrary();
}

function getMusicDisplayTitle(tr) {
  if (!tr) return '';
  if (musicTitleMode === 'romaji') return tr.titleRomaji || tr.title;
  return tr.title;
}

function setMusicTitleMode(mode) {
  musicTitleMode = mode === 'romaji' ? 'romaji' : 'jp';
  const btnJp = document.getElementById('btn-music-lang-jp');
  const btnRom = document.getElementById('btn-music-lang-romaji');
  const activeCls = 'px-2.5 py-1.5 rounded-lg bg-pink-600 text-white transition-colors';
  const idleCls = 'px-2.5 py-1.5 rounded-lg text-slate-400 hover:text-white transition-colors';
  if (btnJp) btnJp.className = musicTitleMode === 'jp' ? activeCls : idleCls;
  if (btnRom) btnRom.className = musicTitleMode === 'romaji' ? activeCls : idleCls;
  if (currentTrackIndex >= 0 && musicCatalog[currentTrackIndex]) {
    const titleEl = document.getElementById('music-now-title');
    if (titleEl) titleEl.textContent = getMusicDisplayTitle(musicCatalog[currentTrackIndex]);
  }
  filterMusicLibrary();
}

function renderMusicUnitTabs() {
  const tabsEl = document.getElementById('music-unit-tabs');
  if (!tabsEl) return;
  tabsEl.innerHTML = '';

  Object.entries(MUSIC_UNIT_LABELS).forEach(([uKey, label]) => {
    const btn = document.createElement('button');
    const active = activeMusicUnit === uKey;
    const cnt = uKey === 'All'
      ? musicCatalog.length
      : musicCatalog.filter(t => t.unit === uKey).length;
    btn.className = `px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
      active ? 'bg-pink-600 text-white shadow-md' : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700'
    }`;
    btn.textContent = `${label} (${cnt})`;
    btn.onclick = () => setMusicUnitFilter(uKey);
    tabsEl.appendChild(btn);
  });
}

function showMusicPopup() {
  const popup = document.getElementById('music-popup');
  if (popup && currentTrackIndex >= 0) {
    popup.classList.remove('hidden');
  }
}

function closeMusicPopup() {
  const audio = document.getElementById('bgm-audio');
  const popup = document.getElementById('music-popup');
  if (audio) {
    audio.pause();
    audio.currentTime = 0;
  }
  if (popup) popup.classList.add('hidden');
  isMusicPlaying = false;
  updateMusicUIState();
}

function updateMusicUIState() {
  const popup = document.getElementById('music-popup');
  const playIcon = document.getElementById('icon-music-playpause');
  const shufBtn = document.getElementById('btn-music-shuffle');
  const repBtn = document.getElementById('btn-music-repeat');

  if (popup) {
    popup.classList.toggle('is-playing', isMusicPlaying);
  }
  if (playIcon) {
    playIcon.innerHTML = isMusicPlaying
      ? '<rect x="6" y="5" width="4" height="14" rx="1" fill="currentColor"/><rect x="14" y="5" width="4" height="14" rx="1" fill="currentColor"/>'
      : '<polygon points="7,5 19,12 7,19" fill="currentColor"/>';
  }
  if (shufBtn) {
    shufBtn.className = isMusicShuffle
      ? 'p-1.5 rounded-lg text-pink-400 bg-pink-500/15 transition-colors'
      : 'p-1.5 rounded-lg text-slate-400 hover:text-white transition-colors';
  }
  if (repBtn) {
    repBtn.className = isMusicRepeat
      ? 'p-1.5 rounded-lg text-pink-400 bg-pink-500/15 transition-colors'
      : 'p-1.5 rounded-lg text-slate-400 hover:text-white transition-colors';
  }
}

function renderMusicSection(filterKeyword = '') {
  renderMusicUnitTabs();
  const grid = document.getElementById('music-library-grid');
  const countEl = document.getElementById('music-library-count');
  if (!grid) return;

  const q = (filterKeyword || document.getElementById('music-search-input')?.value || '').toLowerCase().trim();
  let filtered = musicCatalog.map((tr, idx) => ({ ...tr, idx }));

  if (activeMusicUnit !== 'All') {
    filtered = filtered.filter(tr => tr.unit === activeMusicUnit);
  }
  if (q) {
    filtered = filtered.filter(tr => `${tr.title} ${tr.titleRomaji || ''} ${tr.pronunciation || ''} ${tr.composer || ''}`.toLowerCase().includes(q));
  }

  if (activeMusicSort === 'newest') {
    filtered.sort((a, b) => (b.publishedAt || 0) - (a.publishedAt || 0) || b.id - a.id);
  } else if (activeMusicSort === 'oldest') {
    filtered.sort((a, b) => (a.publishedAt || 0) - (b.publishedAt || 0) || a.id - b.id);
  } else {
    filtered.sort((a, b) => a.id - b.id);
  }

  if (countEl) countEl.textContent = `${filtered.length} Lagu`;
  grid.innerHTML = '';

  if (filtered.length === 0) {
    grid.innerHTML = '<div class="col-span-full py-12 text-center text-xs text-slate-500">Tidak ada lagu yang cocok.</div>';
    return;
  }

  filtered.forEach(tr => {
    const active = tr.idx === currentTrackIndex;
    const relDate = formatReleaseDate(tr.publishedAt);
    const unitName = MUSIC_UNIT_LABELS[tr.unit] || tr.unit || '';
    const displayTitle = getMusicDisplayTitle(tr);
    const card = document.createElement('button');
    card.className = `text-left p-3 rounded-2xl border transition-all flex items-center gap-3.5 ${
      active
        ? 'bg-pink-600/15 border-pink-500/50 text-white shadow-lg shadow-pink-500/10'
        : 'bg-slate-900/70 border-slate-800 hover:border-slate-700 hover:bg-slate-800/70 text-slate-200'
    }`;
    card.onclick = () => selectMusicTrack(tr.idx, true);
    card.innerHTML = `
      <img src="${tr.jacket || ''}" loading="lazy" class="w-14 h-14 rounded-xl object-cover bg-slate-800 shrink-0" onerror="this.style.visibility='hidden'">
      <div class="min-w-0 flex-1">
        <div class="text-xs font-bold truncate" title="${tr.title}">${displayTitle}</div>
        <div class="text-[11px] text-slate-400 truncate mt-0.5">${tr.composer || '-'}</div>
        <div class="flex items-center justify-between gap-2 mt-1 text-[9px] font-mono">
          <span class="${active ? 'text-pink-300' : 'text-slate-500'} truncate">${active && isMusicPlaying ? 'SEDANG DIPUTAR' : unitName}</span>
          ${relDate ? `<span class="text-slate-500 shrink-0">${relDate}</span>` : ''}
        </div>
      </div>
    `;
    grid.appendChild(card);
  });
}

function filterMusicLibrary() {
  const q = document.getElementById('music-search-input')?.value || '';
  renderMusicSection(q);
}

function selectMusicTrack(idx, autoPlay = true) {
  if (!musicCatalog[idx]) return;
  currentTrackIndex = idx;
  const tr = musicCatalog[idx];
  const audio = document.getElementById('bgm-audio');
  const titleEl = document.getElementById('music-now-title');
  const compEl = document.getElementById('music-now-composer');
  const jacketEl = document.getElementById('music-now-jacket');
  const compactJacket = document.getElementById('music-compact-jacket');
  const scrub = document.getElementById('music-scrub');
  const curLbl = document.getElementById('music-time-cur');
  const durLbl = document.getElementById('music-time-dur');

  if (titleEl) titleEl.textContent = getMusicDisplayTitle(tr);
  if (compEl) compEl.textContent = tr.composer || '-';
  if (jacketEl) {
    jacketEl.src = tr.jacket || '';
    jacketEl.style.visibility = tr.jacket ? 'visible' : 'hidden';
  }
  if (compactJacket) {
    compactJacket.src = tr.jacket || '';
    compactJacket.style.visibility = tr.jacket ? 'visible' : 'hidden';
  }
  if (scrub) scrub.value = '0';
  if (curLbl) curLbl.textContent = '0:00';
  if (durLbl) durLbl.textContent = '0:00';

  if (audio) {
    audio.src = tr.audio;
    if (autoPlay) {
      showMusicPopup();
      audio.play().catch(err => console.warn('[BGM] Play blocked:', err));
    }
  }
  filterMusicLibrary();
  updateMusicUIState();
}

function toggleMusicPlayPause() {
  const audio = document.getElementById('bgm-audio');
  if (!audio || musicCatalog.length === 0) return;
  if (currentTrackIndex < 0) {
    selectMusicTrack(0, true);
    return;
  }
  if (audio.paused) {
    audio.play().catch(err => console.warn('[BGM] Play blocked:', err));
  } else {
    audio.pause();
  }
}

function toggleMusicShuffle() {
  isMusicShuffle = !isMusicShuffle;
  updateMusicUIState();
}

function toggleMusicRepeat() {
  isMusicRepeat = !isMusicRepeat;
  updateMusicUIState();
}

function prevMusicTrack() {
  if (musicCatalog.length === 0) return;
  const base = currentTrackIndex < 0 ? 0 : currentTrackIndex;
  const idx = (base - 1 + musicCatalog.length) % musicCatalog.length;
  selectMusicTrack(idx, true);
}

function nextMusicTrack() {
  if (musicCatalog.length === 0) return;
  let idx;
  if (isMusicShuffle && musicCatalog.length > 1) {
    do {
      idx = Math.floor(Math.random() * musicCatalog.length);
    } while (idx === currentTrackIndex);
  } else {
    const base = currentTrackIndex < 0 ? -1 : currentTrackIndex;
    idx = (base + 1) % musicCatalog.length;
  }
  selectMusicTrack(idx, true);
}

function setMusicVolume(val) {
  const audio = document.getElementById('bgm-audio');
  if (audio) audio.volume = Math.max(0, Math.min(1, parseFloat(val) || 0));
}

function startMusicScrub() {
  isScrubbingMusic = true;
}

function previewMusicScrub(val) {
  const audio = document.getElementById('bgm-audio');
  const curLbl = document.getElementById('music-time-cur');
  if (!audio || !audio.duration) return;
  const t = (parseFloat(val) / 1000) * audio.duration;
  if (curLbl) curLbl.textContent = formatMusicTime(t);
}

function commitMusicScrub(val) {
  const audio = document.getElementById('bgm-audio');
  isScrubbingMusic = false;
  if (!audio || !audio.duration) return;
  audio.currentTime = (parseFloat(val) / 1000) * audio.duration;
}
