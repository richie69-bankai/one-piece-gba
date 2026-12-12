import os
from PIL import Image

def convert_to_gba_sprite(image_path, output_path, cell_width, cell_height, rows, cols, remove_corner_watermark=False):
    img = Image.open(image_path).convert("RGBA")
    w, h = img.size
    
    # Target canvas for clean sprite sheet
    sheet_w = cell_width * cols
    sheet_h = cell_height * rows
    out_img = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

    # Background removal: map #122472 (and blue tolerances) to transparent
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            # Detect dark blue background
            if r < 35 and g < 45 and b > 90:
                pixels[x, y] = (0, 0, 0, 0)

    # Slice grid into standardized GBA cells
    grid_w = w / cols
    grid_h = h / rows

    for r in range(rows):
        for c in range(cols):
            x0 = int(c * grid_w)
            y0 = int(r * grid_h)
            x1 = int((c + 1) * grid_w)
            y1 = int((r + 1) * grid_h)
            
            cell = img.crop((x0, y0, x1, y1)).resize((cell_width, cell_height), Image.NEAREST)
            out_img.paste(cell, (c * cell_width, r * cell_height))

    # Clean corner watermarks (e.g. bottom-right sparkle on Morgan/combat sheets)
    if remove_corner_watermark:
        out_pixels = out_img.load()
        for y in range(sheet_h - 12, sheet_h):
            for x in range(sheet_w - 12, sheet_w):
                out_pixels[x, y] = (0, 0, 0, 0)

    # Quantize to GBA 16-color indexed palette
    indexed = out_img.convert("P", palette=Image.ADAPTIVE, colors=16)
    indexed.save(output_path)
    print(f"Saved GBA-ready sheet to {output_path} ({sheet_w}x{sheet_h}, 16 colors)")

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    
    # Process assets
    convert_to_gba_sprite("assets/foosha_npcs.png", "assets/npcs.png", 32, 32, 4, 4)
    convert_to_gba_sprite("assets/boat_props.png", "assets/boat.png", 32, 32, 4, 4)
    convert_to_gba_sprite("assets/sea_king.png", "assets/sea_king.png", 64, 64, 4, 4)
    convert_to_gba_sprite("assets/luffy_walk.png", "assets/luffy.png", 32, 32, 4, 4)
    convert_to_gba_sprite("assets/morgan_boss.png", "assets/morgan.png", 64, 64, 4, 4, True)
