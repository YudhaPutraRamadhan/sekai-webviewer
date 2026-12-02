"""
Project SEKAI Catalog Explorer & Search Tool
===========================================
Membaca manifest aset 3D (mesh_bundles_manifest.json) dan AssetBundleMetaMap
untuk mencari dan melihat daftar model 3D yang tersedia di dalam arsip.
"""

import os
import json
import argparse

MANIFEST_FILE = "mesh_bundles_manifest.json"

CHARACTERS = {
    '01': 'Ichika Hoshino (Leo/need)',
    '02': 'Saki Tenma (Leo/need)',
    '03': 'Honami Mochizuki (Leo/need)',
    '04': 'Shiho Hinomori (Leo/need)',
    '05': 'Minori Hanasato (MORE MORE JUMP!)',
    '06': 'Haruka Kiritani (MORE MORE JUMP!)',
    '07': 'Airi Momoi (MORE MORE JUMP!)',
    '08': 'Shizuku Hinomori (MORE MORE JUMP!)',
    '09': 'Kohane Azusawa (Vivid BAD SQUAD)',
    '10': 'An Shiraishi (Vivid BAD SQUAD)',
    '11': 'Akito Shinonome (Vivid BAD SQUAD)',
    '12': 'Toya Aoyagi (Vivid BAD SQUAD)',
    '13': 'Tsukasa Tenma (Wonderlands x Showtime)',
    '14': 'Emu Otori (Wonderlands x Showtime)',
    '15': 'Nene Kusanagi (Wonderlands x Showtime)',
    '16': 'Rui Kamishiro (Wonderlands x Showtime)',
    '17': 'Kanade Yoisaki (Nightcord at 25:00)',
    '18': 'Mafuyu Asahina (Nightcord at 25:00)',
    '19': 'Ena Shinonome (Nightcord at 25:00)',
    '20': 'Mizuki Akiyama (Nightcord at 25:00)',
    '21': 'Hatsune Miku (Virtual Singer)',
    '22': 'Kagamine Rin (Virtual Singer)',
    '23': 'Kagamine Len (Virtual Singer)',
    '24': 'Megurine Luka (Virtual Singer)',
    '25': 'MEIKO (Virtual Singer)',
    '26': 'KAITO (Virtual Singer)',
    '00': 'Common / Shared'
}

def load_manifest():
    if not os.path.exists(MANIFEST_FILE):
        print(f"[!] Error: {MANIFEST_FILE} tidak ditemukan. Jalankan pemindaian terlebih dahulu.")
        return []
    with open(MANIFEST_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def show_summary():
    data = load_manifest()
    if not data:
        return

    print("=" * 60)
    print("   PROJECT SEKAI 3D ASSETS CATALOG SUMMARY")
    print("=" * 60)
    print(f"Total Bundle 3D Mesh Ditemukan: {len(data):,}\n")

    char_counts = {}
    other_cats = {}

    for item in data:
        bname = item.get('bundle_name') or ''
        if 'head_optional' in bname:
            parts = bname.split('/')
            cid = parts[4][:2] if len(parts) >= 5 else '00'
            cname = CHARACTERS.get(cid, f"Unknown ({cid})")
            char_counts[cname] = char_counts.get(cname, 0) + 1
        else:
            cat = bname.split('/')[0] if bname else 'Unknown'
            other_cats[cat] = other_cats.get(cat, 0) + 1

    print("--- Model Karakter (Head Gear & Accessories) ---")
    for name, count in sorted(char_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  * {name:<35}: {count:>3} model")

    print("\n--- Model Lingkungan, Panggung & Avatar Lainnya ---")
    for cat, count in sorted(other_cats.items(), key=lambda x: x[1], reverse=True):
        print(f"  * {cat:<35}: {count:>3} bundle")
    print("=" * 60)

def search_catalog(query: str):
    data = load_manifest()
    query_lower = query.lower()
    matches = []

    for item in data:
        bname = item.get('bundle_name') or ''
        parts = bname.split('/')
        cid = parts[4][:2] if 'head_optional' in bname and len(parts) >= 5 else ''
        cname = CHARACTERS.get(cid, '')

        if query_lower in bname.lower() or query_lower in cname.lower() or query_lower in str(item.get('mesh_names', [])).lower():
            matches.append((item, cname))

    print(f"[*] Hasil pencarian untuk '{query}': {len(matches)} bundle ditemukan.")
    for idx, (item, cname) in enumerate(matches[:30], 1):
        extra = f" [{cname}]" if cname else ""
        print(f"  {idx:>2}. {item['bundle_name']}{extra}")
        print(f"      Meshes: {', '.join(item['mesh_names'])}")
    if len(matches) > 30:
        print(f"  ... dan {len(matches) - 30} bundle lainnya.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="PJSK Catalog Explorer")
    parser.add_argument("-s", "--search", type=str, help="Cari kata kunci model/karakter")
    args = parser.parse_args()

    if args.search:
        search_catalog(args.search)
    else:
        show_summary()
