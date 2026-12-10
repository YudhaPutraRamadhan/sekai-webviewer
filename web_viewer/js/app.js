// Main render loop & application bootstrap
lucide.createIcons();

// ==========================================
function animate() {
  requestAnimationFrame(animate);
  if (document.hidden) return;

  frameCount++;
  const now = performance.now();
  if (now - lastTime >= 1000) {
    const fps = Math.round((frameCount * 1000) / (now - lastTime));
    fpsBadge.innerHTML = `<span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span> ${fps} FPS`;
    frameCount = 0;
    lastTime = now;
  }

  // MySEKAI Chibi Render & Living Animations (skip GPU render when no model loaded)
  if (currentSection === 'mysekai' && rendererMySekai && sceneMySekai && cameraMySekai && modelMySekai) {
    if (modelMySekai) {
      // 0. Update Skeletal Animation Mixer
      if (mixerMySekai) {
        const delta = Math.min(clockMySekai.getDelta(), 0.1);
        mixerMySekai.update(delta);
        if (!isAnimPaused) {
          updateTimelineUI();
        }
      }

      // 1. Turntable Rotation
      if (isTurntableMySekai) {
        modelMySekai.rotation.y += 0.008;
      }

      // 2. Idle Breathing & Organic Weight Sway
      if (isBreathing) {
        // Apply synthetic scaling only if no skeletal animation is loaded
        if (!mixerMySekai) {
          const breath = Math.sin(now * 0.0022);
          modelMySekai.scale.y = 1.0 + breath * 0.012;
          modelMySekai.scale.x = 1.0 - breath * 0.005;
          modelMySekai.scale.z = 1.0 + breath * 0.008;
          modelMySekai.position.y = baseMySekaiPosY + (breath + 1) * 0.003;
        }

        if (!isTurntableMySekai) {
          const swayZ = Math.sin(now * 0.0011) * 0.015;
          const swayY = Math.sin(now * 0.0007) * 0.012;
          modelMySekai.rotation.z = THREE.MathUtils.lerp(modelMySekai.rotation.z, swayZ, 0.05);

          if (!isLookAtCursor) {
            modelMySekai.rotation.y = THREE.MathUtils.lerp(modelMySekai.rotation.y, swayY, 0.05);
            modelMySekai.rotation.x = THREE.MathUtils.lerp(modelMySekai.rotation.x, 0, 0.05);
          }
        }
      } else {
        if (!isTurntableMySekai && !isLookAtCursor) {
          modelMySekai.rotation.x = THREE.MathUtils.lerp(modelMySekai.rotation.x, 0, 0.05);
          modelMySekai.rotation.y = THREE.MathUtils.lerp(modelMySekai.rotation.y, 0, 0.05);
          modelMySekai.rotation.z = THREE.MathUtils.lerp(modelMySekai.rotation.z, 0, 0.05);
        }
      }

      // 3. Look-at-cursor (Natural 3D Body & Head Orientation)
      if (isLookAtCursor && !isTurntableMySekai) {
        // Smooth 3D tilt towards cursor (no eye texture shift!)
        const targetRotY = mousePos.x * 0.22;
        const targetRotX = mousePos.y * 0.12;
        modelMySekai.rotation.y = THREE.MathUtils.lerp(modelMySekai.rotation.y, targetRotY, 0.05);
        modelMySekai.rotation.x = THREE.MathUtils.lerp(modelMySekai.rotation.x, targetRotX, 0.05);
      }

      // 4. Auto-Blinking Animation & Expression Stability
      if (eyeMaterial && eyeMaterial.map) {
        const baseOff = getMoodOffsets(currentMood);

        if (isOpenEyeMood(currentMood) && isAutoBlink) {
          if (nextBlinkTime === 0) nextBlinkTime = now + 5000;

          if (!isBlinking && now > nextBlinkTime) {
            isBlinking = true;
            blinkStartTime = now;
          }

          if (isBlinking) {
            const elapsed = now - blinkStartTime;
            if (elapsed < 35) {
              // Stage 1: Half-closed eyelid
              const halfOff = getHalfBlinkOffset();
              eyeMaterial.map.offset.y = halfOff.y;
              eyeMaterial.map.offset.x = halfOff.x;
            } else if (elapsed < 110) {
              // Stage 2: Dynamic fully closed eye line
              const closedOff = getMoodOffsets('tidur');
              eyeMaterial.map.offset.y = closedOff.y;
              eyeMaterial.map.offset.x = closedOff.x;
            } else if (elapsed < 90) {
              // Stage 3: Half-closed eyelid
              const halfOff = getHalfBlinkOffset();
              eyeMaterial.map.offset.y = halfOff.y;
              eyeMaterial.map.offset.x = halfOff.x;
            } else {
              // Stage 4: Restored to active open mood
              eyeMaterial.map.offset.y = baseOff.y;
              eyeMaterial.map.offset.x = baseOff.x;
              isBlinking = false;
              nextBlinkTime = now + 5000; // precisely 5 seconds interval
            }
          } else {
            eyeMaterial.map.offset.y = baseOff.y;
            eyeMaterial.map.offset.x = baseOff.x;
          }
        } else {
          isBlinking = false;
          eyeMaterial.map.offset.y = baseOff.y;
          eyeMaterial.map.offset.x = baseOff.x;
        }
      }
    }

    controlsMySekai.update();
    rendererMySekai.render(sceneMySekai, cameraMySekai);
  }

  // Live 3D Render (skip GPU render when no model loaded)
  if (currentSection === 'live3d' && rendererLive3D && sceneLive3D && cameraLive3D && modelLive3D) {
    if (isTurntableLive3D) modelLive3D.rotation.y += 0.008;
    controlsLive3D.update();
    rendererLive3D.render(sceneLive3D, cameraLive3D);
  }
}

// Startup
window.addEventListener('DOMContentLoaded', () => {
  initMySekaiThree();
  if (typeof initMusicPlayer === 'function') initMusicPlayer();
  const params = new URLSearchParams(window.location.search);
  const urlSec = params.get('section');
  if (urlSec === 'live2d' || params.get('model')) {
    if (typeof switchSection === 'function') switchSection('live2d');
  }
  animate();
});
