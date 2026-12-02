import os
import re
import json
import hashlib
import subprocess
import time
import argparse
import UnityPy

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4: return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))): payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

def clean_filename(s: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', '_', s).strip()

def get_unit_from_characters(char_ids):
    for c in char_ids:
        if 17 <= c <= 20: return 'Nightcord_25ji'
        elif 1 <= c <= 4: return 'Leo_need'
        elif 5 <= c <= 8: return 'More_More_Jump'
        elif 9 <= c <= 12: return 'Vivid_Bad_Squad'
        elif 13 <= c <= 16: return 'Wonderlands_Showtime'
    return None

def build_manifest():
    with open('musics_metadata.json', 'r', encoding='utf-8') as f:
        musics = {m['id']: m for m in json.load(f)}

    with open('music_vocals_metadata.json', 'r', encoding='utf-8') as f:
        vocals = json.load(f)

    with open('files_list.txt', 'r', encoding='utf-8') as f:
        files_map = {line.strip().split('/')[-1]: line.strip() for line in f if line.strip()}

    unit_vocals = {}
    for v in vocals:
        if v.get('musicVocalType') == 'sekai':
            unit_vocals[v['musicId']] = v

    items = []
    for mid in range(1, 1000):
        mv_bname = f"live/2dmode/sekai_mv/{mid:04d}"
        h_mv = hashlib.md5(mv_bname.encode()).hexdigest()
        if h_mv not in files_map:
            continue
        mv_remote = files_map[h_mv]

        v_info = unit_vocals.get(mid)
        if not v_info:
            continue
        chars = [c.get('characterId') for c in v_info.get('characters', [])]
        unit = get_unit_from_characters(chars)
        if not unit:
            continue

        title = musics.get(mid, {}).get('title', f'Song_{mid}')

        audio_remote = None
        cand_names = []
        if v_info.get('assetbundleName'):
            ab = v_info['assetbundleName']
            cand_names.extend([f"se_{ab}", f"cl_{ab}"])
        for p in ['se', 'cl']:
            for v_idx in ['01', '02', '03']:
                cand_names.append(f"{p}_{mid:04d}_{v_idx}")

        for cand in cand_names:
            bname = f"music/long/{cand}"
            h_a = hashlib.md5(bname.encode()).hexdigest()
            if h_a in files_map:
                audio_remote = files_map[h_a]
                break

        if audio_remote:
            items.append({
                'id': mid,
                'title': title,
                'unit': unit,
                'mv_remote': mv_remote,
                'audio_remote': audio_remote
            })

    # Sort: Nightcord first, then other units, then by id
    unit_priority = {'Nightcord_25ji': 1, 'Leo_need': 2, 'More_More_Jump': 3, 'Vivid_Bad_Squad': 4, 'Wonderlands_Showtime': 5}
    items.sort(key=lambda x: (unit_priority.get(x['unit'], 99), x['id']))
    return items

def process_song(item, out_dir, temp_dir):
    mid = item['id']
    title = clean_filename(item['title'])
    unit = item['unit']
    unit_folder = os.path.join(out_dir, unit)
    os.makedirs(unit_folder, exist_ok=True)

    final_mp4 = os.path.join(unit_folder, f"[{mid:04d}] {title}.mp4")
    if os.path.exists(final_mp4) and os.path.getsize(final_mp4) > 1024 * 1024:
        print(f"  [{unit}] [{mid:04d}] {title} already exists. Skipping.")
        return True

    temp_mv = os.path.join(temp_dir, f"mv_{mid}.bundle")
    temp_audio = os.path.join(temp_dir, f"audio_{mid}.bundle")
    temp_usm = os.path.join(temp_dir, f"{mid}.usm")
    temp_hca = os.path.join(temp_dir, f"{mid}.hca")

    try:
        # 1. Pull MV bundle
        subprocess.run([ADB, 'pull', item['mv_remote'], temp_mv], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not os.path.exists(temp_mv):
            print(f"  [!] Failed to pull MV for [{mid:04d}] {title}")
            return False

        # Extract USM
        with open(temp_mv, 'rb') as fp: clean = deobfuscate(fp.read())
        env_mv = UnityPy.load(clean)
        usm_extracted = False
        for o in env_mv.objects:
            if o.type.name == 'TextAsset':
                r = o.reader
                r.Position = o.byte_start
                name = r.read_aligned_string()
                raw = r.read_byte_array()
                if raw.startswith(b'CRID'):
                    with open(temp_usm, 'wb') as out_f: out_f.write(raw)
                    usm_extracted = True
                    break
        if not usm_extracted:
            print(f"  [!] USM not found in MV bundle for [{mid:04d}] {title}")
            return False

        # 2. Pull Audio bundle
        subprocess.run([ADB, 'pull', item['audio_remote'], temp_audio], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not os.path.exists(temp_audio):
            print(f"  [!] Failed to pull Audio for [{mid:04d}] {title}")
            return False

        # Extract HCA
        with open(temp_audio, 'rb') as fp: clean = deobfuscate(fp.read())
        env_a = UnityPy.load(clean)
        hca_extracted = False
        for o in env_a.objects:
            if o.type.name == 'TextAsset':
                r = o.reader
                r.Position = o.byte_start
                name = r.read_aligned_string()
                raw = r.read_byte_array()
                pos = raw.find(b'HCA')
                if pos != -1:
                    with open(temp_hca, 'wb') as out_f: out_f.write(raw[pos:])
                    hca_extracted = True
                    break
        if not hca_extracted:
            print(f"  [!] HCA not found in Audio bundle for [{mid:04d}] {title}")
            return False

        # 3. Merge with ffmpeg
        cmd = [
            'ffmpeg', '-y',
            '-i', temp_usm,
            '-i', temp_hca,
            '-c:v', 'copy',
            '-c:a', 'aac',
            '-b:a', '192k',
            final_mp4
        ]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode == 0 and os.path.exists(final_mp4) and os.path.getsize(final_mp4) > 1024 * 1024:
            size_mb = os.path.getsize(final_mp4) / (1024 * 1024)
            print(f"  [+] [{unit}] [{mid:04d}] {title} -> {size_mb:.1f} MB [SUCCESS]")
            return True
        else:
            print(f"  [!] ffmpeg failed for [{mid:04d}] {title}")
            return False

    finally:
        for fpath in [temp_mv, temp_audio, temp_usm, temp_hca]:
            if os.path.exists(fpath):
                try: os.remove(fpath)
                except: pass

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="PJSK 2D MV Extractor")
    parser.add_argument('--unit', type=str, default=None, help="Filter by unit (e.g. Nightcord_25ji)")
    parser.add_argument('--limit', type=int, default=None, help="Limit number of songs to process")
    args = parser.parse_args()

    out_base = r"output/2d_mv"
    temp_dir = r"temp_mv_work"
    os.makedirs(out_base, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)

    manifest = build_manifest()
    if args.unit:
        manifest = [item for item in manifest if item['unit'].lower() == args.unit.lower()]
    if args.limit:
        manifest = manifest[:args.limit]

    print(f"Processing {len(manifest)} Unit 2D MVs (Starting with Nightcord)...")
    start_time = time.time()
    success_count = 0

    for idx, item in enumerate(manifest, 1):
        print(f"({idx}/{len(manifest)}) [{item['unit']}] Starting [{item['id']:04d}] {item['title']}...")
        if process_song(item, out_base, temp_dir):
            success_count += 1

    elapsed = time.time() - start_time
    print(f"\n[DONE] Completed {success_count}/{len(manifest)} MVs in {elapsed:.1f}s.")
