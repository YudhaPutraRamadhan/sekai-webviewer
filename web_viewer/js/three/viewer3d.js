// Three.js 3D Viewer engines (MySEKAI Chibi & 3D Live) + stage controls
function initMySekaiThree() {
  const container = document.getElementById('canvas-container-mysekai');
  const width = container.clientWidth;
  const height = container.clientHeight;

  sceneMySekai = new THREE.Scene();
  sceneMySekai.background = new THREE.Color(0x0b0e17);

  cameraMySekai = new THREE.PerspectiveCamera(38, width / height, 0.05, 50);
  cameraMySekai.position.set(0, 0.55, 1.8);

  rendererMySekai = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  rendererMySekai.setSize(width, height);
  rendererMySekai.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  rendererMySekai.outputEncoding = THREE.sRGBEncoding;
  rendererMySekai.toneMapping = THREE.ACESFilmicToneMapping;
  rendererMySekai.toneMappingExposure = 1.0;
  rendererMySekai.shadowMap.enabled = true;
  rendererMySekai.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(rendererMySekai.domElement);

  controlsMySekai = new THREE.OrbitControls(cameraMySekai, rendererMySekai.domElement);
  controlsMySekai.enableDamping = true;
  controlsMySekai.dampingFactor = 0.06;
  controlsMySekai.target.set(0, 0.5, 0);
  controlsMySekai.minDistance = 0.3;
  controlsMySekai.maxDistance = 5.0;

  // Soft Anime Lights
  const ambLight = new THREE.AmbientLight(0xffffff, 1.5);
  sceneMySekai.add(ambLight);

  const dirLight = new THREE.DirectionalLight(0xffffff, 0.6);
  dirLight.position.set(1.0, 3.0, 2.0);
  dirLight.castShadow = true;
  sceneMySekai.add(dirLight);

  // Floor Shadow
  const shadowPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(3, 3),
    new THREE.ShadowMaterial({ opacity: 0.18 })
  );
  shadowPlane.rotation.x = -Math.PI / 2;
  shadowPlane.position.y = 0;
  shadowPlane.receiveShadow = true;
  sceneMySekai.add(shadowPlane);

  window.addEventListener('resize', onWindowResizeMySekai);

  // Initialize MySEKAI Catalog & Load Initial Model (or restore from URL params)
  ensureMySekaiCatalogLoaded().then(() => {
    const params = new URLSearchParams(window.location.search);
    const urlChar = params.get('char');
    const urlAnim = params.get('anim');
    const urlEye = params.get('eye');
    const urlMouth = params.get('mouth');

    let initialFile = null;
    let initialName = null;

    if (urlChar && mysekaiCatalog) {
      for (const [uKey, list] of Object.entries(mysekaiCatalog)) {
        const match = list.find(item => item.code === urlChar);
        if (match) {
          activeMySekaiUnit = uKey;
          activeMySekaiCode = match.code;
          initialFile = match.file;
          initialName = match.name;
          break;
        }
      }
    }
    if (urlAnim) pendingUrlAnim = urlAnim;
    if (urlEye) currentMood = urlEye;
    if (urlMouth) currentMouth = urlMouth;

    renderMySekaiUnits();
    filterMySekaiList();
    if (initialFile && initialName) {
      loadMySekaiModel(initialFile, initialName);
    }
  });
}

function onWindowResizeMySekai() {
  const container = document.getElementById('canvas-container-mysekai');
  if (!container || !rendererMySekai) return;
  cameraMySekai.aspect = container.clientWidth / container.clientHeight;
  cameraMySekai.updateProjectionMatrix();
  rendererMySekai.setSize(container.clientWidth, container.clientHeight);
}

