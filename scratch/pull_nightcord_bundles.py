import subprocess
import os

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"

targets = {
    'mafuyu': ('118', 'Mafuyu_Asahina', 'com.sega.pjsekai/files/data/efa8/d4f83f879aee29e3064040ec16c91d1b'),
    'ena': ('119', 'Ena_Shinonome', 'com.sega.pjsekai/files/data/efa8/5c7c1f558c501073e9696057d047e933'),
    'mizuki': ('120', 'Mizuki_Akiyama', 'com.sega.pjsekai/files/data/efa8/5daf69c73850ab48a29b89233e3a9775'),
    'miku25': ('131', 'Hatsune_Miku_25ji', 'com.sega.pjsekai/files/data/efa8/1c707c41643cf2cd5555f1e7a448cce3')
}

for k, (cid, name, remote_rel) in targets.items():
    remote = f"/sdcard/Android/data/{remote_rel}"
    local = f"temp_{k}.bundle"
    print(f"Pulling {name} ({remote})...")
    res = subprocess.run([ADB, "pull", remote, local], capture_output=True, text=True)
    if os.path.exists(local):
        print(f"  Success: {local} ({os.path.getsize(local)} bytes)")
    else:
        print(f"  Failed to pull {name}: {res.stderr}")
