import numpy as np
from PIL import Image
import os

TRANS_KEY = (255, 0, 255)

def check_bmp(path):
    # This reads the BMP as an image; but we need to check the indexed color data.
    # The tools/img_to_gba_map.py writes 8bpp BMPs.
    # PIL can open these, and we can inspect the palette and data.
    img = Image.open(path)
    if img.mode != 'P':
        print(f"  {path}: Not an indexed image (mode={img.mode})")
        return

    # Check palette index 0
    palette = img.getpalette()
    # Palette is flat list of R,G,B [0..767]
    idx0_r = palette[0]
    idx0_g = palette[1]
    idx0_b = palette[2]
    
    print(f"  {path}: Index 0 is ({idx0_r}, {idx0_g}, {idx0_b})")
    if (idx0_r, idx0_g, idx0_b) != TRANS_KEY:
        print(f"    !!! WARNING: Index 0 is not {TRANS_KEY}")

    # Count pixels using index 0
    data = np.array(img)
    count0 = np.sum(data == 0)
    print(f"    Pixels using index 0: {count0}")

files = [
    "graphics/bg_egghead_512.bmp",
    "graphics/bg_eh_zone1_harbor.bmp",
    "graphics/bg_eh_zone2_fabiriophase.bmp",
    "graphics/bg_eh_zone3_scrapyard.bmp",
    "graphics/bg_eh_zone4_frontier_dome.bmp",
    "graphics/bg_eh_zone5_labophase.bmp",
    "graphics/bg_eh_zone6_punk_records.bmp"
]

for f in files:
    if os.path.exists(f):
        check_bmp(f)
    else:
        print(f"  {f}: File not found")