function loadMySekaiModel(filePath, displayName) {
  const emptyOverlay = document.getElementById('mysekai-empty-state');
  if (emptyOverlay) emptyOverlay.classList.add('hidden');
  const loader = new THREE.GLTFLoader();
  const rawPath = filePath.startsWith('models/') ? filePath : `models/${filePath}`;
  const actualPath = `${rawPath}?t=${Date.now()}`;
  currentMySekaiFile = rawPath;
  currentMySekaiName = displayName;
  const pathParts = actualPath.split('/');
  const fileNameWithExt = pathParts[pathParts.length - 1];
  activeMySekaiCode = fileNameWithExt.replace(/\.[^/.]+$/, "");
  eyeMaterial = null;
  mouthMaterial = null;

  loader.load(actualPath, (gltf) => {
    if (modelMySekai) {
      if (mixerMySekai) {
        mixerMySekai.stopAllAction();
        mixerMySekai = null;
      }
      sceneMySekai.remove(modelMySekai);
    }

    modelMySekai = gltf.scene;
    let totalVerts = 0;

    // Check for skeletal animations
    availableAnimationsMySekai = {};
    currentAnimNameMySekai = 'Idle';
    if (gltf.animations && gltf.animations.length > 0) {
      mixerMySekai = new THREE.AnimationMixer(modelMySekai);
      mixerMySekai.timeScale = animSpeed;
      gltf.animations.forEach((clip) => {
        availableAnimationsMySekai[clip.name] = mixerMySekai.clipAction(clip);
      });
      const targetAnim = (pendingUrlAnim && availableAnimationsMySekai[pendingUrlAnim])
        ? pendingUrlAnim
        : (availableAnimationsMySekai['Idle'] ? 'Idle' : gltf.animations[0].name);
      pendingUrlAnim = null;
      currentActionMySekai = availableAnimationsMySekai[targetAnim];
      currentAnimNameMySekai = currentActionMySekai.getClip().name;
      currentActionMySekai.play();
      currentActionMySekai.paused = isAnimPaused || !isBreathing;
      mixerMySekai.update(0);
      clockMySekai.start();
      console.log('[MySEKAI] Loaded', gltf.animations.length, 'skeletal animations. Playing default:', currentAnimNameMySekai);
    } else {
      pendingUrlAnim = null;
      mixerMySekai = null;
      currentActionMySekai = null;
    }
    updateAnimButtonsUI();
    updateTimelineUI();

    modelMySekai.traverse((node) => {
      if (node.isMesh) {
        totalVerts += node.geometry.attributes.position.count;
        if (!node.geometry.attributes.normal) {
          node.geometry.computeVertexNormals();
        }
        node.castShadow = true;
        node.receiveShadow = false;

        // Pure Color / Anime Flat Material (Unlit, Clean, 100% Texture Color)
        const origMap = node.material.map;
        if (origMap) {
          origMap.wrapS = THREE.RepeatWrapping;
          origMap.wrapT = THREE.RepeatWrapping;
        }
        node.material = new THREE.MeshBasicMaterial({
          map: origMap,
          skinning: !!node.isSkinnedMesh,
        });

        const meshName = (node.name || '').toLowerCase();
        const matName = ((node.material && node.material.name) || '').toLowerCase();

        if (meshName === 'face' || matName.includes('face') || matName.includes('eye')) {
          eyeMaterial = node.material;
        } else if (meshName === 'mouth' || matName.includes('mouth')) {
          mouthMaterial = node.material;
        }
      }
    });

    // Center on floor
    const box = new THREE.Box3().setFromObject(modelMySekai);
    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());

    modelMySekai.position.x = -center.x;
    modelMySekai.position.y = -box.min.y;
    modelMySekai.position.z = -center.z;
    baseMySekaiPosY = -box.min.y;

    sceneMySekai.add(modelMySekai);

    controlsMySekai.target.set(0, size.y * 0.55, 0);
    cameraMySekai.position.set(0, size.y * 0.6, size.y * 1.8);
    controlsMySekai.update();

    document.getElementById('poly-badge-mysekai').innerText = `${totalVerts.toLocaleString()} verts`;
    applyWarmthMySekai();
    updateAvailableExpressions();
    setMood(currentMood, false);
    setMouth(currentMouth, false);
  });
}

