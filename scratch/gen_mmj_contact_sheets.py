from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

mmj_dir = Path("web_viewer/debug_tex/characters/More_More_Jump")

# Try to load a nice default font or fallback
try:
    font = ImageFont.truetype("arial.ttf", 22)
    font_small = ImageFont.truetype("arial.ttf", 16)
except Exception:
    font = ImageFont.load_default()
    font_small = font

chars = [c for c in mmj_dir.iterdir() if c.is_dir()]

for char_dir in chars:
    print(f"Generating contact sheets for {char_dir.name}...")
    
    # 1. Face Atlas Contact Sheet (8 rows x 4 cols = 32 cells)
    face_path = char_dir / "face_atlas.png"
    if face_path.exists():
        face_img = Image.open(face_path).convert("RGBA")
        draw = ImageDraw.Draw(face_img)
        
        # Draw grid lines and labels
        # 4 cols (w=2048, each cell 512), 8 rows (h=2048, each cell 256)
        cell_w = 512
        cell_h = 256
        
        for c in range(4):
            x = c * cell_w
            draw.line([(x, 0), (x, 2048)], fill=(0, 255, 255, 128), width=2)
            
        for r in range(8):
            y = r * cell_h
            draw.line([(0, y), (2048, y)], fill=(0, 255, 255, 128), width=2)
            
        # Draw cell coordinates (r from top 0..7 or WebGL row from bottom)
        for r in range(8):
            # WebGL row from bottom is webgl_r = 7 - r
            webgl_r = 7 - r
            for c in range(4):
                label = f"R{r} C{c} (UV y={webgl_r*0.125:.3f}, x={c*0.25:.2f})"
                x = c * cell_w + 10
                y = r * cell_h + 10
                # Draw dark text background box
                draw.rectangle([(x-2, y-2), (x + 280, y + 26)], fill=(0, 0, 0, 180))
                draw.text((x, y), label, fill=(255, 255, 0, 255), font=font_small)
                
        face_img.save(char_dir / "contact_sheet_eyes.png")
        
    # 2. Mouth Atlas Contact Sheet (4 rows x 4 cols = 16 cells)
    mouth_path = char_dir / "mouth_atlas.png"
    if mouth_path.exists():
        mouth_img = Image.open(mouth_path).convert("RGBA")
        draw = ImageDraw.Draw(mouth_img)
        
        # 4 cols (w=2048, cell_w=512), 4 rows (h=1024, cell_h=256)
        cell_w = 512
        cell_h = 256
        
        for c in range(4):
            x = c * cell_w
            draw.line([(x, 0), (x, 1024)], fill=(255, 0, 255, 128), width=2)
            
        for r in range(4):
            y = r * cell_h
            draw.line([(0, y), (2048, y)], fill=(255, 0, 255, 128), width=2)
            
        for r in range(4):
            webgl_r = 3 - r
            for c in range(4):
                label = f"R{r} C{c} (UV y={webgl_r*0.25:.2f}, x={c*0.25:.2f})"
                x = c * cell_w + 10
                y = r * cell_h + 10
                draw.rectangle([(x-2, y-2), (x + 280, y + 26)], fill=(0, 0, 0, 180))
                draw.text((x, y), label, fill=(255, 255, 255, 255), font=font_small)
                
        mouth_img.save(char_dir / "contact_sheet_mouths.png")

print("All MMJ contact sheets generated successfully!")
