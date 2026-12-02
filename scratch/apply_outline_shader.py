import re

with open('web_viewer/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add UI HTML controls
target_ui = '''          <!-- Color Warmth / Anime Tint Slider -->
          <div class="space-y-1 pt-1">
            <div class="flex justify-between text-xs">
              <span class="text-slate-300 font-medium">Anime Warmth Tint</span>
              <span id="label-warmth-mysekai" class="font-mono text-pink-400">Neutral</span>
            </div>
            <input type="range" id="slider-warmth-mysekai" min="-30" max="30" step="1" value="0" oninput="updateWarmth(this.value, 'mysekai')"
                   class="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-pink-500">
          </div>'''

replacement_ui = '''          <!-- Color Warmth / Anime Tint Slider -->
          <div class="space-y-1 pt-1">
            <div class="flex justify-between text-xs">
              <span class="text-slate-300 font-medium">Anime Warmth Tint</span>
              <span id="label-warmth-mysekai" class="font-mono text-pink-400">Neutral</span>
            </div>
            <input type="range" id="slider-warmth-mysekai" min="-30" max="30" step="1" value="0" oninput="updateWarmth(this.value, 'mysekai')"
                   class="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-pink-500">
          </div>

          <!-- Anime Outline / Line Art Shader Controls -->
          <div class="space-y-2 pt-2 border-t border-slate-800/60">
            <div class="flex items-center justify-between">
              <label class="text-xs font-medium text-slate-300 flex items-center gap-1.5">
                <i data-lucide="pen-tool" class="w-3.5 h-3.5 text-indigo-400"></i>
                Anime Line Art (Outline)
              </label>
              <input type="checkbox" id="check-outline-mysekai" checked onchange="toggleOutline(this.checked)"
                     class="w-4 h-4 rounded bg-slate-800 border-slate-700 text-indigo-600 focus:ring-0 cursor-pointer">
            </div>
            <div class="space-y-1" id="outline-settings-container">
              <div class="flex justify-between text-xs">
                <span class="text-slate-400 text-[11px]">Outline Thickness</span>
                <span id="label-outline-thickness" class="font-mono text-indigo-400 text-[11px]">2.8px</span>
              </div>
              <input type="range" id="slider-outline-thickness" min="0.0008" max="0.0070" step="0.0002" value="0.0028" oninput="updateOutlineThickness(this.value)"
                     class="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500">
              <div class="flex items-center justify-between pt-1">
                <span class="text-slate-400 text-[10px]">Ink Color:</span>
                <div class="flex items-center gap-1.5">
                  <button onclick="setOutlineColor('#121118')" class="w-4 h-4 rounded-full bg-[#121118] border border-slate-600 hover:scale-110 transition-transform" title="Anime Dark Ink"></button>
                  <button onclick="setOutlineColor('#000000')" class="w-4 h-4 rounded-full bg-[#000000] border border-slate-600 hover:scale-110 transition-transform" title="Jet Black"></button>
                  <button onclick="setOutlineColor('#2c223b')" class="w-4 h-4 rounded-full bg-[#2c223b] border border-purple-500/50 hover:scale-110 transition-transform" title="Deep Indigo"></button>
                  <button onclick="setOutlineColor('#36221d')" class="w-4 h-4 rounded-full bg-[#36221d] border border-amber-800/50 hover:scale-110 transition-transform" title="Warm Manga Brown"></button>
                </div>
              </div>
            </div>
          </div>'''

if target_ui in content:
    content = content.replace(target_ui, replacement_ui)
    print("UI controls replaced successfully!")
else:
    print("Warning: target_ui not found!")

# 2. Add JavaScript Functions
js_target = "let isTurntableMySekai = false;"
js_addition = """let isTurntableMySekai = false;
    let isOutlineEnabled = true;
    let outlineThicknessValue = 0.0028;
    let outlineColorValue = new THREE.Color(0x121118);
    let outlineMaterial = null;

    function getOutlineMaterial() {
      if (!outlineMaterial) {
        outlineMaterial = new THREE.ShaderMaterial({
          vertexShader: `
            uniform float outlineThickness;
            void main() {
              vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
              vec3 transformedNormal = normalize(normalMatrix * normal);
              mvPosition.xyz += transformedNormal * outlineThickness;
              gl_Position = projectionMatrix * mvPosition;
            }
          `,
          fragmentShader: `
            uniform vec3 outlineColor;
            void main() {
              gl_FragColor = vec4(outlineColor, 1.0);
            }
          `,
          uniforms: {
            outlineThickness: { value: outlineThicknessValue },
            outlineColor: { value: outlineColorValue }
          },
          side: THREE.BackSide,
          depthTest: true,
          depthWrite: true
        });
        outlineMaterial.polygonOffset = true;
        outlineMaterial.polygonOffsetFactor = 1.0;
        outlineMaterial.polygonOffsetUnits = 1.0;
      }
      return outlineMaterial;
    }

    function applyOutlineShader(model) {
      if (!model) return;
      const mat = getOutlineMaterial();
      mat.uniforms.outlineThickness.value = outlineThicknessValue;
      mat.uniforms.outlineColor.value = outlineColorValue;

      model.traverse((node) => {
        if (node.isMesh && (node.name.toLowerCase() === 'body' || node.name.toLowerCase() === 'mesh_0')) {
          let existingOutline = node.getObjectByName('anime_outline_mesh');
          if (existingOutline) {
            node.remove(existingOutline);
            if (existingOutline.geometry) existingOutline.geometry.dispose();
          }

          if (isOutlineEnabled) {
            const outlineGeom = node.geometry.clone();
            if (!outlineGeom.attributes.normal) {
              outlineGeom.computeVertexNormals();
            }
            const outlineMesh = new THREE.Mesh(outlineGeom, mat);
            outlineMesh.name = 'anime_outline_mesh';
            node.add(outlineMesh);
          }
        }
      });
    }

    function toggleOutline(enabled) {
      isOutlineEnabled = enabled;
      const container = document.getElementById('outline-settings-container');
      if (container) {
        container.style.opacity = enabled ? '1' : '0.4';
        container.style.pointerEvents = enabled ? 'auto' : 'none';
      }
      if (modelMySekai) {
        applyOutlineShader(modelMySekai);
      }
    }

    function updateOutlineThickness(val) {
      outlineThicknessValue = parseFloat(val);
      const label = document.getElementById('label-outline-thickness');
      if (label) label.innerText = `${(outlineThicknessValue * 1000).toFixed(1)}px`;
      if (outlineMaterial && outlineMaterial.uniforms) {
        outlineMaterial.uniforms.outlineThickness.value = outlineThicknessValue;
      }
    }

    function setOutlineColor(hexColor) {
      outlineColorValue = new THREE.Color(hexColor);
      if (outlineMaterial && outlineMaterial.uniforms) {
        outlineMaterial.uniforms.outlineColor.value = outlineColorValue;
      }
    }
"""

if js_target in content:
    content = content.replace(js_target, js_addition, 1)
    print("JS logic added successfully!")
else:
    print("Warning: js_target not found!")

# 3. Call applyOutlineShader in loadMySekaiModel
load_call_target = "applyWarmthMySekai();\n        updateAvailableExpressions();"
load_call_replacement = "applyWarmthMySekai();\n        applyOutlineShader(modelMySekai);\n        updateAvailableExpressions();"

if load_call_target in content:
    content = content.replace(load_call_target, load_call_replacement, 1)
    print("loadMySekaiModel call added successfully!")
else:
    print("Warning: load_call_target not found!")

with open('web_viewer/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Updated web_viewer/index.html!")