// ==========================================
// THREE.JS 3D ENGINE: LIVE 3D PV MODELS
// ==========================================
function initLive3DThree() {
  const container = document.getElementById('canvas-container-live3d');
  const width = container.clientWidth;
  const height = container.clientHeight;

  sceneLive3D = new THREE.Scene();
  sceneLive3D.background = new THREE.Color(0x0b0e17);

  cameraLive3D = new THREE.PerspectiveCamera(38, width / height, 0.05, 50);
  cameraLive3D.position.set(0, 0.7, 2.4);

  rendererLive3D = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  rendererLive3D.setSize(width, height);
  rendererLive3D.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  rendererLive3D.outputEncoding = THREE.sRGBEncoding;
  rendererLive3D.toneMapping = THREE.ACESFilmicToneMapping;
  rendererLive3D.toneMappingExposure = 1.0;
  rendererLive3D.shadowMap.enabled = true;
  container.appendChild(rendererLive3D.domElement);

  controlsLive3D = new THREE.OrbitControls(cameraLive3D, rendererLive3D.domElement);
  controlsLive3D.enableDamping = true;
  controlsLive3D.dampingFactor = 0.06;
  controlsLive3D.target.set(0, 0.6, 0);

  // Floor Shadow
  const shadowPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(3, 3),
    new THREE.ShadowMaterial({ opacity: 0.18 })
  );
  shadowPlane.rotation.x = -Math.PI / 2;
  shadowPlane.position.y = 0;
  shadowPlane.receiveShadow = true;
  sceneLive3D.add(shadowPlane);

  window.addEventListener('resize', onWindowResizeLive3D);
}

function onWindowResizeLive3D() {
  const container = document.getElementById('canvas-container-live3d');
  if (!container || !rendererLive3D) return;
  cameraLive3D.aspect = container.clientWidth / container.clientHeight;
  cameraLive3D.updateProjectionMatrix();
  rendererLive3D.setSize(container.clientWidth, container.clientHeight);
}

function loadLive3DModel(fileName, displayName) {
  const emptyOverlay = document.getElementById('live3d-empty-state');
  if (emptyOverlay) emptyOverlay.classList.add('hidden');
  const loader = new THREE.GLTFLoader();

  document.querySelectorAll('.live-btn').forEach(btn => {
    btn.className = 'live-btn w-full text-left p-2.5 rounded-xl border border-slate-800 bg-slate-900/40 flex items-center gap-3';
  });
  const activeBtn = Array.from(document.querySelectorAll('.live-btn')).find(b => b.innerText.includes(displayName.split(' ')[0]));
  if (activeBtn) {
    activeBtn.className = 'live-btn w-full text-left p-2.5 rounded-xl border border-indigo-500/50 bg-indigo-500/10 flex items-center gap-3';
  }

  loader.load(`models/${fileName}`, (gltf) => {
    if (modelLive3D) sceneLive3D.remove(modelLive3D);

    modelLive3D = gltf.scene;
    modelLive3D.traverse((node) => {
      if (node.isMesh) {
        node.castShadow = true;
        node.receiveShadow = false;
        node.material = new THREE.MeshBasicMaterial({
          map: node.material.map,
        });
      }
    });

    const box = new THREE.Box3().setFromObject(modelLive3D);
    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());

    modelLive3D.position.x = -center.x;
    modelLive3D.position.y = -box.min.y;
    modelLive3D.position.z = -center.z;

    sceneLive3D.add(modelLive3D);

    controlsLive3D.target.set(0, size.y * 0.55, 0);
    cameraLive3D.position.set(0, size.y * 0.6, size.y * 2.0);
    controlsLive3D.update();
  });
}

