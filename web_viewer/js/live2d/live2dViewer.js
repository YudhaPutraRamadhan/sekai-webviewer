// Live2D Viewer (Cubism 4 Core + PixiJS + pixi-live2d-display)
let live2dApp = null;
let live2dModel = null;
let live2dNeckPatch = null;
let mizukiCultureCompanionCache = null;
let live2dLoadSeq = 0;
let live2dCatalog = null;
let activeLive2DEntry = null;
let activeLive2DTab = 'models';
let activeMotionName = '';
let activeMotionRelFile = '';
let activeFacialName = '';
let live2dZoom = 1.0;
let live2dBaseScale = 1.0;
let live2dIsPaused = false;
let live2dAutoBlink = true;
let live2dAutoBreath = true;
let live2dLookAtCursor = true;
let live2dPhysicsEnabled = true;
let live2dBgColor = '#0b0e17';
let live2dScenes = null;
let live2dEventCgScenes = null;
let live2dBgScene = null;
let activeLive2DSceneCategory = 'All';
let live2dScenePageLimit = 60;
let lastLive2DSceneQueryKey = '';
let activeLive2DFacialGroup = 'All';
let live2dDragging = false;
let live2dDragOffset = { x: 0, y: 0 };
let activeLive2DUnit = 'All';
let activeLive2DChar = null;
let live2dLeftPanelOpen = true;
let live2dCenterRaf = 0;
let activeLive2DMood = 'Normal';
let live2dLoopMotion = false;
const live2dJsonCache = new Map();
let live2dFacialState = { current: {}, prev: {}, target: {}, blendStart: 0, blendDur: 200 };
let live2dBlinkState = { nextBlinkAt: 0, blinkStartAt: 0, isBlinking: false };

function extractFacialTargetParams(motionJson) {
  const params = {
    ParamEyeballX: 0,
    ParamEyeballY: 0,
    ParamMouthOpenY: 0,
  };
  const curves = motionJson?.Curves || [];
  curves.forEach(c => {
    if (c.Target === 'Parameter' && c.Id && Array.isArray(c.Segments) && c.Segments.length >= 2) {
      params[c.Id] = Number(c.Segments[c.Segments.length - 1]) || 0;
    }
  });
  return params;
}

function resolveLive2DClipUrl(entry, relOrUrl) {
  if (!relOrUrl) return '';
  if (relOrUrl.startsWith('live2d/')) return relOrUrl;
  const baseDir = entry.model3.substring(0, entry.model3.lastIndexOf('/'));
  return `${baseDir}/${relOrUrl}`;
}

function isBackFacingLive2DModel(entry) {
  return /_back(?:\d+)?$/i.test(entry?.id || '');
}

function getEntryMotions(entry) {
  if (!entry) return [];
  if (Array.isArray(entry.motions)) return entry.motions;
  if (entry._resolvedMotions) return entry._resolvedMotions;
  const baseSet = live2dCatalog?.motionSets?.[entry.motionBase] || { motions: [] };
  let list = [
    ...(baseSet.motions || []).map(name => ({
      name,
      file: `live2d/_motions/${entry.motionBase}/motions/${name}.motion3.json`,
    })),
    ...(entry.extraMotions || []).map(name => ({
      name,
      file: `live2d/${entry.id}/motions/${name}.motion3.json`,
    })),
  ];
  if (isBackFacingLive2DModel(entry)) {
    const allowedBackMotions = new Set(['w-normal16-nod', 'w-normal17-nod']);
    list = list.filter(m => allowedBackMotions.has(m.name));
  }
  list.sort((a, b) => a.name.localeCompare(b.name));
  entry._resolvedMotions = list;
  return list;
}

function isMotionSupportedByModel(entry, motionName, handGroups) {
  if (!entry || !handGroups) return true;
  const baseHands = live2dCatalog?.motionSets?.[entry.motionBase]?.motionHands;
  const reqHands = (baseHands && baseHands[motionName]) || entry.extraMotionHands?.[motionName];
  if (!Array.isArray(reqHands) || reqHands.length === 0) return true;
  for (const pid of reqHands) {
    if (pid.startsWith('ParamHandL') && !handGroups.supportedLSet.has(pid)) return false;
    if (pid.startsWith('ParamHandR') && !handGroups.supportedRSet.has(pid)) return false;
  }
  return true;
}

function getSupportedEntryMotions(entry) {
  const all = getEntryMotions(entry);
  const handGroups = (activeLive2DEntry?.id === entry?.id) ? live2dModel?.internalModel?._handGroups : null;
  if (!handGroups) return all;
  return all.filter(m => isMotionSupportedByModel(entry, m.name, handGroups));
}

function getEntryFacials(entry) {
  if (!entry) return [];
  if (Array.isArray(entry.facials)) return entry.facials;
  if (entry._resolvedFacials) return entry._resolvedFacials;
  const baseSet = live2dCatalog?.motionSets?.[entry.motionBase] || { facials: [] };
  let list = [
    ...(baseSet.facials || []).map(name => ({
      name,
      file: `live2d/_motions/${entry.motionBase}/facials/${name}.motion3.json`,
    })),
    ...(entry.extraFacials || []).map(name => ({
      name,
      file: `live2d/${entry.id}/facials/${name}.motion3.json`,
    })),
  ];
  if (isBackFacingLive2DModel(entry)) {
    list = list.filter(f => f.name === 'face_normal_01');
  } else if (entry.unit === 'Virtual_Singer') {
    const sekaiMatch = (entry.id || '').match(/_(band|idol|street|wonder|night)(?:black|_|$)/i);
    const modelSekai = sekaiMatch ? sekaiMatch[1].toLowerCase() : null;
    list = list.filter(f => {
      const fm = f.name.match(/^face_(band|idol|street|wonder|night)_/i);
      return !fm || (modelSekai && fm[1].toLowerCase() === modelSekai);
    });
  }
  list.sort((a, b) => a.name.localeCompare(b.name));
  entry._resolvedFacials = list;
  return list;
}

function discoverModelHandParams(core) {
  const handL = [];
  const handR = [];
  const ids = core?._model?.parameters?.ids || core?._parameterIds;
  if (Array.isArray(ids) && ids.length > 0) {
    ids.forEach(id => {
      if (/^ParamHandL[A-Z0-9]+$/.test(id)) handL.push(id);
      else if (/^ParamHandR[A-Z0-9]+$/.test(id)) handR.push(id);
    });
  }
  if (handL.length === 0 && handR.length === 0) {
    'ABCDEFGHIJKLMNOPQRST'.split('').forEach(ch => {
      const idL = `ParamHandL${ch}`;
      const idR = `ParamHandR${ch}`;
      if (!core || typeof core.getParameterIndex !== 'function' || core.getParameterIndex(idL) >= 0) handL.push(idL);
      if (!core || typeof core.getParameterIndex !== 'function' || core.getParameterIndex(idR) >= 0) handR.push(idR);
    });
  }

  // Probe Cubism core drawables to detect which ParamHand* parameters actually render a visible hand mesh
  let supportedL = [...handL];
  let supportedR = [...handR];
  const m = core?._model;
  if (m && m.parameters?.values && m.drawables?.opacities && typeof core.update === 'function') {
    const saved = Float32Array.from(m.parameters.values);
    const probeSide = (list) => {
      const valid = [];
      list.forEach(id => core.setParameterValueById(id, 0));
      core.update();
      const baseOp = Float32Array.from(m.drawables.opacities);
      list.forEach(id => {
        core.setParameterValueById(id, 1.0);
        core.update();
        const curOp = m.drawables.opacities;
        let hasVisibleMesh = false;
        for (let i = 0; i < curOp.length; i++) {
          if (curOp[i] - baseOp[i] > 0.05) {
            hasVisibleMesh = true;
            break;
          }
        }
        core.setParameterValueById(id, 0);
        if (hasVisibleMesh) valid.push(id);
      });
      return valid;
    };
    const probedL = probeSide(handL);
    const probedR = probeSide(handR);
    m.parameters.values.set(saved);
    core.update();
    if (probedL.length > 0) supportedL = probedL;
    if (probedR.length > 0) supportedR = probedR;
  }

  return {
    handL,
    handR,
    supportedL,
    supportedR,
    supportedLSet: new Set(supportedL),
    supportedRSet: new Set(supportedR),
  };
}

function pickFallbackHandId(requestedId, side, handGroups) {
  const supportedSet = side === 'L' ? handGroups.supportedLSet : handGroups.supportedRSet;
  const supportedList = side === 'L' ? handGroups.supportedL : handGroups.supportedR;
  if (!supportedList || supportedList.length === 0) return requestedId;
  if (supportedSet.has(requestedId)) return requestedId;

  const letter = requestedId.slice(`ParamHand${side}`.length);
  const specific = {
    O: ['K', 'J', 'G', 'D', 'A'],
    K: ['J', 'G', 'D', 'A'],
    L: ['K', 'J', 'D', 'G', 'A'],
    M: ['K', 'J', 'D', 'G', 'A'],
    N: ['K', 'J', 'D', 'G', 'A'],
    P: ['K', 'J', 'D', 'G', 'A'],
    D: ['C', 'G', 'A'],
  };
  const order = [...(specific[letter] || []), 'A', 'D', 'G', 'J', 'C', 'B', 'E', 'F', 'H', 'I', 'K'];
  for (const ch of order) {
    const cand = `ParamHand${side}${ch}`;
    if (supportedSet.has(cand)) return cand;
  }
  return supportedList[0];
}

function enforceExclusiveHandPose(core, handGroups) {
  if (!core || typeof core.getParameterValueById !== 'function') return;
  const { handL, handR, supportedL, supportedR } = handGroups;

  const enforceSide = (allList, validList, side, oppositeValidList) => {
    // Zero out unsupported hand parameters that lack drawables in this moc3
    const validSet = new Set(validList);
    allList.forEach(id => {
      if (!validSet.has(id)) core.setParameterValueById(id, 0.0);
    });

    const activeValid = validList
      .map(id => ({ id, suffix: id.slice(`ParamHand${side}`.length), val: core.getParameterValueById(id) || 0 }))
      .filter(x => x.val > 0.01);

    if (activeValid.length === 0 && validList.length > 0) {
      // Never leave a wrist completely without a hand sprite
      const fb = pickFallbackHandId(`ParamHand${side}A`, side, handGroups);
      core.setParameterValueById(fb, 1.0);
      return;
    }
    if (activeValid.length <= 1) return;

    const oppActive = oppositeValidList.filter(id => (core.getParameterValueById(id) || 0) > 0.01);
    const oppSingleSuffix = oppActive.length === 1 ? oppActive[0].slice(10) : null;
    let best = activeValid[0];
    for (let i = 1; i < activeValid.length; i++) {
      const cur = activeValid[i];
      if (cur.val > best.val + 1e-4) {
        best = cur;
      } else if (Math.abs(cur.val - best.val) <= 1e-4 && oppSingleSuffix) {
        if (cur.suffix === oppSingleSuffix && best.suffix !== oppSingleSuffix) {
          best = cur;
        }
      }
    }
    activeValid.forEach(item => {
      core.setParameterValueById(item.id, item.id === best.id ? 1.0 : 0.0);
    });
  };

  enforceSide(handL, supportedL || handL, 'L', supportedR || handR);
  enforceSide(handR, supportedR || handR, 'R', supportedL || handL);
}

