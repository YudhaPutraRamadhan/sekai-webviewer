import argparse
import hashlib
import html as htmllib
import json
import os
import re
import subprocess
import urllib.request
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


_DIGRAPHS = {
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo",
    "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo",
    "しゃ": "sha", "しゅ": "shu", "しょ": "sho",
    "じゃ": "ja",  "じゅ": "ju",  "じょ": "jo",
    "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho",
    "ぢゃ": "ja",  "ぢゅ": "ju",  "ぢょ": "jo",
    "にゃ": "nya", "にゅ": "nyu", "にょ": "nyo",
    "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo",
    "ぴゃ": "pya", "ぴゅ": "pyu", "ぴょ": "pyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo",
    "りゃ": "rya", "りゅ": "ryu", "りょ": "ryo",
    "ふぁ": "fa",  "ふぃ": "fi",  "ふぇ": "fe",  "ふぉ": "fo", "ふゅ": "fyu",
    "てぃ": "ti",  "でぃ": "di",  "とぅ": "tu",  "どぅ": "du",
    "てゅ": "tyu", "でゅ": "dyu",
    "うぃ": "wi",  "うぇ": "we",  "うぉ": "wo",
    "ゔぁ": "va",  "ゔぃ": "vi",  "ゔぇ": "ve",  "ゔぉ": "vo", "ゔゅ": "vyu",
    "しぇ": "she", "じぇ": "je",  "ちぇ": "che",
    "つぁ": "tsa", "つぃ": "tsi", "つぇ": "tse", "つぉ": "tso",
    "くぁ": "kwa", "ぐぁ": "gwa",
}

_MONOS = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "ゐ": "wi", "ゑ": "we", "を": "o", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ゔ": "vu",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
    "ゃ": "ya", "ゅ": "yu", "ょ": "yo", "ゎ": "wa",
}


def _katakana_to_hiragana(text: str) -> str:
    out = []
    for ch in text:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            out.append(chr(code - 0x60))
        elif ch == "ヴ":
            out.append("ゔ")
        else:
            out.append(ch)
    return "".join(out)


def kana_to_romaji(kana: str) -> str:
    if not kana:
        return ""
    hira = _katakana_to_hiragana(kana)
    out = []
    i = 0
    n = len(hira)
    while i < n:
        ch = hira[i]
        if ch == "っ":
            nxt = ""
            if i + 2 < n and hira[i + 1:i + 3] in _DIGRAPHS:
                nxt = _DIGRAPHS[hira[i + 1:i + 3]]
            elif i + 1 < n and hira[i + 1] in _MONOS:
                nxt = _MONOS[hira[i + 1]]
            if nxt:
                out.append("t" if nxt.startswith("ch") else nxt[0])
            i += 1
            continue
        if ch == "ー":
            if out and out[-1] and out[-1][-1] in "aeiou":
                out.append(out[-1][-1])
            i += 1
            continue
        if ch == "・":
            out.append(" ")
            i += 1
            continue
        if i + 1 < n and hira[i:i + 2] in _DIGRAPHS:
            out.append(_DIGRAPHS[hira[i:i + 2]])
            i += 2
            continue
        if ch in _MONOS:
            rom = _MONOS[ch]
            if ch == "ん" and i + 1 < n:
                nxt_rom = _DIGRAPHS.get(hira[i + 1:i + 3]) or _MONOS.get(hira[i + 1], "")
                if nxt_rom and nxt_rom[0] in "aeiouy":
                    rom = "n'"
            out.append(rom)
            i += 1
            continue
        out.append(ch)
        i += 1
    res = "".join(out).strip()
    return res[0].upper() + res[1:] if res else ""


def has_japanese_script(text: str) -> bool:
    for ch in text:
        code = ord(ch)
        if (0x3040 <= code <= 0x30FF) or (0x4E00 <= code <= 0x9FFF):
            return True
    return False


def make_romaji_title(title: str, pronunciation: str) -> str:
    if not title:
        return kana_to_romaji(pronunciation)
    if has_japanese_script(title) and pronunciation:
        rom = kana_to_romaji(pronunciation)
        return rom or title
    return title


def fetch_sekaipedia_song_names() -> dict:
    """Fetch official English/Romaji song titles keyed by song ID from Sekaipedia."""
    url = "https://www.sekaipedia.org/wiki/Song_data_list"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        raw = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
        tables = re.findall(r"<table[^>]*>(.*?)</table>", raw, re.S)
        if not tables:
            return {}
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", tables[0], re.S)[1:]
        mapping = {}
        for r in rows:
            cells = [
                htmllib.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)
            ]
            if len(cells) >= 3 and cells[0].isdigit() and cells[2]:
                mapping[int(cells[0])] = cells[2]
        print(f"Fetched {len(mapping)} song titles from Sekaipedia.", flush=True)
        return mapping
    except Exception as e:
        print(f"WARN could not fetch Sekaipedia Song_data_list: {e}", flush=True)
        return {}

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

    sekaipedia_names = fetch_sekaipedia_song_names()
    catalog_tracks = []
    for mid, m, v, mp3_name, png_name, mp3_path, png_path in entries:
        if os.path.exists(mp3_path):
            title = m.get("title", f"Track {mid}")
            pronunciation = m.get("pronunciation", "")
            catalog_tracks.append({
                "id": mid,
                "title": title,
                "titleRomaji": sekaipedia_names.get(mid) or make_romaji_title(title, pronunciation),
                "pronunciation": pronunciation,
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
