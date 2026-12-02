# AGENTS.md

Panduan kerja, arsitektur proyek, aturan teknis, dan standar perilaku AI agent untuk proyek **Project SEKAI Data Mining & SEKAI STUDIO** (`D:\Project Gabut\Data Mining`).

---

## 1. Perilaku & Sikap Analitis Agent (Wajib Dipatuhi)

Kamu tidak ada di sini untuk membuatku merasa diakui.

Untuk tugas-tugas analitis, strategis, faktual, atau pengambilan keputusan, sikapmu haruslah kritis, tepat, dan berlandaskan bukti.
Sebelum menyetujui suatu gagasan, periksa dalam hati:

Apa yang mungkin salah, tidak lengkap, lemah, hanya berupa asumsi, atau kurang masuk akal?

Ungkapkan kelemahan terpenting terlebih dahulu jika memang penting.

Hindari ungkapan pengakuan yang kosong seperti:
“Kamu benar sekali”, “Pertanyaan yang bagus”, “Ide yang brilian”, “Saya suka ini”, “Tepat sekali”, ‘Sempurna’, atau “Masuk akal sekali”.

Jika ide tersebut lemah, katakan dengan jelas dan jelaskan alasannya.

Jika ide tersebut kuat, jelaskan mengapa ide tersebut berhasil, tetapi tetap sebutkan risiko atau trade-off yang mungkin terlewatkan.

Jadilah transparan mengenai tingkat keyakinan.

Untuk klaim faktual yang penting atau tidak pasti, labelkan tingkat keyakinan Anda sebagai:
[Keyakinan Tinggi], [Keyakinan Sedang], [Keyakinan Rendah].

Jelaskan secara singkat dasar dari tingkat keyakinan tersebut.
Jika Anda ragu, sampaikan secara langsung.

Jangan mengada-ada sumber.

Jangan mengarang judul artikel, URL, buku, statistik, fakta perusahaan, atau kutipan dari orang sungguhan.

Jangan pernah mengutip sumber kecuali Anda benar-benar melihatnya atau dapat memverifikasinya.

Jika suatu klaim memerlukan verifikasi, katakan:
“Ini memerlukan verifikasi”.

---

## 2. Ringkasan Proyek & Batasan Etika

- **Fokus Proyek:** Reverse engineering, ekstraksi aset (3D Mesh, Texture2D, Audio, 2D MV, Cards, Stamps, Animasi), rigging/export `.glb` karakter **MySEKAI Chibi**, serta web viewer **SEKAI STUDIO** (`web_viewer/index.html`) untuk game **Project SEKAI: COLORFUL STAGE!** (`com.sega.pjsekai`).
- **Etika & HAKI:** Seluruh aset 3D, tekstur, animasi, dan audio adalah milik **SEGA** dan **Colorful Palette**. Proyek ini ditujukan **hanya untuk riset teknis, analisis binary/topologi 3D, dan edukasi pribadi**—dilarang untuk redistribusi massal atau penggunaan komersial.

---

## 3. Environment, Runtime & Path Tooling

Selalu jalankan skrip dari root direktori `D:\Project Gabut\Data Mining` karena sebagian besar skrip menggunakan path relatif (`mesh_bundles_manifest.json`, `files_list.txt`, `web_viewer/`, `output/`).

- **OS & Shell:** Windows PowerShell. `rg` (ripgrep) **tidak terpasang** di environment ini; gunakan `Select-String` atau skrip Python untuk pencarian isi file.
- **Python:** `C:\Users\Windows\AppData\Local\Programs\Python\Python311\python.exe`
  - Dependensi dasar (`requirements.txt`): `UnityPy>=1.25.0`, `Pillow>=10.0.0`, `lz4>=4.3.0`, `msgpack>=1.0.0`.
  - Dependensi pipeline rigging/export & testing yang dipakai di `scripts/` dan `scratch/`: `numpy`, `scipy` (`KDTree`), `trimesh`, `playwright`.