function normalizeMotionHandCurves(motionJson, handGroups, forceZeroFade = false) {
  if (!motionJson || !Array.isArray(motionJson.Curves)) return motionJson;
  const dur = motionJson?.Meta?.Duration || 1.0;

  // Detect any active (>0.5) hand curve whose ParamHand* is unsupported by this model's moc3 drawables
  const curveMax = (c) => {
    const segs = c.Segments || [0, 0];
    let mx = segs[1] || 0;
    for (let i = 4; i < segs.length; i += 3) mx = Math.max(mx, segs[i] || 0);
    return mx;
  };

  const remappedIds = new Map();
  motionJson.Curves.forEach(c => {
    const cid = c.Id || '';
    const m = cid.match(/^ParamHand([LR])([A-Z0-9]+)$/);
    if (!m) return;
    const side = m[1];
    const supSet = side === 'L' ? handGroups.supportedLSet : handGroups.supportedRSet;
    if (supSet && !supSet.has(cid) && curveMax(c) > 0.5) {
      const fb = pickFallbackHandId(cid, side, handGroups);
      if (fb && fb !== cid) remappedIds.set(cid, fb);
    }
  });

  // Replace unsupported active hand curves with their fallback target (and drop old zero curve for that target)
  const replacedTargets = new Set(remappedIds.values());
  const newCurves = [];
  motionJson.Curves.forEach(c => {
    let cid = c.Id || '';
    if (replacedTargets.has(cid) && curveMax(c) <= 0.1) {
      return; // overridden by remapped active curve
    }
    if (remappedIds.has(cid)) {
      cid = remappedIds.get(cid);
    }
    const isHand = /^ParamHand[LR][A-Z0-9]+$/.test(cid);
    if (forceZeroFade || isHand) {
      newCurves.push({ ...c, Id: cid, FadeInTime: 0, FadeOutTime: isHand ? 0 : c.FadeOutTime });
    } else {
      newCurves.push({ ...c, Id: cid });
    }
  });

  const presentIds = new Set(newCurves.map(c => c.Id));
  const hasAnyL = handGroups.handL.some(id => presentIds.has(id));
  const hasAnyR = handGroups.handR.some(id => presentIds.has(id));

  // Reset omitted hand variant parameters to 0 so stale hands from prior motions never persist
  if (hasAnyL) {
    handGroups.handL.forEach(id => {
      if (!presentIds.has(id)) {
        newCurves.push({ Target: 'Parameter', Id: id, FadeInTime: 0, FadeOutTime: 0, Segments: [0, 0, 0, dur, 0] });
      }
    });
  }
  if (hasAnyR) {
    handGroups.handR.forEach(id => {
      if (!presentIds.has(id)) {
        newCurves.push({ Target: 'Parameter', Id: id, FadeInTime: 0, FadeOutTime: 0, Segments: [0, 0, 0, dur, 0] });
      }
    });
  }

  const totalSegmentCount = newCurves.reduce(
    (acc, c) => acc + Math.max(1, Math.floor(((c.Segments?.length || 2) - 2) / 3)),
    0
  );
  const totalPointCount = newCurves.reduce((acc, c) => acc + (c.Segments?.length || 0), 0);

  return {
    ...motionJson,
    Meta: {
      ...(motionJson.Meta || {}),
      CurveCount: newCurves.length,
      TotalSegmentCount: totalSegmentCount,
      TotalPointCount: totalPointCount,
    },
    Curves: newCurves,
  };
}

function attachLive2DFacialAndBlinkController(model) {
  const im = model?.internalModel;
  if (!im) return;
  // Disable SDK eyeBlink so it never forces closed-eye facials open to 1.0
  im.eyeBlink = undefined;
  im._handGroups = discoverModelHandParams(im.coreModel);

  im.on('beforeModelUpdate', () => {
    const core = im.coreModel;
    if (!core || typeof core.setParameterValueById !== 'function') return;

    // 0. Loop Motion auto-replay when current motion finishes
    if (live2dLoopMotion && !live2dIsPaused && activeMotionName && activeMotionRelFile && activeLive2DEntry) {
      const mm = im.motionManager;
      const qm = mm?.queueManager;
      if (qm && typeof qm.isFinished === 'function' && qm.isFinished()) {
        const cached = live2dJsonCache.get(resolveLive2DClipUrl(activeLive2DEntry, activeMotionRelFile));
        if (cached) {
          const normCached = normalizeMotionHandCurves(cached, im._handGroups || { handL: [], handR: [] }, false);
          const replayMotion = mm.createMotion(normCached, 'motion', activeMotionName);
          if (typeof qm.startMotionPriority === 'function') {
            qm.startMotionPriority(replayMotion, false, 3);
          } else {
            qm.startMotion(replayMotion, false, performance.now() / 1000);
          }
        }
      }
    }

    const now = performance.now();
    // 1. Multiplicative Auto-Blink factor (1.0 = open, 0.0 = blink closed)
    let blinkFactor = 1.0;
    if (live2dAutoBlink && !live2dIsPaused) {
      if (live2dBlinkState.nextBlinkAt === 0) {
        live2dBlinkState.nextBlinkAt = now + 3800;
      }
      if (!live2dBlinkState.isBlinking && now >= live2dBlinkState.nextBlinkAt) {
        live2dBlinkState.isBlinking = true;
        live2dBlinkState.blinkStartAt = now;
      }
      if (live2dBlinkState.isBlinking) {
        const el = now - live2dBlinkState.blinkStartAt;
        if (el < 55) {
          blinkFactor = 1.0 - (el / 55);
        } else if (el < 85) {
          blinkFactor = 0.0;
        } else if (el < 145) {
          blinkFactor = (el - 85) / 60;
        } else {
          blinkFactor = 1.0;
          live2dBlinkState.isBlinking = false;
          live2dBlinkState.nextBlinkAt = now + 3800 + Math.random() * 1200;
        }
      }
    } else {
      live2dBlinkState.isBlinking = false;
    }

    // 1.5 Enforce mutually-exclusive hand sprites so two hands never overlap on the same wrist
    if (im._handGroups) {
      enforceExclusiveHandPose(core, im._handGroups);
    }

    // 2. Persistent Facial Parameter Layer with smooth crossfade
    const targetKeys = Object.keys(live2dFacialState.target);
    if (targetKeys.length === 0) return;

    const alpha = Math.min(1, (now - live2dFacialState.blendStart) / live2dFacialState.blendDur);
    const fx = live2dLookAtCursor && im.focusController ? (im.focusController.x || 0) : 0;
    const fy = live2dLookAtCursor && im.focusController ? (im.focusController.y || 0) : 0;

    targetKeys.forEach(pid => {
      const tVal = live2dFacialState.target[pid];
      const pVal = pid in live2dFacialState.prev ? live2dFacialState.prev[pid] : tVal;
      let val = pVal + (tVal - pVal) * alpha;
      live2dFacialState.current[pid] = val;

      if (pid === 'ParamEyeLOpen' || pid === 'ParamEyeROpen') {
        val = val * blinkFactor;
      } else if (pid === 'ParamEyeballX') {
        val = Math.max(-1, Math.min(1, val + fx));
      } else if (pid === 'ParamEyeballY') {
        val = Math.max(-1, Math.min(1, val + fy));
      }
      core.setParameterValueById(pid, val);
    });
  });
}

const LIVE2D_UNIT_LABELS = {
  All: 'All',
  Leo_need: 'Leo/need',
  More_More_Jump: 'MMJ',
  Vivid_Bad_Squad: 'VBS',
  Wonderlands_Showtime: 'WxS',
  Nightcord_25ji: '25-ji',
  Virtual_Singer: 'V.Singer',
  Collab: 'Collab',
  NPC_Sub: 'NPC & Sub',
};

const LIVE2D_UNIT_STYLES = {
  Leo_need: { bg: 'bg-blue-500/15', border: 'border-blue-500/50', text: 'text-blue-300', pill: 'bg-blue-600 text-white', ring: 'ring-blue-400/60', logo: 'live2d/_icons/unit_ln.png' },
  More_More_Jump: { bg: 'bg-emerald-500/15', border: 'border-emerald-500/50', text: 'text-emerald-300', pill: 'bg-emerald-600 text-white', ring: 'ring-emerald-400/60', logo: 'live2d/_icons/unit_mmj.png' },
  Vivid_Bad_Squad: { bg: 'bg-rose-500/15', border: 'border-rose-500/50', text: 'text-rose-300', pill: 'bg-rose-600 text-white', ring: 'ring-rose-400/60', logo: 'live2d/_icons/unit_vbs.png' },
  Wonderlands_Showtime: { bg: 'bg-amber-500/15', border: 'border-amber-500/50', text: 'text-amber-300', pill: 'bg-amber-500 text-slate-950', ring: 'ring-amber-400/60', logo: 'live2d/_icons/unit_wxs.png' },
  Nightcord_25ji: { bg: 'bg-purple-500/15', border: 'border-purple-500/50', text: 'text-purple-300', pill: 'bg-purple-600 text-white', ring: 'ring-purple-400/60', logo: 'live2d/_icons/unit_25ji.png' },
  Virtual_Singer: { bg: 'bg-cyan-500/15', border: 'border-cyan-500/50', text: 'text-cyan-300', pill: 'bg-cyan-500 text-slate-950', ring: 'ring-cyan-400/60', logo: 'live2d/_icons/unit_vs.png' },
  Collab: { bg: 'bg-fuchsia-500/15', border: 'border-fuchsia-500/50', text: 'text-fuchsia-300', pill: 'bg-fuchsia-600 text-white', ring: 'ring-fuchsia-400/60', logo: '' },
  NPC_Sub: { bg: 'bg-indigo-500/15', border: 'border-indigo-500/50', text: 'text-indigo-300', pill: 'bg-indigo-600 text-white', ring: 'ring-indigo-400/60', logo: '' },
};

