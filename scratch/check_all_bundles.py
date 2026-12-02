import json
import subprocess

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"

with open("mesh_bundles_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

mysekai_models = [d for d in manifest if "mysekai/character" in d.get("bundle_name", "")]
print(f"Total MySEKAI character models in manifest: {len(mysekai_models)}")

# Check if ADB sees them
available_count = 0
missing = []

for item in mysekai_models:
    b_name = item['bundle_name']
    remote = f"/sdcard/Android/data/{item['file']}"
    res = subprocess.run([ADB, "shell", "ls", "-l", remote], capture_output=True, text=True)
    if "No such file" not in res.stdout and len(res.stdout.strip()) > 0:
        available_count += 1
    else:
        missing.append((b_name, remote))

print(f"Available on BlueStacks: {available_count} / {len(mysekai_models)}")
if missing:
    print(f"Missing count: {len(missing)}")
    for m in missing[:5]:
        print("  Missing:", m)