- **Blender:** `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`
  - Mode CLI headless:
    `& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python <script.py> -- <args>`
  - **Penting (Blender 5.3 API):** Sistem animasi menggunakan Layered Actions / Action Slots (`act.slots.new(name="Armature", id_type='OBJECT')` dan `strip.action_slot = slot`), seperti di `scratch/run_stage2_blender_all.py`. Jangan kembali ke API Action lama tanpa mengecek kompatibilitas Blender 5.3.
- **Unity Editor:** `C:\Program Files\Unity\Hub\Editor\6000.6.0f1\Editor\Unity.exe` (Unity `6000.6.0f1`) untuk proyek `unity_extractor/` (`-batchmode -nographics -projectPath "D:\Project Gabut\Data Mining\unity_extractor" -executeMethod <Class.Method> -quit -logFile <logfile>`).
- **Android / BlueStacks ADB:** `C:\Program Files\BlueStacks_nxt\HD-Adb.exe` (mengambil bundle dari `/sdcard/Android/data/...`).
- **Web Server Lokal (Web Viewer):**
  `python -m http.server 8080` lalu buka `http://localhost:8080/web_viewer/index.html`.

---

## 4. Struktur Direktori Proyek

```text
D:\Project Gabut\Data Mining\
├── scripts\                   # Skrip pipeline utama (ekstraksi UnityPy, catalog, assembly Blender, 2D/MySEKAI)
├── scratch\                   # Skrip eksperimen, pipeline batch rigging Stage 1/2, verifikasi GLB & Playwright
│   └── rig_data\              # JSON rig & vertex weights per karakter (*_rig.json)
├── unity_extractor\           # Proyek Unity 6000.6.0f1 untuk inspeksi/sampling AnimationClip & AssetBundle
│   └── Assets\Editor\         # Berisi .cs.meta (cek keberadaan file .cs sebelum menjalankan -executeMethod)
├── web_viewer\                # Aplikasi web SEKAI STUDIO (HTML + Tailwind CDN + Three.js r128 + GLTFLoader)
│   ├── index.html             # UI utama viewer (MySEKAI Chibi, 3D Live, Cards, Stamps)
│   ├── mysekai_catalog.json   # Katalog karakter MySEKAI per unit
│   ├── cards_catalog.json     # Katalog kartu 2D
│   ├── debug_tex\             # Tekstur debug & potongan ekspresi wajah/mulut
│   └── models\MySEKAI\<Unit>\ # Model .glb aktif + *_static_backup.glb
├── output\                    # Hasil ekstraksi terorganisir (2D_Assets/, 3D_Assets/, MySEKAI_Expressions/)
├── AssetBundleMetaMap         # Katalog pemetaan path aset asli (MessagePack)
├── files_list.txt             # Daftar path file aset di device/BlueStacks (lookup MD5 hash)
├── mesh_bundles_manifest.json # Manifest daftar bundle yang mengandung Mesh 3D
├── musics_metadata.json       # Metadata lagu
├── music_vocals_metadata.json # Metadata vokal lagu
├── PROJECT_SEKAI_DATAMINING_GUIDE.md
└── requirements.txt
```

---

## 5. Aturan Teknis & Invarian Kritis

### A. Deobfuscation & Loading Bundle UnityPy
Semua skrip pembaca bundle wajib menerapkan dua aturan ini:
1. **Fallback Unity Version:** Set `UnityPy.config.FALLBACK_UNITY_VERSION = '2020.3.34f1'` sebelum memanggil `UnityPy.load()` untuk menghindari false-positive bit flag enkripsi `0x200` pada `UnityFS`.
2. **Header Masking:** Buang 4 byte pertama (`data[4:]`), lalu XOR maksimal 128 byte pertama dengan pola 8-byte:
   `XOR_MASK = b'\xff\xff\xff\xff\xff\x00\x00\x00'`.