const LIVE2D_CHAR_ID_BY_NAME = {
  'Ichika Hoshino': 1, 'Saki Tenma': 2, 'Honami Mochizuki': 3, 'Shiho Hinomori': 4,
  'Minori Hanasato': 5, 'Haruka Kiritani': 6, 'Airi Momoi': 7, 'Shizuku Hinomori': 8,
  'Kohane Azusawa': 9, 'An Shiraishi': 10, 'Akito Shinonome': 11, 'Toya Aoyagi': 12,
  'Tsukasa Tenma': 13, 'Emu Otori': 14, 'Nene Kusanagi': 15, 'Rui Kamishiro': 16,
  'Kanade Yoisaki': 17, 'Mafuyu Asahina': 18, 'Ena Shinonome': 19, 'Mizuki Akiyama': 20,
  'Hatsune Miku': 21, 'Kagamine Rin': 22, 'Kagamine Len': 23, 'Megurine Luka': 24, 'MEIKO': 25, 'KAITO': 26,
};

function getLive2DCharacterPortraitUrl(entry) {
  if (!entry) return '';
  const byName = LIVE2D_CHAR_ID_BY_NAME[entry.character];
  if (byName) return `live2d/_icons/chr_${String(byName).padStart(2, '0')}.png`;
  if (entry.unit === 'Collab' || entry.unit === 'NPC_Sub') return '';
  const id = entry.id || '';
  const numMatch = id.match(/^(?:v2_)?(?:clb\d+_)?(\d{2})[a-z]+_/i);
  if (numMatch) return `live2d/_icons/chr_${numMatch[1]}.png`;
  return '';
}

function getCharacterInitials(cname) {
  const parts = String(cname || '?').replace(/[()]/g, ' ').trim().split(/\s+/).filter(Boolean);
  if (parts.length >= 2) return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
  return (parts[0] || '?').slice(0, 2).toUpperCase();
}

function getModelCharacterName(m) {
  return m?.character || (m?.name || '').split('(')[0].trim() || m?.id || '';
}

function getLive2DStageCenterX(w) {
  const isDesktop = typeof window !== 'undefined' && window.innerWidth >= 768;
  return (isDesktop && live2dLeftPanelOpen) ? (w + 256) / 2 : w / 2;
}

function animateLive2DModelX(targetX, duration = 300) {
  if (!live2dModel) return;
  if (live2dCenterRaf) cancelAnimationFrame(live2dCenterRaf);
  const startX = live2dModel.x;
  const delta = targetX - startX;
  if (Math.abs(delta) < 0.5) {
    live2dModel.x = targetX;
    return;
  }
  const t0 = performance.now();
  const step = (now) => {
    if (!live2dModel) return;
    const p = Math.min(1, (now - t0) / duration);
    const ease = 1 - Math.pow(1 - p, 3);
    live2dModel.x = startX + delta * ease;
    if (p < 1) {
      live2dCenterRaf = requestAnimationFrame(step);
    } else {
      live2dCenterRaf = 0;
    }
  };
  live2dCenterRaf = requestAnimationFrame(step);
}

function toggleLive2DLeftPanel() {
  live2dLeftPanelOpen = !live2dLeftPanelOpen;
  const panel = document.getElementById('live2d-left-panel');
  const openBtn = document.getElementById('btn-live2d-open-chars');
  const hud = document.getElementById('live2d-overlay-hud');
  const controls = document.getElementById('live2d-stage-controls');
  if (panel) {
    panel.classList.toggle('-translate-x-full', !live2dLeftPanelOpen);
    panel.classList.toggle('opacity-0', !live2dLeftPanelOpen);
    panel.classList.toggle('pointer-events-none', !live2dLeftPanelOpen);
    panel.classList.toggle('max-md:hidden', !live2dLeftPanelOpen);
    panel.classList.toggle('translate-x-0', live2dLeftPanelOpen);
    panel.classList.toggle('opacity-100', live2dLeftPanelOpen);
  }
  if (hud) {
    hud.classList.toggle('md:left-[17rem]', live2dLeftPanelOpen);
    hud.classList.toggle('md:left-4', !live2dLeftPanelOpen);
  }
  if (controls) {
    controls.classList.toggle('md:left-[calc(50%+8rem)]', live2dLeftPanelOpen);
    controls.classList.toggle('md:left-1/2', !live2dLeftPanelOpen);
  }
  ['live2d-empty-state', 'live2d-loading-state'].forEach(eid => {
    const el = document.getElementById(eid);
    if (el) {
      el.classList.toggle('md:pl-64', live2dLeftPanelOpen);
      el.classList.toggle('md:pl-0', !live2dLeftPanelOpen);
    }
  });
  if (openBtn) openBtn.classList.toggle('hidden', live2dLeftPanelOpen);
  const wrap = document.getElementById('live2d-canvas-wrap');
  if (wrap && live2dModel) {
    animateLive2DModelX(getLive2DStageCenterX(wrap.clientWidth || 800), 300);
  }
}

function renderLive2DLeftPanel() {
  const tabsEl = document.getElementById('live2d-unit-tabs');
  const listEl = document.getElementById('live2d-char-list');
  if (!tabsEl || !listEl) return;

  const models = live2dCatalog?.models || [];
  tabsEl.innerHTML = '';
  Object.entries(LIVE2D_UNIT_LABELS).forEach(([uKey, label]) => {
    const unitModels = uKey === 'All' ? models : models.filter(m => m.unit === uKey);
    const cnt = new Set(unitModels.map(m => getModelCharacterName(m))).size;
    const btn = document.createElement('button');
    const isActive = activeLive2DUnit === uKey;
    const uStyle = LIVE2D_UNIT_STYLES[uKey];
    btn.className = `px-2 py-1 rounded-lg text-[10px] font-bold transition-all flex items-center gap-1 ${
      isActive
        ? (uStyle ? `${uStyle.pill} shadow-sm` : 'bg-sky-600 text-white shadow-sm')
        : 'bg-slate-800/80 text-slate-400 hover:text-white border border-slate-800'
    }`;
    const logoHtml = uStyle?.logo ? `<img src="${uStyle.logo}" alt="" class="w-3.5 h-3.5 object-contain shrink-0" />` : '';
    btn.innerHTML = `${logoHtml}<span>${label}${cnt ? ` (${cnt})` : ''}</span>`;
    btn.onclick = () => {
      activeLive2DUnit = uKey;
      activeLive2DChar = null;
      renderLive2DLeftPanel();
      renderLive2DPanel();
    };
    tabsEl.appendChild(btn);
  });

  const scoped = activeLive2DUnit === 'All' ? models : models.filter(m => m.unit === activeLive2DUnit);
  const charMap = new Map();
  scoped.forEach(m => {
    const cname = getModelCharacterName(m);
    if (!charMap.has(cname)) charMap.set(cname, { name: cname, unit: m.unit, models: [] });
    charMap.get(cname).models.push(m);
  });

  listEl.innerHTML = '';
  if (charMap.size === 0) {
    listEl.innerHTML = '<div class="p-3 text-center text-[11px] text-slate-500">Belum ada karakter di unit ini.</div>';
    return;
  }

  charMap.forEach((info, cname) => {
    const isSelected = activeLive2DChar === cname;
    const uStyle = LIVE2D_UNIT_STYLES[info.unit] || { bg: 'bg-sky-500/15', border: 'border-sky-500/50', text: 'text-sky-300', ring: 'ring-sky-400/50', logo: '' };
    const portraitUrl = getLive2DCharacterPortraitUrl(info.models[0]);
    const btn = document.createElement('button');
    btn.className = `w-full text-left p-2 rounded-xl border transition-all flex items-center gap-2.5 ${
      isSelected
        ? `${uStyle.bg} ${uStyle.border} text-white shadow-md`
        : 'bg-slate-900/50 border-slate-800 hover:bg-slate-800/70 hover:border-slate-700 text-slate-300'
    }`;
    btn.onclick = () => {
      activeLive2DChar = cname;
      renderLive2DLeftPanel();
      renderLive2DPanel();
      if (info.models.length > 0 && getModelCharacterName(activeLive2DEntry) !== cname) {
        loadLive2DModel(info.models[0].id);
      }
    };
    const avatarHtml = portraitUrl
      ? `<div class="w-10 h-10 rounded-full overflow-hidden ring-2 ${isSelected ? uStyle.ring : 'ring-slate-700'} bg-slate-950 shrink-0">
           <img src="${portraitUrl}" alt="${cname}" class="w-full h-full object-cover object-top scale-110" />
         </div>`
      : `<div class="w-10 h-10 rounded-full ring-2 ${isSelected ? uStyle.ring : 'ring-slate-700/80'} ${uStyle.bg} ${uStyle.text} flex items-center justify-center font-extrabold text-[11px] tracking-tight shrink-0">${getCharacterInitials(cname)}</div>`;
    const unitBadgeLogo = uStyle.logo ? `<img src="${uStyle.logo}" alt="" class="w-3.5 h-3.5 object-contain inline-block shrink-0" />` : '';
    btn.innerHTML = `
      ${avatarHtml}
      <div class="min-w-0 flex-1">
        <div class="text-xs font-bold truncate ${isSelected ? 'text-white' : 'text-slate-100'}">${cname}</div>
        <div class="text-[10px] ${uStyle.text} flex items-center gap-1 mt-0.5">
          ${unitBadgeLogo}
          <span class="truncate">${LIVE2D_UNIT_LABELS[info.unit] || info.unit} • ${info.models.length} kostum</span>
        </div>
      </div>
    `;
    listEl.appendChild(btn);
  });
}

