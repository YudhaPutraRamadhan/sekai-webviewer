// Shared Application & 3D Engine State
// Clear URL query params on page refresh (F5 / Reload) so MySEKAI & Live2D start fresh without a pre-selected model
(function clearUrlStateOnReload() {
  if (typeof window === 'undefined' || !window.history || !window.history.replaceState) return;
  const navEntry = performance.getEntriesByType?.('navigation')?.[0];
  const isReload = navEntry ? navEntry.type === 'reload' : (performance.navigation?.type === 1);
  if (isReload && window.location.search) {
    window.history.replaceState(null, '', window.location.pathname);
  }
})();

// Active Section State
let currentSection = 'mysekai';

// 3D Engine State for MySEKAI Chibi
let sceneMySekai, cameraMySekai, rendererMySekai, controlsMySekai;
let modelMySekai = null;
let isTurntableMySekai = false;
let warmthMySekai = 0;
let mixerMySekai = null;
let currentActionMySekai = null;
let availableAnimationsMySekai = {};
let currentAnimNameMySekai = 'Idle';
let isAnimPaused = false;
let animSpeed = 1.0;
let pendingUrlAnim = null;
const clockMySekai = new THREE.Clock();

// Living Animation State (Breathing, Auto-Blink, Look-at-Cursor)
let isBreathing = true;
let isAutoBlink = true;
let isLookAtCursor = true;
let currentMood = 'netral';
let currentMouth = 'diam';
let eyeMaterial = null;
let mouthMaterial = null;
let nextBlinkTime = 0;
let isBlinking = false;
let blinkStartTime = 0;
let isDoubleBlink = false;
let mousePos = { x: 0, y: 0 };
let baseMySekaiPosY = 0;
let currentMySekaiFile = '';
let currentMySekaiName = '';

let mysekaiCatalog = null;
let activeMySekaiUnit = 'All';
let activeMySekaiCode = null;

const unitStyles = {
  'Nightcord_25ji': { name: '25-ji, Nightcord de.', short: '25-ji', color: '#bb66cc', border: 'border-[#bb66cc50]', bg: 'bg-[#bb66cc15]', text: 'text-[#bb66cc]' },
  'Leo_need': { name: 'Leo/need', short: 'Leo/need', color: '#7788ff', border: 'border-[#4455dd50]', bg: 'bg-[#4455dd15]', text: 'text-[#7788ff]' },
  'More_More_Jump': { name: 'MORE MORE JUMP!', short: 'MMJ', color: '#99ee55', border: 'border-[#88dd4450]', bg: 'bg-[#88dd4415]', text: 'text-[#99ee55]' },
  'Vivid_Bad_Squad': { name: 'Vivid BAD SQUAD', short: 'VBS', color: '#ff4488', border: 'border-[#ee116650]', bg: 'bg-[#ee116615]', text: 'text-[#ff4488]' },
  'Wonderlands_Showtime': { name: 'Wonderlands x Showtime', short: 'WxS', color: '#ffaa22', border: 'border-[#ff990050]', bg: 'bg-[#ff990015]', text: 'text-[#ffaa22]' },
  'Virtual_Singer': { name: 'VIRTUAL SINGER', short: 'V.Singer', color: '#44e4d4', border: 'border-[#33ccbb50]', bg: 'bg-[#33ccbb15]', text: 'text-[#44e4d4]' }
};

// 3D Engine State for Live PV Models
let sceneLive3D, cameraLive3D, rendererLive3D, controlsLive3D;
let modelLive3D = null;
let isTurntableLive3D = false;

// 2D Catalog Data
let catalog = null;
let activeUnit = null;
let activeChar = null;

let sidebarsVisible = true;

let lastTime = performance.now();
let frameCount = 0;
const fpsBadge = document.getElementById('fps-badge');