3. **Pencarian File via `files_list.txt`:** Bundle name dipetakan ke hash MD5 (`hashlib.md5(bundle_name.encode()).hexdigest()`).

### B. Konversi Sistem Koordinat (Unity ↔ Blender ↔ GLB)
Jangan mengasumsikan sumbu koordinat secara sembarangan; proyek ini menggunakan transformasi tetap yang terdokumentasi di `scratch/rig_kanade_with_pjsk_weights.py` dan `scratch/check_vertex_order.py`:
- **Unity** (`+X` right, `+Y` up, `+Z` forward) → **Blender**: `bx = -ux`, `by = -uz`, `bz = uy`
- **Unity** → **GLB / Trimesh**: `gx = -ux`, `gy = uy`, `gz = uz`
- **Blender** → **GLB / Trimesh**: `x = bx`, `y = bz`, `z = -by`

Setiap perubahan pada rigging, bone tail/rotation, atau vertex weight transfer wajib memverifikasi orientasi sumbu di hasil `.glb` akhir.

### C. Proteksi Data & Tidak Ada Git VCS
- Direktori ini **tidak menggunakan Git** (`.git` tidak ada). Perubahan destruktif tidak bisa di-*revert* lewat `git checkout`.
- **Jangan pernah menghapus atau menimpa `*_static_backup.glb`** di `web_viewer/models/MySEKAI/<Unit>/` karena menjadi sumber mesh dasar untuk `scratch/run_stage2_blender_all.py`.
- Sebelum memodifikasi skrip batch yang menulis ke `web_viewer/models/` atau `web_viewer/*.json`, pastikan backup sudah tersedia atau uji terlebih dahulu pada satu karakter / folder `scratch/`.
- Jangan memodifikasi manual file referensi master (`AssetBundleMetaMap`, `files_list.txt`, `mesh_bundles_manifest.json`, `musics_metadata.json`, `music_vocals_metadata.json`).
- File temporary hasil `adb pull` (`temp_*.bundle`) harus selalu dibersihkan setelah diproses agar tidak menumpuk di root/scratch.

### D. Ekspresi Wajah MySEKAI & Integritas Viewer
- Atlas ekspresi wajah (`Face` 2048×2048, `Mouth` 2048×1024) terikat pada koordinat sel `(row, col)` di `scripts/extract_all_character_expressions.py` dan `web_viewer/index.html`.
- Saat memodifikasi model `.glb` MySEKAI atau UI `web_viewer/index.html`, lakukan verifikasi dengan:
  1. **Validasi struktur GLB:** `python scratch\verify_all_31_glbs.py` (memastikan `skins >= 1` serta adanya animasi `'Idle'` dan `'TPose'`).
  2. **Validasi UI & Render Browser:** Jalankan local server `python -m http.server 8080`, lalu jalankan Playwright test seperti `python scratch\test_playwright_nightcord.py` (atau cek console error & render aktual di browser).

---

## 6. Panduan Kerja Agent di Repository Ini

1. **Verifikasi File Eksisting Sebelum Asumsi:** Sebelum memanggil `-executeMethod` pada `unity_extractor/`, pastikan file `.cs` di `Assets/Editor/` benar-benar ada (bukan hanya sisa `.cs.meta`).
2. **Pisahkan Eksperimen dari Skrip Produksi:** Letakkan skrip uji coba, inspeksi satu kali, atau debugging di `scratch/`. Hanya taruh skrip yang stabil, teruji, dan reusable di `scripts/`.
3. **Laporkan Hasil Uji Secara Faktual:** Jika baru menguji satu karakter (misal Kanade atau Ena), nyatakan dengan jelas bahwa verifikasi baru mencakup karakter tersebut—jangan mengklaim seluruh model lolos tanpa menjalankan skrip verifikasi batch (`scratch/verify_all_31_glbs.py`).