function buildLive2DEventCgScenes(cardsData) {
  const units = cardsData?.units;
  if (!units || typeof units !== 'object') return [];
  const out = [];
  Object.entries(units).forEach(([unitKey, charsObj]) => {
    const unitPretty = unitKey.replace(/_/g, ' ');
    Object.entries(charsObj || {}).forEach(([charKey, charData]) => {
      const dirClean = String(charData?.dir || '').replace(/\\/g, '/');
      if (!dirClean) return;
      const charPretty = charKey.replace(/_/g, ' ');
      const metaMap = charData?.meta || {};
      (charData?.cards || []).forEach(filename => {
        const m = filename.match(/^card_(\d+)_card_/);
        const noStr = m ? m[1] : '';
        const isTrained = filename.includes('after_training');
        const meta = metaMap[noStr] || {};
        const rTag = meta.rarity === 'rarity_4' ? '4★' : meta.rarity === 'rarity_3' ? '3★' : meta.rarity === 'rarity_birthday' ? 'BD' : '';
        const url = `${dirClean}/${filename}`;
        out.push({
          id: `cg_${charKey.toLowerCase()}_${filename.replace(/\.png$/i, '').toLowerCase()}`,
          label: `${charPretty} #${noStr}${isTrained ? ' (Trained)' : ''}${meta.prefix ? ` • ${meta.prefix}` : ''}`,
          badge: rTag || (isTrained ? 'Trained' : 'Normal'),
          category: 'Event CG',
          file: url,
          thumb: url,
          searchMeta: `${unitPretty} ${charPretty} ${meta.prefix || ''} ${rTag} ${meta.attr || ''} ${filename}`.toLowerCase(),
        });
      });
    });
  });
  return out;
}

function getAllLive2DBackgrounds() {
  return [...(live2dScenes || []), ...(live2dEventCgScenes || [])];
}

async function initLive2DViewer() {
  if (!live2dCatalog) {
    try {
      const res = await fetch(`live2d_catalog.json?v=${Date.now()}`);
      if (res.ok) live2dCatalog = await res.json();
    } catch (e) {
      console.warn('[Live2D] Failed to load live2d_catalog.json:', e);
    }
  }
  if (!live2dScenes) {
    try {
      const sres = await fetch(`live2d_scenes.json?v=${Date.now()}`);
      if (sres.ok) {
        const sdata = await sres.json();
        live2dScenes = sdata?.scenes || [];
      }
    } catch (e) {
      console.warn('[Live2D] Failed to load live2d_scenes.json:', e);
    }
  }
  if (!live2dEventCgScenes) {
    try {
      if (typeof catalog !== 'undefined' && catalog?.units) {
        live2dEventCgScenes = buildLive2DEventCgScenes(catalog);
      } else {
        const cres = await fetch('cards_catalog.json?v=4');
        if (cres.ok) {
          const cdata = await cres.json();
          if (typeof catalog !== 'undefined' && !catalog) catalog = cdata;
          live2dEventCgScenes = buildLive2DEventCgScenes(cdata);
        }
      }
    } catch (e) {
      console.warn('[Live2D] Failed to load cards_catalog.json for Event CGs:', e);
      live2dEventCgScenes = [];
    }
  }

  const canvas = document.getElementById('live2d-canvas');
  const wrap = document.getElementById('live2d-canvas-wrap');
  if (!canvas || !wrap) return;

  if (!live2dApp && typeof PIXI !== 'undefined') {
    window.PIXI = PIXI;
    live2dApp = new PIXI.Application({
      view: canvas,
      width: wrap.clientWidth || 800,
      height: wrap.clientHeight || 600,
      backgroundAlpha: 0,
      antialias: true,
      autoStart: true,
      resolution: Math.min(window.devicePixelRatio || 1, 2),
      autoDensity: true,
    });

    canvas.addEventListener('wheel', (e) => {
      if (!live2dModel) return;
      e.preventDefault();
      const delta = e.deltaY < 0 ? 0.1 : -0.1;
      setLive2DZoom(live2dZoom + delta);
    }, { passive: false });

    canvas.addEventListener('pointerdown', (e) => {
      if (!live2dModel) return;
      live2dDragging = true;
      live2dDragOffset.x = e.clientX - live2dModel.x;
      live2dDragOffset.y = e.clientY - live2dModel.y;
    });

    window.addEventListener('pointermove', (e) => {
      if (live2dDragging && live2dModel) {
        live2dModel.x = e.clientX - live2dDragOffset.x;
        live2dModel.y = e.clientY - live2dDragOffset.y;
        return;
      }
      if (live2dModel && live2dLookAtCursor && currentSection === 'live2d') {
        const rect = canvas.getBoundingClientRect();
        if (rect.width > 0 && rect.height > 0) {
          const overUi = e.target?.closest?.('#live2d-left-panel, #live2d-stage-controls, #live2d-overlay-hud');
          const inside = !overUi && e.clientX >= rect.left && e.clientX <= rect.right && e.clientY >= rect.top && e.clientY <= rect.bottom;
          const fc = live2dModel.internalModel?.focusController;
          if (!inside) {
            if (fc && typeof fc.focus === 'function') fc.focus(0, 0);
            return;
          }
          const px = e.clientX - rect.left;
          const py = e.clientY - rect.top;
          const bounds = live2dModel.getLocalBounds();
          const faceX = live2dModel.x;
          const faceY = live2dModel.y - (bounds.height * 0.28 * live2dModel.scale.y);
          const nx = Math.max(-1, Math.min(1, (px - faceX) / (rect.width * 0.32)));
          const ny = Math.max(-1, Math.min(1, -(py - faceY) / (rect.height * 0.32)));
          if (fc && typeof fc.focus === 'function') {
            fc.focus(nx, ny);
          }
        }
      }
    });

    window.addEventListener('pointerup', () => {
      live2dDragging = false;
    });

    window.addEventListener('resize', onWindowResizeLive2D);
    live2dApp.ticker.add(updateLive2DNeckPatch);
  } else if (live2dApp) {
    live2dApp.start();
    onWindowResizeLive2D();
  }

  renderLive2DLeftPanel();
  renderLive2DPanel();

  // Restore Live2D state from URL only on non-reload direct link (state.js clears query on reload)
  if (!activeLive2DEntry && live2dCatalog?.models) {
    const params = new URLSearchParams(window.location.search);
    const urlScene = params.get('scene');
    if (urlScene) {
      const sc = getAllLive2DBackgrounds().find(s => s.id === urlScene);
      if (sc) {
        live2dBgScene = sc;
        applyLive2DSceneSettings();
      }
    }
    const urlModelId = params.get('model');
    if (urlModelId) {
      const entry = live2dCatalog.models.find(m => m.id === urlModelId);
      if (entry) {
        activeLive2DUnit = entry.unit || 'All';
        activeLive2DChar = getModelCharacterName(entry);
        renderLive2DLeftPanel();
        loadLive2DModel(entry.id, {
          motion: params.get('motion') || '',
          facial: params.get('facial') || '',
        });
      }
    }
  }
}

function pauseLive2DLoop() {
  if (live2dApp) live2dApp.stop();
}

function onWindowResizeLive2D() {
  const wrap = document.getElementById('live2d-canvas-wrap');
  if (!wrap || !live2dApp) return;
  const w = wrap.clientWidth || 800;
  const h = wrap.clientHeight || 600;
  live2dApp.renderer.resize(w, h);
  if (live2dModel) fitLive2DModel(false);
}

async function ensureMizukiCultureCompanionAssets() {
  if (mizukiCultureCompanionCache) return mizukiCultureCompanionCache;
  if (typeof Live2DCubismCore === 'undefined') return null;
  const [mocRes, texT08, texT01] = await Promise.all([
    fetch('live2d/v2_20mizuki_culture/v2_20mizuki_culture_t08.moc3'),
    PIXI.Texture.fromURL('live2d/v2_20mizuki_culture/v2_20mizuki_culture_t08.2048/texture_00.png'),
    PIXI.Texture.fromURL('live2d/20mizuki_culture/20mizuki_culture_t01.2048/texture_00.png'),
  ]);
  if (!mocRes.ok) return null;
  const buf = await mocRes.arrayBuffer();
  const moc = Live2DCubismCore.Moc.fromArrayBuffer(buf);
  const compModel = Live2DCubismCore.Model.fromMoc(moc);
  compModel.update();
  mizukiCultureCompanionCache = { moc, compModel, texT08, texT01 };
  return mizukiCultureCompanionCache;
}

async function setupMizukiCultureCompanion(model) {
  const assets = await ensureMizukiCultureCompanionAssets();
  const core = model?.internalModel?.coreModel;
  const m1 = core?._model;
  if (!assets || !core || !m1) return null;

  const { compModel, texT08, texT01 } = assets;
  const paramPairs = [];
  for (let i1 = 0; i1 < m1.parameters.count; i1++) {
    const pid = m1.parameters.ids[i1];
    const i2 = compModel.parameters.ids.indexOf(pid);
    if (i2 >= 0) paramPairs.push([i1, i2]);
  }
  const artMesh25Idx1 = m1.drawables.ids.indexOf('ArtMesh25');

  const container = new PIXI.Container();
  const meshSpecs = [
    { src: m1, id: 'ArtMesh25', tex: texT01 },
    { src: compModel, id: 'ArtMesh31', tex: texT08 },
    { src: compModel, id: 'ArtMesh57', tex: texT08 },
    { src: compModel, id: 'ArtMesh84', tex: texT08 },
    { src: compModel, id: 'ArtMesh56', tex: texT08 },
    { src: compModel, id: 'ArtMesh30', tex: texT08 },
    { src: compModel, id: 'ArtMesh11', tex: texT08 },
    { src: compModel, id: 'ArtMesh29', tex: texT08 },
  ];

  const items = [];
  for (const spec of meshSpecs) {
    const dIdx = spec.src.drawables.ids.indexOf(spec.id);
    if (dIdx < 0) continue;
    const rawUvs = spec.src.drawables.vertexUvs[dIdx];
    const uvs = new Float32Array(rawUvs.length);
    for (let k = 0; k < rawUvs.length; k += 2) {
      uvs[k] = rawUvs[k];
      uvs[k + 1] = 1.0 - rawUvs[k + 1];
    }
    const indices = Uint16Array.from(spec.src.drawables.indices[dIdx]);
    const verts = new Float32Array(rawUvs.length);
    const mesh = new PIXI.SimpleMesh(spec.tex, verts, uvs, indices, PIXI.DRAW_MODES.TRIANGLES);
    if (mesh.state) mesh.state.culling = false;
    container.addChild(mesh);
    items.push({ src: spec.src, dIdx, verts, mesh });
  }
  container._companionItems = items;

  const origUpdate = core.update.bind(core);
  core.update = () => {
    origUpdate();
    if (artMesh25Idx1 >= 0) {
      m1.drawables.opacities[artMesh25Idx1] = 0;
      m1.drawables.dynamicFlags[artMesh25Idx1] = 0;
    }
    for (let i = 0; i < paramPairs.length; i++) {
      const pair = paramPairs[i];
      compModel.parameters.values[pair[1]] = m1.parameters.values[pair[0]];
    }
    compModel.update();
  };

  return container;
}

