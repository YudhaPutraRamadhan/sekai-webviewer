# SEKAI STUDIO — Project SEKAI Asset Pipeline & 3D Web Viewer

Source code repository for **Project SEKAI: COLORFUL STAGE!** (`com.sega.pjsekai`) technical asset research, MySEKAI Chibi rigging/animation baking (Unity + Blender), and the modular **SEKAI STUDIO** 3D web viewer.

> [!IMPORTANT]
> **Copyright & Asset Notice:**
> This repository contains **source code only**. No copyrighted game assets, 3D meshes (`.glb`), textures, audio, or Unity `AssetBundle` files are included. All Project SEKAI assets belong to **SEGA**, **Colorful Palette**, and **Crypton Future Media**. Intended strictly for personal technical research and educational purposes.

---

## Project Structure

```text
.
├── scripts/                  # Core extraction, catalog, and assembly scripts (UnityPy / Python)
├── scratch/                  # Batch rigging, Blender animation baking, and GLB verification scripts
├── unity_extractor/          # Unity 6000.6.0f1 Editor scripts for sampling AnimationClips
│   └── Assets/Editor/        # Custom C# batchmode clip samplers
├── web_viewer/               # SEKAI STUDIO web application (Tailwind + Three.js r128)
│   ├── index.html            # Clean HTML shell
│   ├── css/styles.css        # Custom viewer styles
│   └── js/
│       ├── state.js          # Shared app & 3D engine state
│       ├── navigation.js     # Tab & viewport UI controls
│       ├── app.js            # Render loop (auto-blink, breathing, look-at) & bootstrap
│       ├── data/             # Expression UV offset maps & animation display metadata
│       ├── mysekai/          # MySEKAI catalog, animation playback, & expression controllers
│       ├── three/            # Three.js WebGL scenes, lighting, camera presets & snapshots
│       └── galleries/        # Cards, Stamps & 3D Live galleries
├── PROJECT_SEKAI_DATAMINING_GUIDE.md
└── requirements.txt
```

---

## Requirements

- **Python 3.11+** (`pip install -r requirements.txt`) — plus `numpy`, `scipy`, `trimesh`, `playwright` for rigging/verification scripts.
- **Blender 5.3+** — headless animation baking (`--background --python <script.py>`).
- **Unity 6000.6.0f1** (optional) — for sampling `AnimationClip` bone transforms from local bundles via `unity_extractor/`.

---

## Running the Web Viewer Locally

Place your own locally extracted `.glb` models in `web_viewer/models/` and start a static server from the repository root:

```bash
python scripts/serve_viewer.py
```

*(Uses `Accept-Ranges` / `206 Partial Content` so audio seeking/rewinding works properly in the Music Player.)*

Then open `http://localhost:8080/web_viewer/index.html` in your browser.
