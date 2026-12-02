"""
Project SEKAI 3D Asset Extractor (Optimized & Targeted)
======================================================
Mengekstrak 3D Mesh (.obj) dan Tekstur (.png) secara in-memory
dari arsip com.sega.pjsekai.zip menggunakan katalog manifest cepat.
"""

import os
import sys
import json
import zipfile
import warnings
import argparse
import UnityPy

warnings.filterwarnings("ignore")

# Wajib gunakan versi 2020.3.34f1+ untuk menghindari false-positive flag enkripsi
UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'

# Pola XOR 8-byte khas PJSK
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

ZIP_PATH = r"com.sega.pjsekai.zip"
MANIFEST_FILE = "mesh_bundles_manifest.json"
DEFAULT_OUTPUT_DIR = r"./output"

CHARACTERS = {
    '01': 'Ichika_Hoshino',
    '02': 'Saki_Tenma',
    '03': 'Honami_Mochizuki',
    '04': 'Shiho_Hinomori',
    '05': 'Minori_Hanasato',
    '06': 'Haruka_Kiritani',
    '07': 'Airi_Momoi',
    '08': 'Shizuku_Hinomori',
    '09': 'Kohane_Azusawa',
    '10': 'An_Shiraishi',
    '11': 'Akito_Shinonome',
    '12': 'Toya_Aoyagi',
    '13': 'Tsukasa_Tenma',
    '14': 'Emu_Otori',
    '15': 'Nene_Kusanagi',
    '16': 'Rui_Kamishiro',
    '17': 'Kanade_Yoisaki',
    '18': 'Mafuyu_Asahina',
    '19': 'Ena_Shinonome',
    '20': 'Mizuki_Akiyama',
    '21': 'Hatsune_Miku',
    '22': 'Kagamine_Rin',
    '23': 'Kagamine_Len',
    '24': 'Megurine_Luka',
    '25': 'MEIKO',
    '26': 'KAITO',
    '00': 'Common_Shared'
}

def deobfuscate(data: bytes) -> bytes:
    """Membuka proteksi XOR pada 128 byte pertama AssetBundle."""
    if len(data) < 4:
        return data
    payload = bytearray(data[4:])
    xor_len = min(128, len(payload))
    for i in range(xor_len):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

def get_bundle_folder(bname: str) -> str:
    """Menghasilkan struktur folder output yang rapi berdasarkan tipe bundle."""
    parts = bname.split('/')
    if 'head_optional' in bname and len(parts) >= 5:
        cid = parts[4][:2]
        cname = CHARACTERS.get(cid, f'Char_{cid}')
        model_id = parts[4]
        acc_id = parts[5] if len(parts) > 5 else 'acc'
        return os.path.join("characters", cname, f"{model_id}_{acc_id}")
    elif 'avatar/model' in bname:
        sub = parts[-1]
        return os.path.join("humanoid_avatar", sub)
    elif 'stage' in bname:
        sub = parts[-1]
        return os.path.join("stage", f"stage_{sub}")
    else:
        clean_parts = [p for p in parts if p]
        return os.path.join("others", *clean_parts)

def extract_bundle(z: zipfile.ZipFile, entry_path: str, bname: str, target_dir: str) -> dict:
    """Mengekstrak satu bundle UnityFS: menyimpan semua Mesh (.obj) dan Texture2D (.png)."""
    os.makedirs(target_dir, exist_ok=True)
    raw = z.read(entry_path)
    clean = deobfuscate(raw)
    env = UnityPy.load(clean)

    exported_meshes = []
    exported_textures = []
    container_info = []

    for obj in env.objects:
        # Ekstrak info AssetBundle original container jika ada
        if obj.type.name == 'AssetBundle':
            try:
                b = obj.read()
                if hasattr(b, 'm_Container'):
                    for item in b.m_Container:
                        if isinstance(item, (list, tuple)) and len(item) > 0:
                            container_info.append(str(item[0]))
            except Exception:
                pass

        # Ekstrak 3D Mesh
        elif obj.type.name == 'Mesh':
            try:
                m = obj.read()
                name = getattr(m, 'm_Name', f'mesh_{obj.path_id}')
                if not name:
                    name = f'mesh_{obj.path_id}'
                out_path = os.path.join(target_dir, f"{name}.obj")
                with open(out_path, 'w', encoding='utf-8') as f:
                    f.write(m.export())
                exported_meshes.append(f"{name}.obj")
            except Exception as e:
                print(f"      [!] Gagal export mesh {obj.path_id}: {e}")

        # Ekstrak Texture2D
        elif obj.type.name == 'Texture2D':
            try:
                tex = obj.read()
                name = getattr(tex, 'm_Name', f'tex_{obj.path_id}')
                if not name:
                    name = f'tex_{obj.path_id}'
                out_path = os.path.join(target_dir, f"{name}.png")
                tex.image.save(out_path)
                exported_textures.append(f"{name}.png")
            except Exception as e:
                print(f"      [!] Gagal export texture {obj.path_id}: {e}")

    # Simpan info metadata bundle
    info_path = os.path.join(target_dir, "metadata.txt")
    with open(info_path, 'w', encoding='utf-8') as f:
        f.write(f"Bundle Name: {bname}\n")
        f.write(f"Archive Entry: {entry_path}\n")
        f.write(f"Exported Meshes ({len(exported_meshes)}):\n")
        for m in exported_meshes:
            f.write(f"  - {m}\n")
        f.write(f"Exported Textures ({len(exported_textures)}):\n")
        for t in exported_textures:
            f.write(f"  - {t}\n")
        if container_info:
            f.write("\nOriginal Assets in Bundle:\n")
            for c in container_info:
                f.write(f"  - {c}\n")

    return {
        'meshes': exported_meshes,
        'textures': exported_textures
    }