function updateLive2DNeckPatch() {
  if (!live2dNeckPatch || !live2dModel || activeLive2DEntry?.id !== '20mizuki_culture') return;
  const items = live2dNeckPatch._companionItems;
  const ci = live2dModel.internalModel?.coreModel?._model?.canvasinfo;
  if (!items || !ci) return;

  const ppu = ci.PixelsPerUnit || 3000;
  const ox = ci.CanvasOriginX || 1500;
  const oy = ci.CanvasOriginY || 2250;
  const p0 = live2dModel.toGlobal(new PIXI.Point(0, 0));
  const p1 = live2dModel.toGlobal(new PIXI.Point(1, 1));
  const sx = p1.x - p0.x;
  const sy = p1.y - p0.y;

  for (let i = 0; i < items.length; i++) {
    const { src, dIdx, verts, mesh } = items[i];
    const pos = src.drawables.vertexPositions[dIdx];
    for (let k = 0; k < pos.length; k += 2) {
      verts[k] = p0.x + (pos[k] * ppu + ox) * sx;
      verts[k + 1] = p0.y + (oy - pos[k + 1] * ppu) * sy;
    }
    const buf = mesh.geometry?.getBuffer?.('aVertexPosition');
    if (buf) buf.update();
  }
}

function fitLive2DModel(resetZoom = true) {
  const wrap = document.getElementById('live2d-canvas-wrap');
  if (!wrap || !live2dModel) return;
  const w = wrap.clientWidth || 800;
  const h = wrap.clientHeight || 600;
  const bounds = live2dModel.getLocalBounds();
  const mw = bounds.width || 1000;
  const mh = bounds.height || 1500;
  live2dBaseScale = Math.min((w * 0.72) / mw, (h * 0.92) / mh);
  if (resetZoom) live2dZoom = 1.0;
  const scale = live2dBaseScale * live2dZoom;
  live2dModel.scale.set(scale);
  live2dModel.anchor.set(0.5, 0.5);
  live2dModel.x = getLive2DStageCenterX(w);
  live2dModel.y = h * 0.52;
  const slider = document.getElementById('live2d-zoom-slider');
  const lbl = document.getElementById('live2d-zoom-label');
  if (slider) slider.value = String(Math.round(live2dZoom * 100));
  if (lbl) lbl.textContent = `${Math.round(live2dZoom * 100)}%`;
}

function setLive2DZoom(val) {
  live2dZoom = Math.max(0.4, Math.min(2.8, parseFloat(val) || 1.0));
  if (live2dModel) {
    live2dModel.scale.set(live2dBaseScale * live2dZoom);
  }
  const slider = document.getElementById('live2d-zoom-slider');
  const lbl = document.getElementById('live2d-zoom-label');
  if (slider) slider.value = String(Math.round(live2dZoom * 100));
  if (lbl) lbl.textContent = `${Math.round(live2dZoom * 100)}%`;
}

function getDefaultLive2DMotion(entry) {
  const motions = getSupportedEntryMotions(entry);
  const id = entry?.id || '';
  if (/_back(?:\d+)?$/i.test(id)) {
    const mBack = motions.find(m => m.name === 'w-normal16-nod')
      || motions.find(m => m.name === 'w-normal16-pose');
    if (mBack) return mBack;
  }
  if (/(?:11akito|12touya)/.test(id)) {
    const m13 = motions.find(m => m.name === 'm-normal13-nod');
    if (m13) return m13;
  }
  return motions.find(m => m.name === 'w-normal01-nod')
    || motions.find(m => m.name === 'm-normal01-nod')
    || motions.find(m => m.name === 'l-normal01-nod')
    || motions.find(m => m.name === 'm-normal13-nod')
    || motions.find(m => m.name === 'l-normal13-nod')
    || motions.find(m => m.name === 'm-cool01-nod')
    || motions.find(m => m.name === 'w-normal-nod01')
    || motions.find(m => m.name === 'm-normal-nod01')
    || motions.find(m => m.name === 'n-normal-nod01')
    || motions.find(m => m.name === 'c-child-nod01')
    || motions.find(m => m.name === 's-common-nod01')
    || motions.find(m => m.name === 's-common-pose01')
    || motions.find(m => /(?:normal01-nod|default01|nod01|pose01)$/i.test(m.name))
    || motions.find(m => /(?:^default$|default|nod)/i.test(m.name))
    || motions.find(m => /pose/i.test(m.name))
    || motions[0] || null;
}

function getDefaultLive2DFacial(entry) {
  const facials = getEntryFacials(entry);
  return facials.find(f => f.name === 'face_normal_01')
    || facials.find(f => f.name.includes('normal_01'))
    || facials.find(f => /(?:normal|default)/i.test(f.name))
    || facials.find(f => !/(?:angry|cry|sad|closeeye|pain|fear|baffling|serious|sing)/i.test(f.name))
    || facials[0] || null;
}

async function resetLive2DMotion(instant = false) {
  if (!live2dModel || !activeLive2DEntry) return;
  const defMotion = getDefaultLive2DMotion(activeLive2DEntry);
  if (defMotion) {
    await playLive2DMotionFile('motion', defMotion.name, defMotion.file, instant);
  }
}

async function resetLive2DFacial(instant = false) {
  if (!live2dModel || !activeLive2DEntry) return;
  const defFacial = getDefaultLive2DFacial(activeLive2DEntry);
  if (defFacial) {
    await playLive2DMotionFile('facial', defFacial.name, defFacial.file, instant);
  }
}

async function applyDefaultLive2DMotionAndFacial(instant = false) {
  await resetLive2DMotion(instant);
  await resetLive2DFacial(instant);
}

function resetLive2DView() {
  fitLive2DModel(true);
  applyDefaultLive2DMotionAndFacial();
}

function toggleLive2DPlayPause() {
  live2dIsPaused = !live2dIsPaused;
  if (live2dModel) {
    live2dModel.autoUpdate = !live2dIsPaused;
  }
  const btn = document.getElementById('btn-live2d-playpause');
  if (btn) {
    btn.innerHTML = live2dIsPaused
      ? '<i data-lucide="play" class="w-4 h-4"></i>'
      : '<i data-lucide="pause" class="w-4 h-4"></i>';
    if (typeof lucide !== 'undefined') lucide.createIcons();
  }
}

async function loadLive2DModel(modelId, urlRestore = null) {
  if (!live2dCatalog || !live2dCatalog.models) return;
  const entry = live2dCatalog.models.find(m => m.id === modelId);
  if (!entry || !live2dApp) return;

  const mySeq = ++live2dLoadSeq;
  const emptyEl = document.getElementById('live2d-empty-state');
  const loadingEl = document.getElementById('live2d-loading-state');
  const badgeEl = document.getElementById('live2d-active-badge');
  if (emptyEl) emptyEl.classList.add('hidden');
  if (loadingEl) loadingEl.classList.remove('hidden');

  activeLive2DEntry = entry;
  activeMotionName = '';
  activeMotionRelFile = '';
  activeFacialName = '';
  live2dFacialState = { current: {}, prev: {}, target: {}, blendStart: 0, blendDur: 200 };
  live2dBlinkState = { nextBlinkAt: 0, blinkStartAt: 0, isBlinking: false };
  renderLive2DPanel();

  try {
    if (live2dNeckPatch) {
      live2dApp.stage.removeChild(live2dNeckPatch);
      live2dNeckPatch.destroy({ children: true, texture: false, baseTexture: false });
      live2dNeckPatch = null;
    }
    if (live2dModel) {
      live2dApp.stage.removeChild(live2dModel);
      live2dModel.destroy({ children: true });
      live2dModel = null;
    }

    const model = await PIXI.live2d.Live2DModel.from(entry.model3, {
      autoInteract: false,
      autoUpdate: !live2dIsPaused,
    });
    if (mySeq !== live2dLoadSeq) {
      model.destroy({ children: true });
      return;
    }

    let companionContainer = null;
    if (entry.id === '20mizuki_culture') {
      companionContainer = await setupMizukiCultureCompanion(model);
      if (mySeq !== live2dLoadSeq) {
        if (companionContainer) companionContainer.destroy({ children: true, texture: false, baseTexture: false });
        model.destroy({ children: true });
        return;
      }
    }

    live2dModel = model;
    attachLive2DFacialAndBlinkController(model);
    applyLive2DSceneSettings();
    // Apply default (or URL-restored) motion & facial instantaneously (0 fade-in) and advance 1 tick BEFORE adding to stage
    await applyDefaultLive2DMotionAndFacial(true);
    if (urlRestore?.motion) {
      const mItem = getSupportedEntryMotions(entry).find(m => m.name === urlRestore.motion);
      if (mItem) await playLive2DMotionFile('motion', mItem.name, mItem.file, true);
    }
    if (urlRestore?.facial) {
      const fItem = getEntryFacials(entry).find(f => f.name === urlRestore.facial);
      if (fItem) await playLive2DMotionFile('facial', fItem.name, fItem.file, true);
    }
    if (mySeq !== live2dLoadSeq || live2dModel !== model) {
      if (companionContainer) companionContainer.destroy({ children: true, texture: false, baseTexture: false });
      return;
    }
    if (typeof model.update === 'function') {
      model.update(16.67);
    }
    if (companionContainer) {
      live2dNeckPatch = companionContainer;
      live2dApp.stage.addChild(live2dNeckPatch);
    }
    live2dApp.stage.addChild(model);
    fitLive2DModel(true);
    updateLive2DNeckPatch();
    live2dApp.render();

    if (badgeEl) {
      const mCount = getSupportedEntryMotions(entry).length;
      const fCount = getEntryFacials(entry).length;
      badgeEl.classList.remove('hidden');
      badgeEl.innerHTML = `
        <div class="text-xs font-bold text-white">${entry.name}</div>
        <div class="text-[10px] text-sky-300 font-mono">${entry.id} • ${mCount} motions • ${fCount} facials</div>
      `;
    }
    renderLive2DPanel();
    syncLive2DUrlState();
  } catch (err) {
    if (mySeq === live2dLoadSeq) {
      console.error('[Live2D] Failed to load model:', err);
    }
  } finally {
    if (mySeq === live2dLoadSeq && loadingEl) loadingEl.classList.add('hidden');
  }
}

