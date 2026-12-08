// Cards Gallery, Stamps & Lightbox
// ==========================================
// 2D CATALOG: CARDS & STAMPS GALLERY
// ==========================================
let activeCardRarity = 'all';
let activeCardAttr = 'all';
let activeStampUnit = null;
let lightboxCardPair = null;

const STAMP_UNIT_LABELS = {
  All: 'Semua Unit',
  Leo_need: 'Leo/need',
  More_More_Jump: 'MORE MORE JUMP!',
  Vivid_Bad_Squad: 'Vivid BAD SQUAD',
  Wonderlands_Showtime: 'Wonderlands x Showtime',
  Nightcord_25ji: '25-ji, Nightcord de.',
  Virtual_Singer: 'VIRTUAL SINGER',
  Other: 'Other / Group',
};

const RARITY_LABELS = {
  rarity_1: '1★',
  rarity_2: '2★',
  rarity_3: '3★',
  rarity_4: '4★',
  rarity_birthday: 'BD',
};

const ATTR_COLORS = {
  cute: 'bg-pink-500/20 text-pink-300 border-pink-500/40',
  cool: 'bg-sky-500/20 text-sky-300 border-sky-500/40',
  pure: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40',
  happy: 'bg-amber-500/20 text-amber-300 border-amber-500/40',
  mysterious: 'bg-purple-500/20 text-purple-300 border-purple-500/40',
};

async function ensureCatalogLoaded() {
  if (!catalog) {
    try {
      const res = await fetch('cards_catalog.json?v=3');
      catalog = await res.json();
    } catch (e) {
      console.error('Failed to load cards catalog:', e);
    }
  }
}

function openCardsUnit(unit) {
  activeUnit = unit;
  activeChar = null;
  switchSection('cards');
}

function setCardRarityFilter(val) {
  activeCardRarity = val || 'all';
  filterCards();
}

function setCardAttrFilter(val) {
  activeCardAttr = val || 'all';
  filterCards();
}

function renderCardsSection() {
  if (!catalog || !catalog.units) return;

  // 1. Render Unit Tabs
  const unitTabs = document.getElementById('cards-unit-tabs');
  unitTabs.innerHTML = '';

  const unitList = Object.keys(catalog.units);
  if (activeUnit && !unitList.includes(activeUnit)) activeUnit = null;

  unitList.forEach(unit => {
    const btn = document.createElement('button');
    const isActive = unit === activeUnit;
    btn.className = `px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all ${
      isActive ? 'bg-indigo-600 text-white shadow-md' : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700'
    }`;
    btn.innerText = unit.replace(/_/g, ' ');
    btn.onclick = () => {
      activeUnit = unit;
      activeChar = null;
      renderCardsSection();
    };
    unitTabs.appendChild(btn);
  });

  // 2. Render Character Pills
  const charPills = document.getElementById('cards-character-pills');
  charPills.innerHTML = '';

  const chars = activeUnit ? Object.keys(catalog.units[activeUnit] || {}) : [];
  if (activeChar && !chars.includes(activeChar)) activeChar = null;

  chars.forEach(char => {
    const btn = document.createElement('button');
    const isActive = char === activeChar;
    btn.className = `px-3 py-1 rounded-full text-xs font-semibold transition-all ${
      isActive ? 'bg-pink-600 text-white shadow-sm' : 'bg-slate-800/60 text-slate-400 hover:text-slate-200'
    }`;
    btn.innerText = char.replace(/_/g, ' ');
    btn.onclick = () => {
      activeChar = char;
      renderCardsSection();
    };
    charPills.appendChild(btn);
  });

  // 3. Render Cards Grid
  filterCards();
}

