with open('web_viewer/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Revert UI
import re
ui_pattern = r'<!-- Anime Outline / Line Art Shader Controls[\s\S]*?</div>\s*</div>\s*</div>'
# Let's check exact UI section
target_ui = '''          <!-- Color Warmth / Anime Tint Slider -->
          <div class="space-y-1 pt-1">
            <div class="flex justify-between text-xs">
              <span class="text-slate-300 font-medium">Anime Warmth Tint</span>
              <span id="label-warmth-mysekai" class="font-mono text-pink-400">Neutral</span>
            </div>
            <input type="range" id="slider-warmth-mysekai" min="-30" max="30" step="1" value="0" oninput="updateWarmth(this.value, 'mysekai')"
                   class="w-full h-1.5 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-pink-500">
          </div>'''

# Find from "<!-- Color Warmth" up to "<!-- LIVING CHIBI"
m = re.search(r'(<!-- Color Warmth / Anime Tint Slider -->[\s\S]*?)<!-- LIVING CHIBI', content)
if m:
    content = content.replace(m.group(1), target_ui + '\n        </div>\n\n        ')
    print("UI reverted!")
else:
    print("Warning: UI block not matched!")

# 2. Revert JS in loadMySekaiModel
content = content.replace('applyWarmthMySekai();\n        applyOutlineShader(modelMySekai);', 'applyWarmthMySekai();')
print("loadMySekaiModel reverted!")

# 3. Revert JS functions
js_block_pattern = r'let isOutlineEnabled = true;[\s\S]*?function setOutlineColor\(hexColor\)\s*\{[\s\S]*?\}\n'
content = re.sub(js_block_pattern, '', content)
print("JS functions reverted!")

with open('web_viewer/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Reverted web_viewer/index.html to clean pristine pure anime state!")