async function playLive2DMotionFile(kind, name, relFile, instant = false) {
  const targetEntry = activeLive2DEntry;
  const targetModel = live2dModel;
  if (!targetModel || !targetEntry) return;
  const url = resolveLive2DClipUrl(targetEntry, relFile);

  try {
    let motionJson = live2dJsonCache.get(url);
    if (!motionJson) {
      const res = await fetch(url);
      if (!res.ok) return;
      motionJson = await res.json();
      live2dJsonCache.set(url, motionJson);
    }
    if (live2dModel !== targetModel || activeLive2DEntry !== targetEntry || !live2dModel?.internalModel) return;

    if (kind === 'facial') {
      activeFacialName = name;
      const targetParams = extractFacialTargetParams(motionJson);
      if (instant) {
        live2dFacialState.prev = { ...targetParams };
        live2dFacialState.current = { ...targetParams };
        live2dFacialState.target = targetParams;
        live2dFacialState.blendStart = 0;
      } else {
        live2dFacialState.prev = { ...live2dFacialState.current };
        live2dFacialState.target = targetParams;
        live2dFacialState.blendStart = performance.now();
      }
    } else {
      const internal = live2dModel.internalModel;
      const mm = internal.motionManager;
      const handGroups = internal._handGroups || discoverModelHandParams(internal.coreModel);
      const jsonToCreate = normalizeMotionHandCurves(motionJson, handGroups, instant);
      const motion = mm.createMotion(jsonToCreate, kind, name);
      if (instant && typeof motion.setFadeInTime === 'function') {
        motion.setFadeInTime(0);
      }
      activeMotionName = name;
      activeMotionRelFile = relFile;
      if (mm.queueManager && typeof mm.queueManager.startMotionPriority === 'function') {
        mm.queueManager.startMotionPriority(motion, false, 3);
      } else {
        mm.queueManager.startMotion(motion, false, performance.now() / 1000);
      }
    }
    if (live2dIsPaused) toggleLive2DPlayPause();
    renderLive2DPanel();
    if (!instant) syncLive2DUrlState();
  } catch (e) {
    console.error('[Live2D] Failed to play motion:', e);
  }
}

function setLive2DLoopMotion(enabled) {
  live2dLoopMotion = !!enabled;
}

function stopLive2DMotions() {
  if (!live2dModel) return;
  const mm = live2dModel.internalModel?.motionManager;
  if (mm && typeof mm.stopAllMotions === 'function') mm.stopAllMotions();
  activeMotionName = '';
  activeMotionRelFile = '';
  activeFacialName = '';
  renderLive2DLeftPanel();
  renderLive2DPanel();

  // Restore Live2D state from URL only on non-reload direct link (state.js clears query on reload)
  if (!activeLive2DEntry && live2dCatalog?.models) {
    const params = new URLSearchParams(window.location.search);
    const urlScene = params.get('scene');
    if (urlScene) {
      const sc = getAllLive2DBackgrounds().find(s => s.id === urlScene);
      if (sc) {
        live2dBgScene = sc;
        applyLive2DSceneSettings();
      }
    }
    const urlModelId = params.get('model');
    if (urlModelId) {
      const entry = live2dCatalog.models.find(m => m.id === urlModelId);
      if (entry) {
        activeLive2DUnit = entry.unit || 'All';
        activeLive2DChar = getModelCharacterName(entry);
        renderLive2DLeftPanel();
        loadLive2DModel(entry.id, {
          motion: params.get('motion') || '',
          facial: params.get('facial') || '',
        });
      }
    }
  }
}

function setLive2DLookAtCursor(enabled) {
  live2dLookAtCursor = !!enabled;
  if (!live2dLookAtCursor && live2dModel?.internalModel?.focusController) {
    live2dModel.internalModel.focusController.focus(0, 0, true);
  }
}

function applyLive2DSceneSettings() {
  const wrap = document.getElementById('live2d-canvas-wrap');
  if (wrap) {
    wrap.style.backgroundColor = live2dBgColor;
    if (live2dBgScene) {
      wrap.style.backgroundImage = `url('${live2dBgScene.file}')`;
      wrap.style.backgroundSize = 'cover';
      wrap.style.backgroundPosition = 'center';
      wrap.style.backgroundRepeat = 'no-repeat';
    } else {
      wrap.style.backgroundImage = 'none';
    }
  }
  if (!live2dModel || !live2dModel.internalModel) return;
  const im = live2dModel.internalModel;
  im.eyeBlink = undefined;
  if (!live2dAutoBlink) {
    live2dBlinkState.isBlinking = false;
  }
  if (!live2dLookAtCursor && im.focusController) {
    im.focusController.focus(0, 0, true);
  }
}

function syncLive2DUrlState() {
  if (typeof window === 'undefined' || !window.history || !window.history.replaceState) return;
  if (currentSection !== 'live2d') return;
  const params = new URLSearchParams();
  params.set('section', 'live2d');
  if (activeLive2DEntry?.id) params.set('model', activeLive2DEntry.id);
  if (activeMotionName) params.set('motion', activeMotionName);
  if (activeFacialName) params.set('facial', activeFacialName);
  if (live2dBgScene?.id) params.set('scene', live2dBgScene.id);
  window.history.replaceState(null, '', `${window.location.pathname}?${params.toString()}`);
}

function setLive2DBackground(hex) {
  live2dBgColor = hex;
  live2dBgScene = null;
  applyLive2DSceneSettings();
  syncLive2DUrlState();
  if (activeLive2DTab === 'scene') renderLive2DPanel();
}

function setLive2DBackgroundScene(sceneId) {
  if (!sceneId) {
    live2dBgScene = null;
  } else {
    live2dBgScene = getAllLive2DBackgrounds().find(s => s.id === sceneId) || null;
  }
  applyLive2DSceneSettings();
  syncLive2DUrlState();
  if (activeLive2DTab === 'scene') renderLive2DPanel();
}

function selectLive2DSceneCategory(cat) {
  activeLive2DSceneCategory = cat;
  live2dScenePageLimit = cat === 'Event CG' ? 24 : 60;
  renderLive2DPanel();
}

function loadMoreLive2DScenes() {
  const step = activeLive2DSceneCategory === 'Event CG' ? 24 : 60;
  live2dScenePageLimit += step;
  renderLive2DPanel();
}

function captureLive2DSnapshot() {
  if (!live2dApp || !live2dModel) return;
  live2dApp.render();
  const fg = live2dApp.view;
  const out = document.createElement('canvas');
  out.width = fg.width;
  out.height = fg.height;
  const ctx = out.getContext('2d');
  const finish = () => {
    ctx.drawImage(fg, 0, 0);
    const a = document.createElement('a');
    a.href = out.toDataURL('image/png');
    a.download = `${activeLive2DEntry?.id || 'live2d'}_snapshot.png`;
    a.click();
  };
  if (live2dBgScene) {
    const img = new Image();
    img.onload = () => {
      const scale = Math.max(out.width / img.width, out.height / img.height);
      const dw = img.width * scale;
      const dh = img.height * scale;
      ctx.drawImage(img, (out.width - dw) / 2, (out.height - dh) / 2, dw, dh);
      finish();
    };
    img.onerror = () => {
      ctx.fillStyle = live2dBgColor;
      ctx.fillRect(0, 0, out.width, out.height);
      finish();
    };
    img.src = live2dBgScene.file;
  } else {
    ctx.fillStyle = live2dBgColor;
    ctx.fillRect(0, 0, out.width, out.height);
    finish();
  }
}

function switchLive2DTab(tab) {
  activeLive2DTab = tab;
  ['models', 'motions', 'facials', 'scene'].forEach(t => {
    const btn = document.getElementById(`live2d-tab-${t}`);
    if (!btn) return;
    btn.className = t === tab
      ? 'flex-1 py-2 text-[11px] font-bold rounded-lg bg-sky-600 text-white shadow-sm transition-all'
      : 'flex-1 py-2 text-[11px] font-semibold rounded-lg text-slate-400 hover:text-white transition-all';
  });
  renderLive2DLeftPanel();
  renderLive2DPanel();

  // Restore Live2D state from URL only on non-reload direct link (state.js clears query on reload)
  if (!activeLive2DEntry && live2dCatalog?.models) {
    const params = new URLSearchParams(window.location.search);
    const urlScene = params.get('scene');
    if (urlScene) {
      const sc = getAllLive2DBackgrounds().find(s => s.id === urlScene);
      if (sc) {
        live2dBgScene = sc;
        applyLive2DSceneSettings();
      }
    }
    const urlModelId = params.get('model');
    if (urlModelId) {
      const entry = live2dCatalog.models.find(m => m.id === urlModelId);
      if (entry) {
        activeLive2DUnit = entry.unit || 'All';
        activeLive2DChar = getModelCharacterName(entry);
        renderLive2DLeftPanel();
        loadLive2DModel(entry.id, {
          motion: params.get('motion') || '',
          facial: params.get('facial') || '',
        });
      }
    }
  }
}