function renderCardsGrid(filterKeyword = '') {
  const grid = document.getElementById('cards-grid');
  const countBadge = document.getElementById('cards-filtered-count');
  grid.innerHTML = '';

  if (!activeUnit || !activeChar) {
    if (countBadge) countBadge.textContent = '0 kartu';
    grid.innerHTML = '<div class="col-span-full py-12 text-center text-xs text-slate-400">Pilih Unit dan Karakter di atas untuk menampilkan koleksi kartu.</div>';
    return;
  }

  const charData = catalog.units[activeUnit]?.[activeChar];
  if (!charData || !charData.cards) {
    if (countBadge) countBadge.textContent = '0 kartu';
    return;
  }

  const q = filterKeyword.toLowerCase().trim();
  const metaMap = charData.meta || {};
  const filtered = charData.cards.filter(filename => {
    const m = filename.match(/^card_(\d+)_card_/);
    const noStr = m ? m[1] : '';
    const meta = metaMap[noStr] || {};

    if (activeCardRarity !== 'all' && meta.rarity !== activeCardRarity) return false;
    if (activeCardAttr !== 'all' && meta.attr !== activeCardAttr) return false;
    if (q) {
      const hay = `${filename} ${meta.prefix || ''}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  if (countBadge) countBadge.textContent = `${filtered.length} kartu`;

  if (filtered.length === 0) {
    grid.innerHTML = '<div class="col-span-full py-12 text-center text-xs text-slate-500">Tidak ada kartu yang cocok dengan filter.</div>';
    return;
  }

  filtered.forEach(filename => {
    const item = document.createElement('div');
    item.className = 'group relative rounded-2xl overflow-hidden glass-panel-subtle border border-slate-800 hover:border-indigo-500/50 transition-all hover:-translate-y-1 cursor-pointer';

    const imgPath = `${charData.dir}/${filename}`;
    const isTrained = filename.includes('after_training');
    const m = filename.match(/^card_(\d+)_card_/);
    const noStr = m ? m[1] : '';
    const meta = metaMap[noStr] || {};
    const rarityLbl = RARITY_LABELS[meta.rarity] || '';
    const attrCls = ATTR_COLORS[meta.attr] || 'bg-slate-800/80 text-slate-300 border-slate-700';
    const cardTitle = meta.prefix ? `${meta.prefix} (${filename.replace('.png', '')})` : filename.replace('.png', '');

    item.innerHTML = `
      <div class="aspect-[16/10] overflow-hidden bg-slate-900/80 relative">
        <img src="${imgPath}" loading="lazy" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300">
        ${rarityLbl ? `<span class="absolute top-2 left-2 text-[9px] font-bold px-1.5 py-0.5 rounded bg-slate-950/85 text-amber-300 border border-amber-500/30">${rarityLbl}</span>` : ''}
        <span class="absolute top-2 right-2 text-[9px] font-bold px-2 py-0.5 rounded-full ${isTrained ? 'bg-pink-600/90 text-white' : 'bg-slate-800/90 text-slate-300'}">
          ${isTrained ? 'Trained' : 'Normal'}
        </span>
      </div>
      <div class="p-2.5">
        <div class="text-[11px] font-bold text-slate-200 truncate" title="${cardTitle}">${meta.prefix || filename.replace('.png', '')}</div>
        <div class="text-[10px] text-slate-400 flex items-center justify-between mt-1">
          ${meta.attr ? `<span class="px-1.5 py-0.2 rounded border text-[9px] capitalize ${attrCls}">${meta.attr}</span>` : '<span>Master 2K</span>'}
          <span class="text-indigo-400 font-semibold group-hover:underline">View Full</span>
        </div>
      </div>
    `;

    item.onclick = () => openLightbox(imgPath, cardTitle, {
      dir: charData.dir,
      cards: charData.cards,
      filename,
      prefix: meta.prefix || '',
    });
    grid.appendChild(item);
  });
}

function filterCards() {
  const q = document.getElementById('cards-search-input')?.value || '';
  renderCardsGrid(q);
}

// ==========================================
// STAMPS SECTION (952 STAMPS)
// ==========================================
function renderStampUnitTabs() {
  const tabsEl = document.getElementById('stamps-unit-tabs');
  if (!tabsEl || !catalog || !catalog.stamps) return;
  tabsEl.innerHTML = '';

  const stampList = catalog.stamps.stamps || [];
  const metaMap = catalog.stamps.meta || {};

  Object.entries(STAMP_UNIT_LABELS).forEach(([uKey, label]) => {
    const cnt = uKey === 'All'
      ? stampList.length
      : stampList.filter(fn => (metaMap[fn]?.unit || 'Other') === uKey).length;
    const btn = document.createElement('button');
    const isActive = activeStampUnit === uKey;
    btn.className = `px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
      isActive ? 'bg-sky-600 text-white shadow-md' : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700'
    }`;
    btn.textContent = `${label} (${cnt})`;
    btn.onclick = () => {
      activeStampUnit = uKey;
      renderStampsSection();
    };
    tabsEl.appendChild(btn);
  });
}

function renderStampsSection(filterKeyword = '') {
  if (!catalog || !catalog.stamps || !catalog.stamps.stamps) return;

  renderStampUnitTabs();
  const grid = document.getElementById('stamps-grid');
  const countBadge = document.getElementById('stamps-filtered-count');
  grid.innerHTML = '';

  const q = (filterKeyword || document.getElementById('stamps-search-input')?.value || '').toLowerCase().trim();
  if (!activeStampUnit && !q) {
    if (countBadge) countBadge.textContent = '0 stamp';
    grid.innerHTML = '<div class="col-span-full py-12 text-center text-xs text-slate-400">Pilih Unit di atas (atau cari nama/nomor stamp) untuk menampilkan stiker.</div>';
    return;
  }

  const stampList = catalog.stamps.stamps;
  const metaMap = catalog.stamps.meta || {};
  const filtered = stampList.filter(stName => {
    const stMeta = metaMap[stName] || {};
    if (activeStampUnit && activeStampUnit !== 'All' && (stMeta.unit || 'Other') !== activeStampUnit) {
      return false;
    }
    if (q) {
      const hay = `${stName} ${stMeta.name || ''}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  if (countBadge) countBadge.textContent = `${filtered.length} stamp`;

  if (filtered.length === 0) {
    grid.innerHTML = '<div class="col-span-full py-12 text-center text-xs text-slate-500">Tidak ada stamp yang cocok.</div>';
    return;
  }

  filtered.forEach(stName => {
    const item = document.createElement('div');
    item.className = 'group p-2 rounded-xl glass-panel-subtle border border-slate-800/80 hover:border-sky-500/60 hover:-translate-y-1 transition-all cursor-pointer flex flex-col items-center';

    const imgPath = `${catalog.stamps.dir}/${stName}`;
    const stMeta = metaMap[stName] || {};
    const titleText = stMeta.name ? `${stMeta.name} (${stName})` : stName;

    item.innerHTML = `
      <div class="w-16 h-16 flex items-center justify-center">
        <img src="${imgPath}" loading="lazy" class="max-w-full max-h-full object-contain group-hover:scale-110 transition-transform">
      </div>
      <span class="text-[9px] font-mono text-slate-400 mt-1">${stName.replace('.png', '').replace('stamp_', '#')}</span>
    `;

    item.onclick = () => openLightbox(imgPath, titleText, null);
    grid.appendChild(item);
  });
}

function filterStamps() {
  const q = document.getElementById('stamps-search-input').value;
  renderStampsSection(q);
}

// Lightbox Controls
function updateLightboxToggleUI(activeMode) {
  const btnNorm = document.getElementById('btn-lb-normal');
  const btnTrain = document.getElementById('btn-lb-trained');
  if (!btnNorm || !btnTrain) return;
  const activeCls = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-indigo-600 text-white transition-colors';
  const idleCls = 'px-2.5 py-1 rounded-lg text-xs font-medium text-slate-400 hover:text-white transition-colors';
  btnNorm.className = activeMode === 'normal' ? activeCls : idleCls;
  btnTrain.className = activeMode === 'trained' ? activeCls : idleCls;
}

function switchLightboxTraining(mode) {
  if (!lightboxCardPair) return;
  const fn = mode === 'trained' ? lightboxCardPair.trainedFile : lightboxCardPair.normalFile;
  if (!fn) return;
  const src = `${lightboxCardPair.dir}/${fn}`;
  const title = lightboxCardPair.prefix ? `${lightboxCardPair.prefix} (${fn.replace('.png', '')})` : fn.replace('.png', '');
  const img = document.getElementById('lightbox-img');
  const t = document.getElementById('lightbox-title');
  const d = document.getElementById('lightbox-download');
  img.src = src;
  t.innerText = title;
  d.href = src;
  d.download = fn;
  updateLightboxToggleUI(mode);
}

function openLightbox(src, title, cardContext = null) {
  const modal = document.getElementById('lightbox-modal');
  const img = document.getElementById('lightbox-img');
  const t = document.getElementById('lightbox-title');
  const d = document.getElementById('lightbox-download');
  const toggleWrap = document.getElementById('lightbox-training-toggle');

  lightboxCardPair = null;
  if (toggleWrap) toggleWrap.classList.add('hidden');
  if (toggleWrap) toggleWrap.classList.remove('flex');

  let dlName = title;
  if (cardContext && cardContext.filename && Array.isArray(cardContext.cards)) {
    dlName = cardContext.filename;
    const base = cardContext.filename.replace(/_(normal|after_training)\.png$/, '');
    const normFn = `${base}_normal.png`;
    const trainFn = `${base}_after_training.png`;
    if (cardContext.cards.includes(normFn) && cardContext.cards.includes(trainFn)) {
      lightboxCardPair = {
        dir: cardContext.dir,
        normalFile: normFn,
        trainedFile: trainFn,
        prefix: cardContext.prefix || '',
      };
      if (toggleWrap) {
        toggleWrap.classList.remove('hidden');
        toggleWrap.classList.add('flex');
      }
      updateLightboxToggleUI(cardContext.filename.includes('after_training') ? 'trained' : 'normal');
    }
  }

  img.src = src;
  t.innerText = title;
  d.href = src;
  d.download = dlName;
  modal.classList.remove('hidden');
}

function closeLightbox() {
  document.getElementById('lightbox-modal').classList.add('hidden');
}
