// MySEKAI Chibi character catalog & unit filtering
async function ensureMySekaiCatalogLoaded() {
  if (!mysekaiCatalog) {
    try {
      const res = await fetch('mysekai_catalog.json');
      mysekaiCatalog = await res.json();
    } catch (e) {
      console.error('Failed to load mysekai catalog:', e);
    }
  }
}

const MYSEKAI_UNIT_LOGOS = {
  Leo_need: 'live2d/_icons/unit_ln.png',
  More_More_Jump: 'live2d/_icons/unit_mmj.png',
  Vivid_Bad_Squad: 'live2d/_icons/unit_vbs.png',
  Wonderlands_Showtime: 'live2d/_icons/unit_wxs.png',
  Nightcord_25ji: 'live2d/_icons/unit_25ji.png',
  Virtual_Singer: 'live2d/_icons/unit_vs.png',
};

const MYSEKAI_CHAR_ID_BY_SLUG = {
  ichika: 1, saki: 2, honami: 3, shiho: 4,
  minori: 5, haruka: 6, airi: 7, shizuku: 8,
  kohane: 9, an: 10, akito: 11, toya: 12, touya: 12,
  tsukasa: 13, emu: 14, nene: 15, rui: 16,
  kanade: 17, mafuyu: 18, ena: 19, mizuki: 20,
  miku: 21, rin: 22, len: 23, luka: 24, meiko: 25, kaito: 26,
};

function getMySekaiPortraitUrl(code) {
  const lower = (code || '').toLowerCase();
  for (const [slug, num] of Object.entries(MYSEKAI_CHAR_ID_BY_SLUG)) {
    if (new RegExp(`(^|_)${slug}(_|$)`).test(lower)) {
      return `live2d/_icons/chr_${String(num).padStart(2, '0')}.png`;
    }
  }
  return '';
}

function renderMySekaiUnits() {
  const container = document.getElementById('mysekai-unit-tabs');
  if (!container || !mysekaiCatalog) return;

  container.innerHTML = '';

  // 'All' tab
  const allBtn = document.createElement('button');
  const isAll = activeMySekaiUnit === 'All';
  allBtn.className = `px-2.5 py-1 rounded-lg text-[11px] font-bold whitespace-nowrap transition-all ${
    isAll ? 'bg-indigo-600 text-white shadow-sm' : 'bg-slate-800/80 text-slate-400 hover:text-white'
  }`;
  allBtn.innerText = 'All (31)';
  allBtn.onclick = () => {
    activeMySekaiUnit = 'All';
    renderMySekaiUnits();
    filterMySekaiList();
  };
  container.appendChild(allBtn);

  // Unit tabs
  Object.keys(unitStyles).forEach(unitKey => {
    const style = unitStyles[unitKey];
    const count = unitKey === 'Virtual_Singer'
      ? Object.values(mysekaiCatalog).flat().filter(i => i.is_vs).length
      : (mysekaiCatalog[unitKey] || []).length;
    const btn = document.createElement('button');
    const isActive = activeMySekaiUnit === unitKey;
    btn.className = `px-2.5 py-1 rounded-lg text-[11px] font-bold whitespace-nowrap transition-all flex items-center gap-1.5 ${
      isActive ? `${style.bg} ${style.border} border ${style.text} shadow-sm` : 'bg-slate-800/80 text-slate-400 hover:text-white'
    }`;
    const uLogo = MYSEKAI_UNIT_LOGOS[unitKey];
    btn.innerHTML = `${uLogo ? `<img src="${uLogo}" alt="" class="w-3.5 h-3.5 object-contain shrink-0" />` : ''}<span>${style.short} (${count})</span>`;
    btn.onclick = () => {
      activeMySekaiUnit = unitKey;
      renderMySekaiUnits();
      filterMySekaiList();
    };
    container.appendChild(btn);
  });
}

function resetMySekaiControlsToDefault() {
  isAnimPaused = true;
  currentMood = 'netral';
  currentMouth = 'diam';
  pendingUrlAnim = null;
}