function parseMotionMeta(name) {
  if (/^still_/i.test(name)) {
    return { mood: 'Special', action: 'Still Pose', code: name.replace(/^still_[a-z0-9]+_/i, '') };
  }
  if (/^default$/i.test(name)) {
    return { mood: 'Normal', action: 'Pose', code: 'default' };
  }

  // Format A (v2): w-normal01-nod, m-cool10-pose, l-night01-nod, w-back16-pose, w-sing01-pose
  let m = name.match(/^[wmclns]-(noromal|normal|cute|cool|happy|adult|pure|animal|special|child|proud|night|back|sing)([^-]+)-(.+)$/i);
  let moodRaw = '';
  let variant = '';
  let rawAct = '';

  if (m) {
    moodRaw = m[1];
    variant = m[2];
    rawAct = m[3];
  } else {
    // Format B (v1 / child / common): w-normal-nod01, c-child-nod01, s-common-nod01, s-common02-pose01
    const m1 = name.match(/^[wmclns]-(noromal|normal|cute|cool|happy|adult|pure|animal|special|child|proud|common\d*|original)-([a-zA-Z]+)(\d*.*)$/i);
    if (m1) {
      moodRaw = /^(?:common|original)/i.test(m1[1]) ? 'normal' : m1[1];
      rawAct = m1[2];
      variant = m1[3] || '01';
    } else {
      // Format C (character-specific child & NPC clips: c-airichild-nod01, m-afather-default01, w-dayo-pose01)
      const m2 = name.match(/^[wmclns][-_]([a-z0-9]+)[-_]([a-zA-Z]+)(\d*.*)$/i);
      if (m2) {
        moodRaw = /child$/i.test(m2[1]) ? 'child' : 'normal';
        rawAct = m2[2];
        variant = m2[3] || '01';
      } else {
        return { mood: 'Other', action: 'Other', code: name.replace(/^[wmclns][-_]/, '') };
      }
    }
  }

  let mood = moodRaw.toLowerCase();
  if (mood === 'noromal') mood = 'normal';
  mood = mood[0].toUpperCase() + mood.slice(1);

  let action = 'Other';
  let suffix = '';
  const actRules = [
    [/^(nb)?tilthead(.*)$/i, 'Head tilt'],
    [/^(nb)?shakehead(.*)$/i, 'Head shake'],
    [/^(nb)?nodshakehead(.*)$/i, 'Nod + Shake'],
    [/^(nb)?nod(.*)$/i, 'Nod'],
    [/^(?:pose|default)(.*)$/i, 'Pose'],
    [/^(nb)?(?:glad|joy)(.*)$/i, 'Glad'],
    [/^(nb)?shy(.*)$/i, 'Shy'],
    [/^blushed(.*)$/i, 'Blushed'],
    [/^trouble(.*)$/i, 'Trouble'],
    [/^(?:sad|cry)(.*)$/i, 'Sad'],
    [/^(nb)?forward(.*)$/i, 'Forward'],
    [/^look(.*)$/i, 'Look'],
    [/^angry(.*)$/i, 'Angry'],
    [/^sigh(.*)$/i, 'Sigh'],
    [/^guts(.*)$/i, 'Guts'],
    [/^piece(.*)$/i, 'Peace'],
    [/^relief(.*)$/i, 'Relief'],
    [/^fidget(.*)$/i, 'Fidget'],
    [/^shakehand(.*)$/i, 'Wave'],
    [/^sleep(.*)$/i, 'Sleep'],
    [/^think(.*)$/i, 'Think'],
    [/^thumb(.*)$/i, 'Thumb'],
    [/^smug(.*)$/i, 'Smug'],
    [/^purpose(.*)$/i, 'Purpose'],
    [/^greeting(.*)$/i, 'Greeting'],
    [/^musical(.*)$/i, 'Musical'],
    [/^cheek(.*)$/i, 'Cheek'],
    [/^surprise(.*)$/i, 'Surprise'],
    [/^delicious(.*)$/i, 'Delicious'],
    [/^sing(.*)$/i, 'Sing'],
  ];
  for (const [rx, label] of actRules) {
    const am = rawAct.match(rx);
    if (am) {
      action = label;
      const parts = am.slice(1).filter(Boolean);
      suffix = parts.join('');
      break;
    }
  }
  if (action === 'Other') suffix = rawAct;
  const code = suffix ? `${variant}-${suffix}` : (variant || rawAct);
  return { mood, action, code };
}

function formatFacialLabel(name) {
  return name.replace(/^face\s*_/i, '');
}

function classifyFacialGroup(name) {
  const clean = name.replace(/^face\s*_(?:(?:band|idol|street|wonder|night)_)?/i, '').toLowerCase();
  if (/^(?:nhi)?normal|default/.test(clean)) return 'Normal';
  if (/closeeye|sleep|breath|calm/.test(clean)) return 'Close Eye';
  if (/smile|happy|glad|wink|sparkling|kirakira|laugh|joy|grin/.test(clean)) return 'Smile';
  if (/sad|cry|tear|regret|lonely|gloom|depress|osad/.test(clean)) return 'Sad & Cry';
  if (/angry|mad|annoy|hate|disgust|sharp|glare/.test(clean)) return 'Angry';
  if (/surprise|shock|amaze|beamazed|scared|fear|panic|^e_/.test(clean)) return 'Surprise';
  if (/blush|shy|embarrass|nervous/.test(clean)) return 'Blushed';
  if (/trouble|sweat|sigh|bother|worry|shadow|guruguru|lookaway|lookdown/.test(clean)) return 'Trouble';
  if (/eat|smallmouth|open|scream|sing|play|purpose|delicious/.test(clean)) return 'Mouth & Eat';
  return 'Other';
}

