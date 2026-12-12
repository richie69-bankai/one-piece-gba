import json
import os
from collections import deque
from PIL import Image, ImageDraw
​RAW_DIR = "raw_png"
OUT_DIR = "graphics"
BG_TOLERANCE = 52
TRANS_RGB = (255, 0, 255)  # Palette Index 0 = GBA Transparent
​(base_name_in_raw_png, out_name_in_graphics, frame_size, rows_to_keep, clean_r3c3)
​SPRITE_SPECS = [
("luffy_walk",        "luffy_walk",        32, 3, False),  # Rows 0..2 only (Walk)
("luffy_combat_side", "luffy_combat_side", 32, 4, True),
("luffy_combat_ud",   "luffy_combat_ud",   32, 4, True),
("morgan_boss",       "morgan_boss",       64, 4, True),
("foosha_npcs",       "foosha_npcs",       32, 4, False),
("boat_props",        "boat_props",        32, 4, True),
("sea_king",          "sea_king",          64, 4, True),
]
​def find_raw_file(base_name):
for ext in (".png", ".jpg", ".jpeg", ".webp", ".PNG", ".JPG"):
path = os.path.join(RAW_DIR, base_name + ext)
if os.path.exists(path):
return path
return None
​def clean_cell(img, is_r3c3=False):
im = img.convert("RGBA")
w, h = im.size
px = im.load()
​corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
tol_sq = BG_TOLERANCE * BG_TOLERANCE
​visited = set()
q = deque()
for x in range(w):
q.append((x, 0))
q.append((x, h - 1))
for y in range(h):
q.append((0, y))
q.append((w - 1, y))
​while q:
x, y = q.popleft()
if (x, y) in visited:
continue
visited.add((x, y))
r, g, b, a = px[x, y]
if a == 0 or (r - bg[0])  2 + (g - bg[1])  2 + (b - bg[2])  2 <= tol_sq:
px[x, y] = (0, 0, 0, 0)
for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in visited:
q.append((nx, ny))
​if is_r3c3:
for y in range(int(h * 0.86), h):
for x in range(int(w * 0.86), w):
r, g, b, a = px[x, y]
if a > 0:
mx, mn = max(r, g, b), min(r, g, b)
if mx > 125 and (mx - mn) / max(1, mx) < 0.42:
px[x, y] = (0, 0, 0, 0)
return im
​def save_gba_4bpp_bmp(rgba_img, out_bmp_path):
"""Strictly places TRANS_RGB at palette index 0 and opaque colors in 1..15."""
w, h = rgba_img.size
rgba = rgba_img.convert("RGBA")
alpha = rgba.split()[3]
​# Quantize opaque RGB to 15 colors
rgb_only = Image.new("RGB", (w, h), (16, 16, 16))
rgb_only.paste(rgba, mask=alpha)
quant = rgb_only.quantize(colors=15, method=Image.MEDIANCUT)
​q_pal = quant.getpalette()[: 15 * 3]
while len(q_pal) < 15 * 3:
q_pal.extend([0, 0, 0])
​full_pal = list(TRANS_RGB) + q_pal
while len(full_pal) < 256 * 3:
full_pal.extend([0, 0, 0])
​out = Image.new("P", (w, h), 0)
out.putpalette(full_pal)
​q_px = quant.load()
a_px = alpha.load()
o_px = out.load()
for y in range(h):
for x in range(w):
if a_px[x, y] >= 128:
o_px[x, y] = q_px[x, y] + 1
else:
o_px[x, y] = 0
​out.save(out_bmp_path, format="BMP")
​def build_sprite_strip(base_name, out_name, size, rows, clean_r3c3):
src_path = find_raw_file(base_name)
total_frames = rows * 4
strip = Image.new("RGBA", (size, size * total_frames), (0, 0, 0, 0))
​if src_path:
print(f"[OK] Processing {src_path} -> graphics/{out_name}.bmp ({size}x{size}, {total_frames} frames)")
src = Image.open(src_path).convert("RGBA")
cw, ch = src.width // 4, src.height // 4
idx = 0
for r in range(rows):
for c in range(4):
cell = src.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
cell = clean_cell(cell, is_r3c3=(clean_r3c3 and r == 3 and c == 3))
cell = cell.resize((size, size), Image.NEAREST)
strip.paste(cell, (0, idx * size))
idx += 1
else:
print(f"[FALLBACK] {base_name} not found in raw_png/, generating placeholder strip.")
draw = ImageDraw.Draw(strip)
for i in range(total_frames):
y0 = i * size
draw.rectangle([4, y0 + 4, size - 5, y0 + size - 5], fill=(220, 60, 60, 255), outline=(250, 210, 40, 255))
​bmp_path = os.path.join(OUT_DIR, f"{out_name}.bmp")
json_path = os.path.join(OUT_DIR, f"{out_name}.json")
save_gba_4bpp_bmp(strip, bmp_path)
with open(json_path, "w") as f:
json.dump({"type": "sprite", "height": size, "bpp_mode": "bpp_4"}, f, indent=2)
​def generate_backgrounds():
# 1. Foosha Village Port (256x256)
img = Image.new("RGBA", (256, 256), (34, 118, 200, 255))
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 256, 130], fill=(72, 168, 86, 255))      # Grass
d.rectangle([0, 120, 256, 148], fill=(217, 185, 123, 255))  # Sand beach
d.rectangle([92, 132, 164, 240], fill=(154, 102, 56, 255))  # Wooden pier
for y in range(136, 240, 8):
d.line([92, y, 164, y], fill=(102, 62, 32, 255))
save_bg(img, "bg_foosha")
​# 2. Sea King Ocean Minigame (256x256)
img = Image.new("RGBA", (256, 256), (92, 184, 242, 255))
d = ImageDraw.Draw(img)
d.rectangle([0, 128, 256, 256], fill=(24, 96, 186, 255))
for y in range(136, 256, 16):
for x in range(0, 256, 32):
d.rectangle([x + 4, y, x + 20, y + 3], fill=(160, 224, 255, 255))
save_bg(img, "bg_ocean")
​# 3. East Blue Open Sea Overworld (256x256)
img = Image.new("RGBA", (256, 256), (26, 104, 194, 255))
d = ImageDraw.Draw(img)
d.ellipse([12, 164, 88, 236], fill=(72, 168, 86, 255), outline=(217, 185, 123, 255))   # Dawn Island
d.ellipse([172, 20, 244, 92], fill=(194, 168, 120, 255), outline=(100, 116, 139, 255)) # Shells Town
save_bg(img, "bg_overworld")
​# 4. Shells Town 153rd Marine Base Courtyard (256x256)
img = Image.new("RGBA", (256, 256), (214, 190, 147, 255))
d = ImageDraw.Draw(img)
for y in range(48, 256, 16):
for x in range(0, 256, 16):
if ((x // 16) + (y // 16)) % 2 == 0:
d.rectangle([x, y, x + 15, y + 15], fill=(203, 177, 132, 255))
d.rectangle([0, 0, 256, 48], fill=(100, 116, 139, 255))
d.rectangle([124, 42, 132, 72], fill=(120, 53, 15, 255))  # Execution pole
d.rectangle([114, 50, 142, 56], fill=(120, 53, 15, 255))
save_bg(img, "bg_shells_town")
​def save_bg(rgba_img, out_name):
bmp_path = os.path.join(OUT_DIR, f"{out_name}.bmp")
json_path = os.path.join(OUT_DIR, f"{out_name}.json")
save_gba_4bpp_bmp(rgba_img, bmp_path)
with open(json_path, "w") as f:
json.dump({"type": "regular_bg", "bpp_mode": "bpp_4"}, f, indent=2)
​def generate_ui_bars():
# 4 frames of 32x8 HP / Poise / Alert bars
strip = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
d = ImageDraw.Draw(strip)
d.rectangle([0, 0, 31, 7], fill=(239, 68, 68, 255))   # Frame 0: Red HP
d.rectangle([0, 8, 31, 15], fill=(245, 158, 11, 255)) # Frame 1: Amber Poise
d.rectangle([0, 16, 31, 23], fill=(56, 189, 248, 255))# Frame 2: Cyan Guard
d.rectangle([0, 24, 31, 31], fill=(250, 204, 21, 255))# Frame 3: Gold Parry/Alert
save_gba_4bpp_bmp(strip, os.path.join(OUT_DIR, "ui_bars.bmp"))
with open(os.path.join(OUT_DIR, "ui_bars.json"), "w") as f:
json.dump({"type": "sprite", "height": 8, "bpp_mode": "bpp_4"}, f, indent=2)
​if name == "main":
os.makedirs(OUT_DIR, exist_ok=True)
for spec in SPRITE_SPECS:
build_sprite_strip(*spec)
generate_backgrounds()
generate_ui_bars()
print("All GBA 4bpp sprites & backgrounds generated in graphics/!")
