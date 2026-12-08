import argparse
import hashlib
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
import UnityPy

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
VGMSTREAM = os.path.join("scratch", "tools", "vgmstream", "vgmstream-cli.exe")
MUSIC_DIR = os.path.join("output", "Audio", "Music")
JACKET_DIR = os.path.join("output", "Audio", "Jackets")
CATALOG_PATH = os.path.join("web_viewer", "music_catalog.json")

def infer_unit(vocal_obj):
    for c in vocal_obj.get("characters", []):
        cid = c.get("characterId", 0)
        if 1 <= cid <= 4:
            return "Leo_need"
        if 5 <= cid <= 8:
            return "More_More_Jump"
        if 9 <= cid <= 12:
            return "Vivid_Bad_Squad"
        if 13 <= cid <= 16:
            return "Wonderlands_Showtime"
        if 17 <= cid <= 20:
            return "Nightcord_25ji"
    return "Virtual_Singer"

UnityPy.config.FALLBACK_UNITY_VERSION = "2020.3.34f1"
XOR_MASK = b"\xff\xff\xff\xff\xff\x00\x00\x00"


def deobfuscate(data: bytes) -> bytes:
    if len(data) < 4:
        return data
    payload = bytearray(data[4:])
    for i in range(min(128, len(payload))):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)


def load_files_map():
    with open("files_list.txt", "r", encoding="utf-8", errors="ignore") as f:
        return {line.strip().split("/")[-1]: line.strip() for line in f if line.strip()}


def extract_acb_from_bundle(bundle_path: str, out_acb: str) -> bool:
    with open(bundle_path, "rb") as f:
        env = UnityPy.load(deobfuscate(f.read()))
    for obj in env.objects:
        if obj.type.name == "TextAsset":
            data = obj.read()
            raw = (
                bytes(data.m_Script.encode("utf-8", "surrogateescape"))
                if isinstance(data.m_Script, str)
                else bytes(data.m_Script)
            )
            with open(out_acb, "wb") as out:
                out.write(raw)
            return True
    return False


def extract_jacket_from_bundle(bundle_path: str, out_png: str) -> bool:
    with open(bundle_path, "rb") as f:
        env = UnityPy.load(deobfuscate(f.read()))
    for obj in env.objects:
        if obj.type.name == "Texture2D":
            data = obj.read()
            data.image.save(out_png)
            return True
    return False


def decode_audio_worker(tmp_aud_b: str, tmp_acb: str, tmp_wav: str, mp3_path: str):
    try:
        if extract_acb_from_bundle(tmp_aud_b, tmp_acb):
            subprocess.run([VGMSTREAM, "-o", tmp_wav, tmp_acb], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["ffmpeg", "-y", "-i", tmp_wav, "-b:a", "192k", mp3_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"WARN decode failed {mp3_path}: {e}", flush=True)
    finally:
        for tmp in (tmp_aud_b, tmp_acb, tmp_wav):
            if os.path.exists(tmp):
                os.remove(tmp)


def main():
    parser = argparse.ArgumentParser(description="Extract main-version Project SEKAI music and jackets.")
    parser.add_argument("--limit", type=int, default=0, help="Max number of songs to extract (0 = all).")
    parser.add_argument("--mode", choices=["short", "long"], default="long", help="Audio bundle length (short or long).")
    parser.add_argument("--workers", type=int, default=4, help="Parallel audio decode workers.")
    args = parser.parse_args()

    os.makedirs(MUSIC_DIR, exist_ok=True)
    os.makedirs(JACKET_DIR, exist_ok=True)
    fmap = load_files_map()

    with open("musics_metadata.json", "r", encoding="utf-8") as f:
        musics = {m["id"]: m for m in json.load(f)}
    with open("music_vocals_metadata.json", "r", encoding="utf-8") as f:
        vocals = json.load(f)

    # Keep only 1 main/original version per song (prefer sekai, else original_song)
    by_music = {}
    for v in vocals:
        vt = v.get("musicVocalType")
        if vt in ("sekai", "original_song"):
            by_music.setdefault(v["musicId"], {})[vt] = v

    targets = []
    for mid in sorted(by_music):
        m = musics.get(mid)
        if not m:
            continue
        v = by_music[mid].get("sekai") or by_music[mid].get("original_song")
        ab = v["assetbundleName"]
        jb = m["assetbundleName"]
        h_aud = hashlib.md5(f"music/{args.mode}/{ab}".encode()).hexdigest()
        h_jac = hashlib.md5(f"music/jacket/{jb}".encode()).hexdigest()
        if h_aud in fmap and h_jac in fmap:
            targets.append((mid, m, v, ab, jb, h_aud, h_jac))
        if args.limit > 0 and len(targets) >= args.limit:
            break

    print(f"Total target songs ({args.mode}): {len(targets)}", flush=True)
    futures = []
    entries = []

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for idx, (mid, m, v, ab, jb, h_aud, h_jac) in enumerate(targets, 1):
            mp3_name = f"{mid:03d}_{ab}_{args.mode}.mp3"
            png_name = f"{jb}.png"
            mp3_path = os.path.join(MUSIC_DIR, mp3_name)
            png_path = os.path.join(JACKET_DIR, png_name)

            tmp_aud_b = os.path.join("scratch", f"temp_aud_{ab}.bundle")
            tmp_jac_b = os.path.join("scratch", f"temp_jac_{jb}.bundle")
            tmp_acb = os.path.join("scratch", f"temp_{ab}.acb")
            tmp_wav = os.path.join("scratch", f"temp_{ab}.wav")

            if not os.path.exists(png_path):
                try:
                    subprocess.run([ADB, "pull", fmap[h_jac], tmp_jac_b], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    extract_jacket_from_bundle(tmp_jac_b, png_path)
                except Exception as e:
                    print(f"WARN jacket failed {jb}: {e}", flush=True)
                finally:
                    if os.path.exists(tmp_jac_b):
                        os.remove(tmp_jac_b)

            if not os.path.exists(mp3_path):
                try:
                    subprocess.run([ADB, "pull", fmap[h_aud], tmp_aud_b], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    fut = pool.submit(decode_audio_worker, tmp_aud_b, tmp_acb, tmp_wav, mp3_path)
                    futures.append(fut)
                except Exception as e:
                    print(f"WARN pull failed {ab}: {e}", flush=True)
                    if os.path.exists(tmp_aud_b):
                        os.remove(tmp_aud_b)

            entries.append((mid, m, v, mp3_name, png_name, mp3_path, png_path))
            if idx % 25 == 0 or idx == len(targets):
                print(f"Queued/pulled {idx}/{len(targets)}...", flush=True)

        for fut in futures:
            fut.result()

    catalog_tracks = []
    for mid, m, v, mp3_name, png_name, mp3_path, png_path in entries:
        if os.path.exists(mp3_path):
            catalog_tracks.append({
                "id": mid,
                "title": m.get("title", f"Track {mid}"),
                "composer": m.get("composer", ""),
                "unit": infer_unit(v),
                "publishedAt": m.get("publishedAt", 0),
                "vocalType": v.get("musicVocalType", ""),
                "audio": f"../output/Audio/Music/{mp3_name}",
                "jacket": f"../output/Audio/Jackets/{png_name}" if os.path.exists(png_path) else "",
            })

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump({"tracks": catalog_tracks}, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(catalog_tracks)} tracks to {CATALOG_PATH}", flush=True)


if __name__ == "__main__":
    main()
