# Project SEKAI: 3D Asset Data Mining & Extraction Guide

Dokumentasi teknis lengkap mengenai alur kerja, analisis *reverse engineering*, struktur data, dan skrip otomatisasi untuk mengekstrak aset 3D (Mesh `.obj` & Tekstur `.png`) dari game **Project SEKAI: COLORFUL STAGE! feat. Hatsune Miku** (`com.sega.pjsekai`).

---

## 1. Ringkasan Proyek

| Parameter | Keterangan |
| :--- | :--- |
| **Target Game** | *Project SEKAI: COLORFUL STAGE!* (`com.sega.pjsekai`) |
| **Game Engine** | Unity Engine (`UnityFS` container format) |
| **Engine Runtime Version** | Unity 2020.3.34f1+ |
| **Ukuran Arsip Sumber** | ±8.0 GB (`com.sega.pjsekai.zip`, 34.930 files) |
| **Target Ekstraksi** | 3D Mesh (`.obj`), Tekstur Diffuse/Specular/Normal (`.png`) |
| **Tujuan** | Studi topologi model 3D, pemahaman binary file parsing, dan edukasi pribadi |

---

## 2. Analisis Teknis & Reverse Engineering

```mermaid
flowchart LR
    A["File Arsip (.zip)"] --> B["Baca Stream In-Memory"]
    B --> C["Deobfuscation (Strip 4B + XOR 128B)"]
    C --> D["UnityFS Container (Valid)"]
    D --> E["Parser UnityPy (v2020.3.34f1)"]
    E --> F["Filter Mesh & Texture2D"]
    F --> G["Export .obj & .png"]
    G --> H["Software 3D (Blender)"]
```

### A. Lokasi File Aset & Metadata
* **Folder Data Utama:** `com.sega.pjsekai/files/data/<hash_folder>/<hash_file>`  
  Setiap file aset disimpan dalam bentuk *hash string* tanpa ekstensi.
* **Katalog Pemetaan (MetaMap):** `com.sega.pjsekai/files/metamap/AssetBundleMetaMap`  
  File berformat MessagePack yang memetakan *path* aset asli (misal: `live_pv/model/characterv2/...`) ke file asetnya.

### B. Proteksi Obfuscation (Header Masking)
Developer (*Colorful Palette / SEGA*) menerapkan pengacakan ringan pada header AssetBundle:
1. **Header Flag Awal:** Terdapat 4 byte penanda di awal file (`10 00 00 00`).
2. **Pola XOR Masking:** Sebanyak 128 byte pertama (0x80) setelah 4 byte awal diacak menggunakan pola XOR 8-byte berulang:
   ```python
   XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'
   ```
   *(5 byte pertama di-XOR dengan `0xFF`, 3 byte berikutnya dibiarkan `0x00`).*
3. **Payload Data:** Mulai dari byte ke-129 hingga akhir file adalah data AssetBundle standar yang tidak diubah.

> [!IMPORTANT]
> **Konfigurasi Versi UnityPy:**  
> Pada versi Unity sebelum `2020.3.34`, bit flag `0x200` pada UnityFS dianggap sebagai enkripsi lama (*ArchiveFlagsOld*). Oleh karena itu, kita harus menetapkan fallback version secara eksplisit:  
> `UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'` agar UnityPy mengenali alignment flag modern dan tidak memicu error enkripsi palsu.

---

## 3. Rekomendasi Struktur Folder Proyek

Ketika kamu membuat folder proyek baru di komputer, susunan yang direkomendasikan adalah sebagai berikut:

```text
Sekai_3D_Extractor/
│
├── extractor.py         # Skrip utama untuk membongkar dan mengekstrak 3D mesh & tekstur
├── catalog.py           # Skrip pencari nama aset/karakter dari AssetBundleMetaMap
├── requirements.txt     # Daftar pustaka Python yang dibutuhkan
│
└── output/              # Folder penampung hasil ekspor (.obj dan .png)
    ├── model_1/
    │   ├── Acc.obj
    │   └── tex_acc_..._C.png
    └── ...
```

---

## 4. Source Code Lengkap

### A. `requirements.txt`
```text
UnityPy>=1.25.0
Pillow>=10.0.0
lz4>=4.3.0
msgpack>=1.0.0
```

