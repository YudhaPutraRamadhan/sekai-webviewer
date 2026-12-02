// Cards Gallery, Stamps & Lightbox
// ==========================================
// 2D CATALOG: CARDS & STAMPS GALLERY
// ==========================================
async function ensureCatalogLoaded() {
  if (!catalog) {
    try {
      const res = await fetch('cards_catalog.json');
      catalog = await res.json();
    } catch (e) {
      console.error('Failed to load cards catalog:', e);
    }
  }
}

function openCardsUnit(unit) {
  activeUnit = unit;
  switchSection('cards');
}

function renderCardsSection() {
  if (!catalog || !catalog.units) return;

  // 1. Render Unit Tabs
  const unitTabs = document.getElementById('cards-unit-tabs');
  unitTabs.innerHTML = '';

  const unitList = Object.keys(catalog.units);
  if (!unitList.includes(activeUnit)) activeUnit = unitList[0];

  unitList.forEach(unit => {
    const btn = document.createElement('button');
    const isActive = unit === activeUnit;
    btn.className = `px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all ${
      isActive ? 'bg-indigo-600 text-white shadow-md' : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700'
    }`;
    btn.innerText = unit.replace(/_/g, ' ');
    btn.onclick = () => {
      activeUnit = unit;
      renderCardsSection();
    };
    unitTabs.appendChild(btn);
  });

  // 2. Render Character Pills
  const charPills = document.getElementById('cards-character-pills');
  charPills.innerHTML = '';

  const chars = Object.keys(catalog.units[activeUnit] || {});
  if (!chars.includes(activeChar) && chars.length > 0) activeChar = chars[0];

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
  renderCardsGrid();
}

function renderCardsGrid(filterKeyword = '') {
  const grid = document.getElementById('cards-grid');
  grid.innerHTML = '';

  const charData = catalog.units[activeUnit]?.[activeChar];
  if (!charData || !charData.cards) return;

  const q = filterKeyword.toLowerCase().trim();
  const filtered = q ? charData.cards.filter(f => f.toLowerCase().includes(q)) : charData.cards;

  filtered.forEach(filename => {
    const item = document.createElement('div');
    item.className = 'group relative rounded-2xl overflow-hidden glass-panel-subtle border border-slate-800 hover:border-indigo-500/50 transition-all hover:-translate-y-1 cursor-pointer';

    const imgPath = `${charData.dir}/${filename}`;
    const isTrained = filename.includes('after_training');

    item.innerHTML = `
      <div class="aspect-[16/10] overflow-hidden bg-slate-900/80 relative">
        <img src="${imgPath}" loading="lazy" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300">
        <span class="absolute top-2 right-2 text-[9px] font-bold px-2 py-0.5 rounded-full ${isTrained ? 'bg-pink-600/90 text-white' : 'bg-slate-800/90 text-slate-300'}">
          ${isTrained ? 'Trained' : 'Normal'}
        </span>
      </div>
      <div class="p-2.5">
        <div class="text-[11px] font-bold text-slate-200 truncate">${filename.replace('.png', '')}</div>
        <div class="text-[10px] text-slate-400 flex items-center justify-between mt-1">
          <span>Master 2K</span>
          <span class="text-indigo-400 font-semibold group-hover:underline">View Full</span>
        </div>
      </div>
    `;

    item.onclick = () => openLightbox(imgPath, filename);
    grid.appendChild(item);
  });
}

function filterCards() {
  const q = document.getElementById('cards-search-input').value;
  renderCardsGrid(q);
}

// ==========================================
// STAMPS SECTION (952 STAMPS)
// ==========================================
function renderStampsSection(filterKeyword = '') {
  if (!catalog || !catalog.stamps || !catalog.stamps.stamps) return;

  const grid = document.getElementById('stamps-grid');
  grid.innerHTML = '';

  const q = filterKeyword.toLowerCase().trim();
  const stampList = catalog.stamps.stamps;
  const filtered = q ? stampList.filter(f => f.toLowerCase().includes(q)) : stampList;

  filtered.slice(0, 144).forEach(stName => {
    const item = document.createElement('div');
    item.className = 'group p-2 rounded-xl glass-panel-subtle border border-slate-800/80 hover:border-sky-500/60 hover:-translate-y-1 transition-all cursor-pointer flex flex-col items-center';

    const imgPath = `${catalog.stamps.dir}/${stName}`;

    item.innerHTML = `
      <div class="w-16 h-16 flex items-center justify-center">
        <img src="${imgPath}" loading="lazy" class="max-w-full max-h-full object-contain group-hover:scale-110 transition-transform">
      </div>
      <span class="text-[9px] font-mono text-slate-400 mt-1">${stName.replace('.png', '').replace('stamp_', '#')}</span>
    `;

    item.onclick = () => openLightbox(imgPath, stName);
    grid.appendChild(item);
  });
}

function filterStamps() {
  const q = document.getElementById('stamps-search-input').value;
  renderStampsSection(q);
}

// Lightbox Controls
function openLightbox(src, title) {
  const modal = document.getElementById('lightbox-modal');
  const img = document.getElementById('lightbox-img');
  const t = document.getElementById('lightbox-title');
  const d = document.getElementById('lightbox-download');

  img.src = src;
  t.innerText = title;
  d.href = src;
  modal.classList.remove('hidden');
}

function closeLightbox() {
  document.getElementById('lightbox-modal').classList.add('hidden');
}
