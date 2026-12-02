import json, os

with open("mesh_bundles_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

mysekai_models = [d for d in manifest if "mysekai/character" in d.get("bundle_name", "")]

char_map = {
    '101': ('Ichika_Hoshino', 'Leo_need', 'Ichika Hoshino'),
    '102': ('Saki_Tenma', 'Leo_need', 'Saki Tenma'),
    '103': ('Honami_Mochizuki', 'Leo_need', 'Honami Mochizuki'),
    '104': ('Shiho_Hinomori', 'Leo_need', 'Shiho Hinomori'),
    '105': ('Minori_Hanasato', 'More_More_Jump', 'Minori Hanasato'),
    '106': ('Haruka_Kiritani', 'More_More_Jump', 'Haruka Kiritani'),
    '107': ('Airi_Momoi', 'More_More_Jump', 'Airi Momoi'),
    '108': ('Shizuku_Hinomori', 'More_More_Jump', 'Shizuku Hinomori'),
    '109': ('Kohane_Azusawa', 'Vivid_Bad_Squad', 'Kohane Azusawa'),
    '110': ('An_Shiraishi', 'Vivid_Bad_Squad', 'An Shiraishi'),
    '111': ('Akito_Shinonome', 'Vivid_Bad_Squad', 'Akito Shinonome'),
    '112': ('Toya_Aoyagi', 'Vivid_Bad_Squad', 'Toya Aoyagi'),
    '113': ('Tsukasa_Tenma', 'Wonderlands_Showtime', 'Tsukasa Tenma'),
    '114': ('Emu_Otori', 'Wonderlands_Showtime', 'Emu Otori'),
    '115': ('Nene_Kusanagi', 'Wonderlands_Showtime', 'Nene Kusanagi'),
    '116': ('Rui_Kamishiro', 'Wonderlands_Showtime', 'Rui Kamishiro'),
    '117': ('Kanade_Yoisaki', 'Nightcord_25ji', 'Kanade Yoisaki'),
    '118': ('Mafuyu_Asahina', 'Nightcord_25ji', 'Mafuyu Asahina'),
    '119': ('Ena_Shinonome', 'Nightcord_25ji', 'Ena Shinonome'),
    '120': ('Mizuki_Akiyama', 'Nightcord_25ji', 'Mizuki Akiyama'),
    '121': ('Hatsune_Miku_Original', 'Virtual_Singer', 'Hatsune Miku (Original)'),
    '127': ('Hatsune_Miku_Leo_need', 'Leo_need', 'Hatsune Miku (Leo/need)'),
    '128': ('Hatsune_Miku_MMJ', 'More_More_Jump', 'Hatsune Miku (MMJ)'),
    '129': ('Hatsune_Miku_VBS', 'Vivid_Bad_Squad', 'Hatsune Miku (VBS)'),
    '130': ('Hatsune_Miku_WxS', 'Wonderlands_Showtime', 'Hatsune Miku (WxS)'),
    '131': ('Hatsune_Miku_25ji', 'Nightcord_25ji', 'Hatsune Miku (25-ji)'),
    '133': ('Kagamine_Rin_MMJ', 'More_More_Jump', 'Kagamine Rin (MMJ)'),
    '139': ('Kagamine_Len_VBS', 'Vivid_Bad_Squad', 'Kagamine Len (VBS)'),
    '142': ('Megurine_Luka_Leo_need', 'Leo_need', 'Megurine Luka (Leo/need)'),
    '149': ('MEIKO_VBS', 'Vivid_Bad_Squad', 'MEIKO (VBS)'),
    '155': ('KAITO_WxS', 'Wonderlands_Showtime', 'KAITO (WxS)'),
}

already_done = {'117', '118', '119', '120', '131'}

print(f"Total characters: {len(mysekai_models)}")
to_process = []
for item in mysekai_models:
    b_name = item['bundle_name']
    char_id = b_name.split("_")[2]
    info = char_map.get(char_id)
    if char_id not in already_done:
        to_process.append((char_id, info, item['file'], b_name))

print(f"Remaining to process: {len(to_process)}")
for cid, info, file_path, b_name in to_process:
    char_code, unit, display_name = info
    glb_path = os.path.join(r"D:\Project Gabut\Data Mining\web_viewer\models\MySEKAI", unit, f"{char_code}.glb")
    exists = os.path.exists(glb_path)
    print(f" - [{cid}] {display_name} ({unit}) -> {glb_path} (exists: {exists})")