### B. `extractor.py` (Skrip Utama)
```python
"""
Project SEKAI 3D Asset Extractor
================================
Mengekstrak aset 3D (.obj) dan tekstur (.png) secara in-memory
dari arsip zip Project SEKAI tanpa membanjiri harddisk.
"""

import os
import zipfile
import warnings
import UnityPy

# Menghilangkan warning versi fallback agar log terminal bersih
warnings.filterwarnings("ignore")

# Wajib gunakan versi 2020.3.34f1+ untuk menghindari false-positive flag enkripsi
UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'

# Pola XOR 8-byte khas PJSK
XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'

def deobfuscate(data: bytes) -> bytes:
    """Membuka proteksi XOR pada 128 byte pertama AssetBundle."""
    if len(data) < 4:
        return data
    payload = bytearray(data[4:])
    xor_len = min(128, len(payload))
    for i in range(xor_len):
        payload[i] ^= XOR_MASK[i % 8]
    return bytes(payload)

def extract_models(zip_path: str, output_dir: str, max_bundles: int = 5):
    """
    Mengekstrak 3D Mesh dan Texture2D dari bundle game.
    :param zip_path: Path ke file com.sega.pjsekai.zip
    :param output_dir: Folder output untuk menyimpan file 3D
    :param max_bundles: Batas maksimal bundle yang diproses (cegah file berlebih)
    """
    os.makedirs(output_dir, exist_ok=True)
    processed = 0

    print(f"[*] Membuka zip: {zip_path}")
    print(f"[*] Folder output: {output_dir}")
    print(f"[*] Batas pemrosesan: Maksimal {max_bundles} bundle\n")

    with zipfile.ZipFile(zip_path, 'r') as z:
        for entry in z.namelist():
            if 'files/data/' in entry and not entry.endswith('/'):
                try:
                    raw_data = z.read(entry)
                    clean_data = deobfuscate(raw_data)
                    env = UnityPy.load(clean_data)

                    # Periksa apakah ada objek 3D Mesh di dalam bundle
                    has_mesh = any(obj.type.name == 'Mesh' for obj in env.objects)
                    if not has_mesh:
                        continue

                    processed += 1
                    bundle_folder = os.path.join(output_dir, f"model_{processed}")
                    os.makedirs(bundle_folder, exist_ok=True)
                    print(f"[{processed}/{max_bundles}] Memproses: {entry}")

                    for obj in env.objects:
                        # 1. Ekspor 3D Geometri (.obj)
                        if obj.type.name == 'Mesh':
                            mesh = obj.read()
                            mesh_name = getattr(mesh, 'm_Name', f'mesh_{obj.path_id}')
                            out_mesh = os.path.join(bundle_folder, f"{mesh_name}.obj")
                            with open(out_mesh, 'w', encoding='utf-8') as f:
                                f.write(mesh.export())
                            print(f"    -> Export Mesh: {mesh_name}.obj")

                        # 2. Ekspor Tekstur (.png)
                        elif obj.type.name == 'Texture2D':
                            tex = obj.read()
                            tex_name = getattr(tex, 'm_Name', f'texture_{obj.path_id}')
                            out_tex = os.path.join(bundle_folder, f"{tex_name}.png")
                            tex.image.save(out_tex)
                            print(f"    -> Export Texture: {tex_name}.png")

                    if processed >= max_bundles:
                        print(f"\n[V] Selesai! Berhasil mengekstrak {processed} bundle.")
                        break

                except Exception:
                    continue

if __name__ == '__main__':
    # Sesuaikan path di bawah ini dengan kebutuhanmu
    ZIP_PATH = r"C:\Users\Windows\Downloads\Music\com.sega.pjsekai.zip"
    OUTPUT_FOLDER = r"./output"

    # Ganti angka di bawah untuk mengatur berapa banyak model yang ingin diambil
    extract_models(ZIP_PATH, OUTPUT_FOLDER, max_bundles=3)
```

### C. `catalog.py` (Pencari Metadata Karakter)
```python
"""
Project SEKAI Catalog Explorer
==============================
Membaca file AssetBundleMetaMap untuk mencari nama path asli 
dari model karakter (Live PV / MV).
"""

import zipfile
import re

ZIP_PATH = r"C:\Users\Windows\Downloads\Music\com.sega.pjsekai.zip"
METAMAP_PATH = "com.sega.pjsekai/files/metamap/AssetBundleMetaMap"

def search_catalog(keyword="model"):
    print(f"[*] Mencari aset dengan kata kunci: '{keyword}'...\n")
    with zipfile.ZipFile(ZIP_PATH, 'r') as z:
        data = z.read(METAMAP_PATH)
        # Ekstrak string path
        matches = re.findall(b'[a-zA-Z0-9_/-]{5,}', data)
        found = 0
        for m in matches:
            text = m.decode('latin1', errors='ignore')
            if keyword.lower() in text.lower():
                print(f"  - {text}")
                found += 1
                if found >= 30:
                    print("\n  ... (dan masih banyak lagi)")
                    break
        print(f"\nTotal ditemukan: {found} entri.")

if __name__ == '__main__':
    # Cari model karakter
    search_catalog("model")
```

---

## 5. Cara Penggunaan & Impor ke Blender

1. **Jalankan Skrip Ekstraksi:**
   ```bash
   python extractor.py
   ```
2. **Impor ke Blender:**
   * Buka software **Blender**.
   * Pilih menu **File > Import > Wavefront (.obj)**.
   * Pilih file `.obj` dari folder `output/model_x/`.
   * Pindah ke tab **Shading** di Blender, tambahkan node **Image Texture**, lalu sambungkan file gambar `.png` (`tex_..._C.png`) ke input **Base Color** dari Material.

---

## 6. Etika & Batasan Hukum

> [!CAUTION]
> * **Hak Cipta (HAKI):** Semua model 3D, tekstur, desain karakter, dan suara adalah kekayaan intelektual milik **SEGA** dan **Colorful Palette**.
> * **Penggunaan:** Ekstraksi ini hanya ditujukan untuk **konsumsi studi pribadi, analisis topologi 3D, dan riset edukasi**.
> * **Larangan:** Dilarang memperjualbelikan, mendistribusikan ulang, atau menggunakan aset hasil ekstraksi untuk game komersial buatan sendiri.