function filterMySekaiList() {
  if (!mysekaiCatalog) return;
  const query = (document.getElementById('mysekai-search-input')?.value || '').toLowerCase().trim();
  const listContainer = document.getElementById('mysekai-char-list');
  if (!listContainer) return;

  listContainer.innerHTML = '';

  let items = [];
  if (activeMySekaiUnit === 'All') {
    Object.entries(mysekaiCatalog).forEach(([uKey, list]) => {
      list.forEach(item => items.push({ ...item, unitKey: uKey }));
    });
  } else if (activeMySekaiUnit === 'Virtual_Singer') {
    Object.entries(mysekaiCatalog).forEach(([uKey, list]) => {
      list.forEach(item => {
        if (item.is_vs) {
          items.push({ ...item, unitKey: uKey });
        }
      });
    });
  } else {
    const list = mysekaiCatalog[activeMySekaiUnit] || [];
    list.forEach(item => items.push({ ...item, unitKey: activeMySekaiUnit }));
  }

  if (query) {
    items = items.filter(i => i.name.toLowerCase().includes(query) || i.code.toLowerCase().includes(query));
  }

  if (items.length === 0) {
    listContainer.innerHTML = `<div class="p-4 text-center text-xs text-slate-500">Tidak ada model yang cocok.</div>`;
    return;
  }

  items.forEach(char => {
    const uStyle = unitStyles[char.unitKey] || { name: char.unitKey, color: '#888', border: 'border-slate-700', bg: 'bg-slate-800', text: 'text-slate-300' };
    const isSelected = activeMySekaiCode === char.code;

    const btn = document.createElement('button');
    btn.id = `btn-chibi-${char.code}`;
    btn.className = `chibi-btn w-full text-left p-2 rounded-xl border transition-all flex items-center gap-3 ${
      isSelected ? `${uStyle.bg} ${uStyle.border} shadow-md` : 'border-slate-800 bg-slate-900/40 hover:bg-slate-800/50'
    }`;
    btn.onclick = () => {
      activeMySekaiCode = char.code;
      resetMySekaiControlsToDefault();
      loadMySekaiModel(char.file, char.name);
      filterMySekaiList();
    };

    const portraitUrl = getMySekaiPortraitUrl(char.code);
    const uLogo = MYSEKAI_UNIT_LOGOS[char.unitKey];
    const avatarHtml = portraitUrl
      ? `<div class="w-10 h-10 rounded-full overflow-hidden ring-2 ${isSelected ? 'ring-white/70' : 'ring-slate-700'} bg-slate-950 shrink-0">
           <img src="${portraitUrl}" alt="${char.name}" class="w-full h-full object-cover object-top scale-110" />
         </div>`
      : `<div class="w-10 h-10 rounded-full ${uStyle.bg} flex items-center justify-center font-bold text-sm shrink-0">${char.icon || '⭐'}</div>`;

    btn.innerHTML = `
      ${avatarHtml}
      <div class="min-w-0 flex-1">
        <div class="text-xs font-bold text-white truncate">${char.name}</div>
        <div class="text-[10px] ${uStyle.text} flex items-center justify-between gap-1 mt-0.5">
          <span class="flex items-center gap-1 truncate">
            ${uLogo ? `<img src="${uLogo}" alt="" class="w-3.5 h-3.5 object-contain shrink-0" />` : ''}
            <span>${uStyle.short || char.unitKey}</span>
          </span>
          <span class="text-slate-500 font-mono text-[9px] shrink-0">${(char.vertices || 0).toLocaleString()} v</span>
        </div>
      </div>
    `;
    listContainer.appendChild(btn);
  });
}

function openMySekaiUnit(unitKey) {
  activeMySekaiUnit = unitKey;
  switchSection('mysekai');
  ensureMySekaiCatalogLoaded().then(() => {
    renderMySekaiUnits();
    filterMySekaiList();
    const list = mysekaiCatalog[unitKey];
    if (list && list.length > 0) {
      activeMySekaiCode = list[0].code;
      resetMySekaiControlsToDefault();
      loadMySekaiModel(list[0].file, list[0].name);
    }
  });
}
