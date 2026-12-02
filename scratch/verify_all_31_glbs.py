import glob
import json
import os
import struct

glb_files = glob.glob(r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI\*\*.glb")
# Filter out static backups
active_glbs = [g for g in glb_files if not g.endswith("_static_backup.glb")]

print(f"Total active Chibi GLB files found: {len(active_glbs)}")

ok_count = 0
failed = []

for p in sorted(active_glbs):
    unit = os.path.basename(os.path.dirname(p))
    fname = os.path.basename(p)
    size = os.path.getsize(p)
    
    with open(p, 'rb') as f:
        magic, ver, length = struct.unpack('<4sII', f.read(12))
        cl, ct = struct.unpack('<II', f.read(8))
        j = json.loads(f.read(cl))
        
    anims = [a.get('name') for a in j.get('animations', [])]
    skins = len(j.get('skins', []))
    
    is_valid = skins >= 1 and 'Idle' in anims and 'TPose' in anims
    if is_valid:
        ok_count += 1
    else:
        failed.append((fname, skins, anims))
        
    print(f"[{unit:20s}] {fname:28s} | size: {size/1024/1024:.2f} MB | skins: {skins} | anims: {anims} -> {'PASS' if is_valid else 'FAIL'}")

print(f"\n==========================================")
print(f"FINAL RESULT: {ok_count} / {len(active_glbs)} CHARACTERS FULLY RIGGED & ANIMATED!")
if failed:
    print(f"Failed models: {failed}")
