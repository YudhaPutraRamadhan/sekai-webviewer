// Mini Music / BGM Player (1 main/original version per song)
let musicCatalog = [];
let currentTrackIndex = 0;
let isMusicPlaying = false;

function formatMusicTime(sec) {
  if (!isFinite(sec) || sec < 0) return '0:00';
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${m}:${s < 10 ? '0' : ''}${s}`;
}

async function initMusicPlayer() {
  const audio = document.getElementById('bgm-audio');
  if (!audio) return;
  audio.volume = 0.5;

  audio.addEventListener('timeupdate', () => {
    const scrub = document.getElementById('music-scrub');
    const timeLbl = document.getElementById('music-time');
    const dur = audio.duration || 0;
    const cur = audio.currentTime || 0;
    if (scrub && dur > 0) scrub.value = String(Math.round((cur / dur) * 1000));
    if (timeLbl) timeLbl.textContent = `${formatMusicTime(cur)} / ${formatMusicTime(dur)}`;
  });

  audio.addEventListener('ended', () => {
    nextMusicTrack();
  });

  audio.addEventListener('play', () => {
    isMusicPlaying = true;
    updateMusicUIState();
  });

  audio.addEventListener('pause', () => {
    isMusicPlaying = false;
    updateMusicUIState();
  });

  try {
    const res = await fetch('music_catalog.json?v=1');
    if (!res.ok) return;
    const data = await res.json();
    musicCatalog = data.tracks || [];
    renderMusicTrackList();
    if (musicCatalog.length > 0) {
      selectMusicTrack(0, false);
    }
  } catch (e) {
    console.warn('[BGM] music_catalog.json not loaded:', e);
  }
}

function toggleMusicPlayer() {
  const panel = document.getElementById('panel-music-player');
  if (!panel) return;
  panel.classList.toggle('hidden');
}

function updateMusicUIState() {
  const playBtn = document.getElementById('btn-music-playpause');
  const navBtn = document.getElementById('btn-music-toggle');
  const navLbl = document.getElementById('btn-music-label');
  const track = musicCatalog[currentTrackIndex];

  if (playBtn) {
    playBtn.textContent = isMusicPlaying ? 'Pause' : 'Play';
    playBtn.className = isMusicPlaying
      ? 'px-3 py-1 rounded-lg bg-pink-600/30 border border-pink-500/50 text-pink-200 text-[11px] font-bold transition-colors'
      : 'px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 text-[11px] font-bold transition-colors';
  }
  if (navBtn && navLbl) {
    if (isMusicPlaying && track) {
      navLbl.textContent = track.title.length > 14 ? `${track.title.slice(0, 14)}…` : track.title;
      navBtn.classList.add('border-pink-500/50', 'text-pink-200');
    } else {
      navLbl.textContent = 'BGM';
      navBtn.classList.remove('border-pink-500/50', 'text-pink-200');
    }
  }
}

function renderMusicTrackList() {
  const listEl = document.getElementById('music-track-list');
  const countEl = document.getElementById('music-track-count');
  if (!listEl) return;
  if (countEl) countEl.textContent = `${musicCatalog.length} Lagu`;

  listEl.innerHTML = '';
  if (musicCatalog.length === 0) {
    listEl.innerHTML = '<div class="py-4 text-center text-[11px] text-slate-500">Belum ada lagu diekstrak.</div>';
    return;
  }

  musicCatalog.forEach((tr, idx) => {
    const btn = document.createElement('button');
    const active = idx === currentTrackIndex;
    btn.className = `w-full text-left p-2 rounded-xl border transition-all flex items-center gap-2.5 ${
      active
        ? 'bg-pink-600/15 border-pink-500/50 text-white'
        : 'bg-slate-900/40 border-slate-800/80 hover:bg-slate-800/60 text-slate-300'
    }`;
    btn.onclick = () => selectMusicTrack(idx, true);
    btn.innerHTML = `
      <img src="${tr.jacket || ''}" class="w-8 h-8 rounded-lg object-cover bg-slate-800 shrink-0" onerror="this.style.visibility='hidden'">
      <div class="min-w-0 flex-1">
        <div class="text-[11px] font-bold truncate">${tr.title}</div>
        <div class="text-[9px] text-slate-400 truncate">${tr.composer || '-'}</div>
      </div>
    `;
    listEl.appendChild(btn);
  });
}

function selectMusicTrack(idx, autoPlay = true) {
  if (!musicCatalog[idx]) return;
  currentTrackIndex = idx;
  const tr = musicCatalog[idx];
  const audio = document.getElementById('bgm-audio');
  const titleEl = document.getElementById('music-now-title');
  const compEl = document.getElementById('music-now-composer');
  const jacketEl = document.getElementById('music-now-jacket');
  const scrub = document.getElementById('music-scrub');
  const timeLbl = document.getElementById('music-time');

  if (titleEl) titleEl.textContent = tr.title;
  if (compEl) compEl.textContent = tr.composer || '-';
  if (jacketEl) {
    jacketEl.src = tr.jacket || '';
    jacketEl.style.visibility = tr.jacket ? 'visible' : 'hidden';
  }
  if (scrub) scrub.value = '0';
  if (timeLbl) timeLbl.textContent = '0:00 / 0:00';

  if (audio) {
    audio.src = tr.audio;
    if (autoPlay) {
      audio.play().catch(err => console.warn('[BGM] Play blocked:', err));
    }
  }
  renderMusicTrackList();
  updateMusicUIState();
}

function toggleMusicPlayPause() {
  const audio = document.getElementById('bgm-audio');
  if (!audio || musicCatalog.length === 0) return;
  if (!audio.src) {
    selectMusicTrack(currentTrackIndex, true);
    return;
  }
  if (audio.paused) {
    audio.play().catch(err => console.warn('[BGM] Play blocked:', err));
  } else {
    audio.pause();
  }
}

function prevMusicTrack() {
  if (musicCatalog.length === 0) return;
  const idx = (currentTrackIndex - 1 + musicCatalog.length) % musicCatalog.length;
  selectMusicTrack(idx, true);
}

function nextMusicTrack() {
  if (musicCatalog.length === 0) return;
  const idx = (currentTrackIndex + 1) % musicCatalog.length;
  selectMusicTrack(idx, true);
}

function setMusicVolume(val) {
  const audio = document.getElementById('bgm-audio');
  if (audio) audio.volume = Math.max(0, Math.min(1, parseFloat(val) || 0));
}

function scrubMusic(val) {
  const audio = document.getElementById('bgm-audio');
  if (!audio || !audio.duration) return;
  audio.currentTime = (parseFloat(val) / 1000) * audio.duration;
}