function renderLive2DPanel() {
  const body = document.getElementById('live2d-panel-body');
  if (!body) return;
  body.innerHTML = '';

  if (activeLive2DTab === 'models') {
    if (!activeLive2DChar) {
      body.innerHTML = '<div class="p-4 text-center text-xs text-slate-500">Pilih karakter di panel kiri terlebih dahulu.</div>';
      return;
    }
    const searchVal = document.getElementById('live2d-panel-search')?.value.toLowerCase().trim() || '';
    const models = (live2dCatalog?.models || []).filter(m => {
      if (activeLive2DUnit !== 'All' && m.unit !== activeLive2DUnit) return false;
      if (getModelCharacterName(m) !== activeLive2DChar) return false;
      if (searchVal && !`${m.name} ${m.id} ${m.unit}`.toLowerCase().includes(searchVal)) return false;
      return true;
    });

    if (models.length === 0) {
      body.innerHTML = '<div class="p-4 text-center text-xs text-slate-500">Belum ada model Live2D diekstrak.</div>';
      return;
    }

    models.forEach(m => {
      const isSelected = activeLive2DEntry?.id === m.id;
      const ver = m.version || (m.id.startsWith('v2_') ? 'v2' : 'v1');
      const verCls = ver === 'v2'
        ? 'bg-sky-500/20 text-sky-300 border-sky-500/40'
        : ver === 'sub'
          ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
          : 'bg-slate-800 text-slate-400 border-slate-700';
      const titleLbl = m.costumeLabel ? `${m.costumeLabel}` : m.name;
      const charSub = m.character ? `${m.character} • ` : '';
      const btn = document.createElement('button');
      btn.className = `w-full text-left p-2.5 rounded-xl border transition-all flex items-center justify-between gap-2.5 ${
        isSelected ? 'bg-sky-500/15 border-sky-500/60 text-white shadow-sm' : 'bg-slate-900/50 border-slate-800 hover:bg-slate-800/60 text-slate-300'
      }`;
      btn.onclick = () => loadLive2DModel(m.id);
      btn.innerHTML = `
        <div class="min-w-0 flex-1">
          <div class="text-xs font-bold truncate">${titleLbl}</div>
          <div class="text-[10px] text-slate-400 font-mono truncate">${charSub}${m.id}</div>
        </div>
        <span class="px-2 py-0.5 rounded-md text-[10px] font-mono font-bold border shrink-0 ${verCls}">${ver}</span>
      `;
      body.appendChild(btn);
    });
    return;
  }

  if (activeLive2DTab === 'motions' || activeLive2DTab === 'facials') {
    if (!activeLive2DEntry) {
      body.innerHTML = '<div class="p-4 text-center text-xs text-slate-500">Pilih model di tab Models terlebih dahulu.</div>';
      return;
    }
    const isFacial = activeLive2DTab === 'facials';
    const list = isFacial ? getEntryFacials(activeLive2DEntry) : getSupportedEntryMotions(activeLive2DEntry);
    const searchVal = document.getElementById('live2d-panel-search')?.value.toLowerCase().trim() || '';
    const filtered = list.filter(it => !searchVal || it.name.toLowerCase().includes(searchVal));

    if (isFacial) {
      const topControls = document.createElement('div');
      topControls.className = 'space-y-2.5 pb-2 border-b border-slate-800';
      topControls.innerHTML = `
        <button id="btn-live2d-reset-facial" onclick="resetLive2DFacial(false)" class="w-full py-1.5 px-3 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-300 border border-slate-700 flex items-center justify-center gap-1.5">Reset Facial (normal_01)</button>
      `;

      const parsedFacials = filtered.map(it => ({ ...it, group: classifyFacialGroup(it.name) }));
      const fCounts = { All: parsedFacials.length };
      parsedFacials.forEach(it => {
        fCounts[it.group] = (fCounts[it.group] || 0) + 1;
      });
      if (activeLive2DFacialGroup !== 'All' && !fCounts[activeLive2DFacialGroup]) {
        activeLive2DFacialGroup = 'All';
      }

      const fBar = document.createElement('div');
      fBar.className = 'flex items-center gap-1 overflow-x-auto pb-1';
      const fOrder = ['All', 'Normal', 'Smile', 'Close Eye', 'Sad & Cry', 'Angry', 'Surprise', 'Blushed', 'Trouble', 'Mouth & Eat', 'Other'];
      fOrder.filter(g => fCounts[g]).forEach(grp => {
        const fb = document.createElement('button');
        const isG = activeLive2DFacialGroup === grp;
        fb.className = `px-2.5 py-1 rounded-lg text-[11px] font-bold whitespace-nowrap transition-all ${
          isG ? 'bg-pink-500 text-white shadow-sm' : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700'
        }`;
        fb.textContent = `${grp === 'All' ? 'Semua' : grp} ${fCounts[grp]}`;
        fb.onclick = () => {
          activeLive2DFacialGroup = grp;
          renderLive2DPanel();
        };
        fBar.appendChild(fb);
      });
      topControls.appendChild(fBar);
      body.appendChild(topControls);

      const scopedFacials = activeLive2DFacialGroup === 'All'
        ? parsedFacials
        : parsedFacials.filter(it => it.group === activeLive2DFacialGroup);
      const fGroups = {};
      scopedFacials.forEach(it => {
        if (!fGroups[it.group]) fGroups[it.group] = [];
        fGroups[it.group].push(it);
      });

      fOrder.filter(g => g !== 'All' && fGroups[g]).forEach(grp => {
        const items = fGroups[grp];
        const header = document.createElement('div');
        header.className = 'text-[10px] font-bold uppercase tracking-wider text-slate-400 mt-3 mb-1.5';
        header.textContent = `${grp} (${items.length})`;
        body.appendChild(header);

        const grid = document.createElement('div');
        grid.className = 'grid grid-cols-2 gap-1.5';
        items.forEach(it => {
          const active = activeFacialName === it.name;
          const b = document.createElement('button');
          b.className = `px-2.5 py-1.5 rounded-lg text-[11px] font-medium truncate border text-left transition-all ${
            active ? 'bg-pink-600/25 border-pink-500 text-white' : 'bg-slate-900/60 border-slate-800 text-slate-300 hover:border-slate-600'
          }`;
          b.title = it.name;
          b.textContent = formatFacialLabel(it.name);
          b.onclick = () => playLive2DMotionFile('facial', it.name, it.file);
          grid.appendChild(b);
        });
        body.appendChild(grid);
      });
    } else {
      // Loop toggle + Mood filter chips
      const topControls = document.createElement('div');
      topControls.className = 'space-y-2.5 pb-2 border-b border-slate-800';
      topControls.innerHTML = `
        <div class="flex items-center justify-between gap-2">
          <label class="flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
            <input id="chk-live2d-loop-motion" type="checkbox" ${live2dLoopMotion ? 'checked' : ''} onchange="setLive2DLoopMotion(this.checked)" class="w-4 h-4 rounded bg-slate-800 border-slate-700 text-sky-500">
            <span>Loop Motion</span>
          </label>
          <button id="btn-live2d-reset-motion" onclick="resetLive2DMotion()" class="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-[11px] font-semibold text-slate-300 border border-slate-700">Reset Motion</button>
        </div>
      `;

      const parsedAll = filtered.map(it => ({ ...it, meta: parseMotionMeta(it.name) }));
      const moodCounts = { All: parsedAll.length };
      parsedAll.forEach(it => {
        moodCounts[it.meta.mood] = (moodCounts[it.meta.mood] || 0) + 1;
      });
      if (activeLive2DMood !== 'All' && !moodCounts[activeLive2DMood]) {
        activeLive2DMood = 'All';
      }

      const moodBar = document.createElement('div');
      moodBar.className = 'flex items-center gap-1 overflow-x-auto pb-1';
      const moodOrder = ['All', 'Normal', 'Cute', 'Cool', 'Happy', 'Adult', 'Pure', 'Proud', 'Animal', 'Night', 'Sing', 'Back', 'Special', 'Child', 'Other'];
      moodOrder.filter(m => moodCounts[m]).forEach(mood => {
        const mb = document.createElement('button');
        const isM = activeLive2DMood === mood;
        mb.className = `px-2.5 py-1 rounded-lg text-[11px] font-bold whitespace-nowrap transition-all ${
          isM ? 'bg-teal-500 text-slate-950 shadow-sm' : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700'
        }`;
        mb.textContent = `${mood === 'All' ? 'Semua' : mood} ${moodCounts[mood]}`;
        mb.onclick = () => {
          activeLive2DMood = mood;
          renderLive2DPanel();
        };
        moodBar.appendChild(mb);
      });
      topControls.appendChild(moodBar);
      body.appendChild(topControls);

      const moodFiltered = activeLive2DMood === 'All'
        ? parsedAll
        : parsedAll.filter(it => it.meta.mood === activeLive2DMood);

      const groups = {};
      moodFiltered.forEach(it => {
        if (!groups[it.meta.action]) groups[it.meta.action] = [];
        groups[it.meta.action].push(it);
      });

      Object.entries(groups).forEach(([cat, items]) => {
        const header = document.createElement('div');
        header.className = 'text-[10px] font-bold uppercase tracking-wider text-slate-400 mt-3 mb-1.5';
        header.textContent = `${cat} (${items.length})`;
        body.appendChild(header);

        const wrap = document.createElement('div');
        wrap.className = 'flex flex-wrap gap-1.5';
        const seenLabels = {};
        items.forEach(it => {
          const active = activeMotionName === it.name;
          const baseLbl = activeLive2DMood === 'All' ? `${it.meta.mood[0]}:${it.meta.code}` : it.meta.code;
          seenLabels[baseLbl] = (seenLabels[baseLbl] || 0) + 1;
          const finalLbl = seenLabels[baseLbl] > 1 ? `${baseLbl} (${seenLabels[baseLbl]})` : baseLbl;
          const b = document.createElement('button');
          b.className = `px-2.5 py-1 rounded-lg text-[11px] font-mono font-semibold border transition-all ${
            active ? 'bg-teal-500 text-slate-950 border-teal-400 shadow-sm' : 'bg-slate-900/70 border-slate-800 text-slate-300 hover:border-slate-600'
          }`;
          b.title = it.name;
          b.textContent = finalLbl;
          b.onclick = () => playLive2DMotionFile('motion', it.name, it.file);
          wrap.appendChild(b);
        });
        body.appendChild(wrap);
      });
    }
    return;
  }

  if (activeLive2DTab === 'scene') {
    const searchVal = document.getElementById('live2d-panel-search')?.value.toLowerCase().trim() || '';
    const baseScenes = live2dScenes || [];
    const cgScenes = live2dEventCgScenes || [];
    const catCounts = { All: baseScenes.length };
    baseScenes.forEach(s => { catCounts[s.category] = (catCounts[s.category] || 0) + 1; });
    if (cgScenes.length > 0) catCounts['Event CG'] = cgScenes.length;

    const cats = ['All', 'SEKAI', 'Area', 'Story', 'Stage', 'Event CG'].filter(c => catCounts[c]);
    if (activeLive2DSceneCategory !== 'All' && !catCounts[activeLive2DSceneCategory]) {
      activeLive2DSceneCategory = 'All';
    }

    const stepSize = activeLive2DSceneCategory === 'Event CG' ? 24 : 60;
    const queryKey = `${activeLive2DSceneCategory}|${searchVal}`;
    if (queryKey !== lastLive2DSceneQueryKey) {
      lastLive2DSceneQueryKey = queryKey;
      live2dScenePageLimit = stepSize;
    }

    const catButtonsHtml = cats.map(c => {
      const active = activeLive2DSceneCategory === c;
      const lbl = c === 'All' ? 'Scenes' : c;
      return `<button onclick="selectLive2DSceneCategory('${c}')" class="px-2.5 py-1 rounded-lg text-[11px] font-bold whitespace-nowrap transition-all ${
        active ? 'bg-teal-500 text-slate-950 shadow-sm' : 'bg-slate-800/80 text-slate-300 hover:bg-slate-700'
      }">${lbl} ${catCounts[c]}</button>`;
    }).join('');

    const sourcePool = activeLive2DSceneCategory === 'Event CG' ? cgScenes : baseScenes;
    const visibleScenes = sourcePool.filter(s => {
      if (activeLive2DSceneCategory !== 'All' && activeLive2DSceneCategory !== 'Event CG' && s.category !== activeLive2DSceneCategory) {
        return false;
      }
      if (searchVal) {
        const hay = s.searchMeta || `${s.label} ${s.id} ${s.category}`.toLowerCase();
        if (!hay.includes(searchVal)) return false;
      }
      return true;
    });

    const shownScenes = visibleScenes.slice(0, live2dScenePageLimit);
    const hasMore = visibleScenes.length > shownScenes.length;

    const sceneCardsHtml = shownScenes.map(s => {
      const active = live2dBgScene?.id === s.id;
      const badgeHtml = s.badge
        ? `<span class="absolute top-1.5 right-1.5 px-1.5 py-0.5 rounded bg-slate-950/85 text-[9px] font-bold text-amber-300 border border-slate-700/80">${s.badge}</span>`
        : '';
      return `
        <button onclick="setLive2DBackgroundScene('${s.id}')" class="group relative rounded-xl overflow-hidden border transition-all text-left ${
          active ? 'border-teal-400 ring-2 ring-teal-400/40' : 'border-slate-800 hover:border-slate-600'
        }">
          <div class="relative w-full h-20 bg-slate-950 overflow-hidden">
            <img src="${s.thumb}" loading="lazy" decoding="async" alt="${s.label}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-200" />
            ${badgeHtml}
          </div>
          <div class="px-2 py-1 bg-slate-900/90 text-[10px] font-medium text-slate-200 truncate" title="${s.label}">${s.label}</div>
        </button>
      `;
    }).join('');

    const loadMoreHtml = hasMore
      ? `<button id="btn-live2d-scenes-more" onclick="loadMoreLive2DScenes()" class="w-full py-2 rounded-xl bg-slate-800/90 hover:bg-slate-700 text-xs font-bold text-teal-300 border border-slate-700 transition-all">Muat Lebih Banyak (+${stepSize}) • Tersisa ${visibleScenes.length - shownScenes.length}</button>`
      : '';

    body.innerHTML = `
      <div class="space-y-4">
        <div class="space-y-2.5">
          <label class="flex items-center justify-between text-xs text-slate-300 cursor-pointer">
            <span>Auto Blink</span>
            <input type="checkbox" ${live2dAutoBlink ? 'checked' : ''} onchange="live2dAutoBlink=this.checked;applyLive2DSceneSettings()" class="w-4 h-4 rounded bg-slate-800 border-slate-700 text-sky-500">
          </label>
          <label class="flex items-center justify-between text-xs text-slate-300 cursor-pointer">
            <span>Look at Cursor</span>
            <input type="checkbox" ${live2dLookAtCursor ? 'checked' : ''} onchange="setLive2DLookAtCursor(this.checked)" class="w-4 h-4 rounded bg-slate-800 border-slate-700 text-sky-500">
          </label>
        </div>
        <div class="pt-3 border-t border-slate-800">
          <div class="text-xs font-semibold text-slate-300 mb-2">Solid Color Background</div>
          <div class="flex items-center gap-2">
            <button onclick="setLive2DBackground('#0b0e17')" class="w-7 h-7 rounded-full bg-[#0b0e17] border border-slate-600" title="Dark"></button>
            <button onclick="setLive2DBackground('#1e1b4b')" class="w-7 h-7 rounded-full bg-[#1e1b4b] border border-slate-600" title="Midnight"></button>
            <button onclick="setLive2DBackground('#334155')" class="w-7 h-7 rounded-full bg-[#334155] border border-slate-600" title="Slate"></button>
            <button onclick="setLive2DBackground('#e2e8f0')" class="w-7 h-7 rounded-full bg-[#e2e8f0] border border-slate-600" title="Light"></button>
            <button onclick="setLive2DBackground('#00ff00')" class="w-7 h-7 rounded-full bg-[#00ff00] border border-slate-600" title="Green Screen"></button>
            <input type="color" value="${live2dBgColor}" onchange="setLive2DBackground(this.value)" class="w-7 h-7 rounded-full bg-transparent border-0 cursor-pointer" title="Custom Color" />
          </div>
        </div>
        <div class="pt-3 border-t border-slate-800 space-y-2.5">
          <div class="flex items-center justify-between">
            <span class="text-xs font-semibold text-slate-300">Backgrounds (${shownScenes.length} / ${visibleScenes.length})</span>
            <button onclick="setLive2DBackgroundScene(null)" class="px-2 py-0.5 rounded-md text-[10px] font-semibold border ${!live2dBgScene ? 'bg-teal-500/20 border-teal-400 text-teal-200' : 'bg-slate-800 border-slate-700 text-slate-300 hover:text-white'}">None</button>
          </div>
          <div class="flex flex-wrap items-center gap-1">${catButtonsHtml}</div>
          <div class="grid grid-cols-2 gap-2">${sceneCardsHtml}</div>
          ${loadMoreHtml}
        </div>
      </div>
    `;
  }
}