def run_extraction(query_filter: str = None, limit: int = None, output_base: str = DEFAULT_OUTPUT_DIR):
    if not os.path.exists(MANIFEST_FILE):
        print(f"[!] Error: {MANIFEST_FILE} tidak ditemukan. Jalankan pemindaian terlebih dahulu.")
        return

    with open(MANIFEST_FILE, 'r', encoding='utf-8') as f:
        manifest = json.load(f)

    # Filter item sesuai query
    targets = []
    for item in manifest:
        bname = item.get('bundle_name') or ''
        parts = bname.split('/')
        cid = parts[4][:2] if 'head_optional' in bname and len(parts) >= 5 else ''
        cname = CHARACTERS.get(cid, '')

        if not query_filter:
            targets.append(item)
        else:
            q = query_filter.lower()
            if q == 'all':
                targets.append(item)
            elif q in bname.lower() or q in cname.lower():
                targets.append(item)

    if not targets:
        print(f"[-] Tidak ada bundle yang cocok dengan filter '{query_filter}'.")
        return

    if limit and limit > 0:
        targets = targets[:limit]

    print("=" * 60)
    print(f"   MEMULAI EKSTRAKSI 3D ASSETS")
    print("=" * 60)
    print(f"[*] Target bundle      : {len(targets)}")
    print(f"[*] Folder output      : {output_base}")
    print(f"[*] File arsip sumber  : {ZIP_PATH}\n")

    os.makedirs(output_base, exist_ok=True)
    total_meshes = 0
    total_textures = 0

    with zipfile.ZipFile(ZIP_PATH, 'r') as z:
        for idx, item in enumerate(targets, 1):
            bname = item.get('bundle_name') or 'unknown'
            entry = item['file']
            sub_folder = get_bundle_folder(bname)
            target_dir = os.path.join(output_base, sub_folder)

            print(f"[{idx}/{len(targets)}] Mengekstrak: {bname}")
            print(f"     -> Direktori: {target_dir}")

            res = extract_bundle(z, entry, bname, target_dir)
            mesh_count = len(res['meshes'])
            tex_count = len(res['textures'])
            total_meshes += mesh_count
            total_textures += tex_count
            print(f"     [OK] {mesh_count} Mesh, {tex_count} Tekstur")

    print("\n" + "=" * 60)
    print("   EKSTRAKSI SELESAI DENGAN SUKSES!")
    print("=" * 60)
    print(f"Total Bundle Diproses : {len(targets)}")
    print(f"Total File .obj (Mesh): {total_meshes}")
    print(f"Total File .png (Tex) : {total_textures}")
    print(f"Folder Output         : {os.path.abspath(output_base)}")
    print("=" * 60)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="PJSK Targeted 3D Extractor")
    parser.add_argument("-f", "--filter", type=str, default=None, help="Filter karakter/nama bundle (misal: miku, ichika, avatar, stage, all)")
    parser.add_argument("-l", "--limit", type=int, default=None, help="Batas jumlah bundle yang diekstrak (default: semua yang cocok)")
    parser.add_argument("-o", "--output", type=str, default=DEFAULT_OUTPUT_DIR, help="Folder output tujuan")
    args = parser.parse_args()

    run_extraction(query_filter=args.filter, limit=args.limit, output_base=args.output)
