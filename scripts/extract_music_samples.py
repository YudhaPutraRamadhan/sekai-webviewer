import argparse
import hashlib
import json
import os
import subprocess
import UnityPy

ADB = r"C:\Program Files\BlueStacks_nxt\HD-Adb.exe"
VGMSTREAM = os.path.join("scratch", "tools", "vgmstream", "vgmstream-cli.exe")
OUT_DIR = os.path.join("output", "Audio", "Music")
CATALOG_PATH = os.path.join("web_viewer", "music_catalog.json")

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


def main():
    parser = argparse.ArgumentParser(description="Extract main-version Project SEKAI music previews and jackets.")
    parser.add_argument("--limit", type=int, default=12, help="Max number of songs to extract.")
    parser.add_argument("--mode", choices=["short", "long"], default="short", help="Audio bundle length (short or long).")
    args = parser.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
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

    catalog_tracks = []
    for mid in sorted(by_music):
        if len(catalog_tracks) >= args.limit:
            break
        m = musics.get(mid)
        if not m:
            continue
        v = by_music[mid].get("sekai") or by_music[mid].get("original_song")
        ab = v["assetbundleName"]
        jb = m["assetbundleName"]

        h_aud = hashlib.md5(f"music/{args.mode}/{ab}".encode()).hexdigest()
        h_jac = hashlib.md5(f"music/jacket/{jb}".encode()).hexdigest()
        if h_aud not in fmap or h_jac not in fmap:
            continue

        mp3_name = f"{mid:03d}_{ab}.mp3"
        png_name = f"{jb}.png"
        mp3_path = os.path.join(OUT_DIR, mp3_name)
        png_path = os.path.join(OUT_DIR, png_name)

        tmp_aud_b = os.path.join("scratch", f"temp_aud_{ab}.bundle")
        tmp_jac_b = os.path.join("scratch", f"temp_jac_{jb}.bundle")
        tmp_acb = os.path.join("scratch", f"temp_{ab}.acb")
        tmp_wav = os.path.join("scratch", f"temp_{ab}.wav")

        try:
            if not os.path.exists(mp3_path):
                subprocess.run([ADB, "pull", fmap[h_aud], tmp_aud_b], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if extract_acb_from_bundle(tmp_aud_b, tmp_acb):
                    subprocess.run([VGMSTREAM, "-o", tmp_wav, tmp_acb], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    subprocess.run(["ffmpeg", "-y", "-i", tmp_wav, "-b:a", "192k", mp3_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            if not os.path.exists(png_path):
                subprocess.run([ADB, "pull", fmap[h_jac], tmp_jac_b], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                extract_jacket_from_bundle(tmp_jac_b, png_path)

            if os.path.exists(mp3_path):
                catalog_tracks.append({
                    "id": mid,
                    "title": m.get("title", f"Track {mid}"),
                    "composer": m.get("composer", ""),
                    "vocalType": v.get("musicVocalType", ""),
                    "audio": f"../output/Audio/Music/{mp3_name}",
                    "jacket": f"../output/Audio/Music/{png_name}" if os.path.exists(png_path) else "",
                })
                print(f"OK [{len(catalog_tracks):2d}/{args.limit}] {mid:03d} - {m.get('title')} ({v.get('musicVocalType')})")
        finally:
            for tmp in (tmp_aud_b, tmp_jac_b, tmp_acb, tmp_wav):
                if os.path.exists(tmp):
                    os.remove(tmp)

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump({"tracks": catalog_tracks}, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(catalog_tracks)} tracks to {CATALOG_PATH}")


if __name__ == "__main__":
    main()