// ==========================================
// STAGE CONTROLS (BRIGHTNESS, WARMTH, CAMERA)
// ==========================================
function updateBrightness(val, target) {
  const v = parseFloat(val);
  if (target === 'mysekai' && rendererMySekai) {
    rendererMySekai.toneMappingExposure = v;
    document.getElementById('label-brightness-mysekai').innerText = `${v.toFixed(2)}x`;
  } else if (target === 'live3d' && rendererLive3D) {
    rendererLive3D.toneMappingExposure = v;
  }
}

function updateWarmth(val, target) {
  warmthMySekai = parseInt(val);
  const label = document.getElementById('label-warmth-mysekai');
  if (warmthMySekai === 0) label.innerText = 'Neutral';
  else if (warmthMySekai > 0) label.innerText = `Warm +${warmthMySekai}`;
  else label.innerText = `Cool ${warmthMySekai}`;
  applyWarmthMySekai();
}

function applyWarmthMySekai() {
  if (!modelMySekai) return;
  // Adjust color tint
  const r = 1.0 + (warmthMySekai > 0 ? warmthMySekai * 0.005 : 0);
  const g = 1.0;
  const b = 1.0 + (warmthMySekai < 0 ? -warmthMySekai * 0.005 : -warmthMySekai * 0.003);
  modelMySekai.traverse((node) => {
    if (node.isMesh && node.material) {
      node.material.color.setRGB(r, g, Math.max(0.7, b));
    }
  });
}

function setBackgroundColor(hex, target) {
  if (target === 'mysekai' && sceneMySekai) {
    sceneMySekai.background = new THREE.Color(hex);
  } else if (target === 'live3d' && sceneLive3D) {
    sceneLive3D.background = new THREE.Color(hex);
  }
}

function setCameraAngle(angle, target) {
  const model = target === 'mysekai' ? modelMySekai : modelLive3D;
  const camera = target === 'mysekai' ? cameraMySekai : cameraLive3D;
  const controls = target === 'mysekai' ? controlsMySekai : controlsLive3D;
  if (!model) return;

  const box = new THREE.Box3().setFromObject(model);
  const size = box.getSize(new THREE.Vector3());
  const cy = size.y * 0.55;
  const dist = size.y * 1.8;

  if (angle === 'front') {
    camera.position.set(0, cy, dist);
    controls.target.set(0, cy, 0);
  } else if (angle === 'left') {
    camera.position.set(-dist, cy, 0);
    controls.target.set(0, cy, 0);
  } else if (angle === 'right') {
    camera.position.set(dist, cy, 0);
    controls.target.set(0, cy, 0);
  } else if (angle === 'back') {
    camera.position.set(0, cy, -dist);
    controls.target.set(0, cy, 0);
  } else if (angle === 'face') {
    const headY = size.y * 0.75;
    camera.position.set(0, headY, size.y * 1.1);
    controls.target.set(0, headY, 0);
  }
  controls.update();
}

function toggleTurntable(enabled, target) {
  if (target === 'mysekai') isTurntableMySekai = enabled;
  else if (target === 'live3d') isTurntableLive3D = enabled;
}

function toggleWireframe(enabled, target) {
  const model = target === 'mysekai' ? modelMySekai : modelLive3D;
  if (!model) return;
  model.traverse((node) => {
    if (node.isMesh) node.material.wireframe = enabled;
  });
}

function takeSnapshot(target) {
  const renderer = target === 'mysekai' ? rendererMySekai : rendererLive3D;
  const scene = target === 'mysekai' ? sceneMySekai : sceneLive3D;
  const camera = target === 'mysekai' ? cameraMySekai : cameraLive3D;
  if (!renderer || !scene || !camera) return;

  renderer.render(scene, camera);
  const dataURL = renderer.domElement.toDataURL('image/png');
  const link = document.createElement('a');
  link.download = `SekaiStudio_${target}_${Date.now()}.png`;
  link.href = dataURL;
  link.click();
}

function downloadCurrentGLB() {
  const link = document.createElement('a');
  link.href = currentMySekaiFile;
  link.download = `${currentMySekaiName.replace(/\s+/g, '_')}_Chibi_MySEKAI.glb`;
  link.click();
}
