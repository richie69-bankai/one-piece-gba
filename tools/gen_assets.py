import os, shutil, struct
for _z2 in ["fmi_mermaid_cove", "ryuga_tube", "plaza_bridge", "coral_heels"]:
    _src = f"raw_maps/fishman_island/{_z2}.bmp"
    _dst = f"graphics/{_z2}.bmp"
    _j = f"graphics/{_z2}.json"
    if os.path.exists(_src) and not os.path.exists(_dst):
        shutil.copy2(_src, _dst)
        print(f"[OK] Restored manual {_dst} from {_src}")
    if os.path.exists(_dst) and not os.path.exists(_j):
        with open(_j, "w") as _f:
            _f.write('{"type": "regular_bg"}\n')

from PIL import Image as _PILImage

def _save_bmp_4bpp(im_rgb, path):
    w, h = im_rgb.size
    # Quantize to 15 real colors so slot 0 stays unused magenta (16 colors total = true 4bpp)
    q = im_rgb.convert("P", palette=_PILImage.ADAPTIVE, colors=15, dither=_PILImage.Dither.NONE)
    raw_pal = (q.getpalette() or [])[:15 * 3]
    raw_pal += [0] * (15 * 3 - len(raw_pal))
    # Palette: index 0 = magenta (255,0,255), indices 1..15 = 15 image colors
    pal_entries = [(255, 0, 255)] + [
        (raw_pal[i * 3], raw_pal[i * 3 + 1], raw_pal[i * 3 + 2]) for i in range(15)
    ]
    px = [min(p + 1, 15) for p in q.getdata()]
    row_bytes = (w + 1) // 2
    pad = (4 - (row_bytes % 4)) % 4
    pixel_data = bytearray()
    for y in range(h - 1, -1, -1):
        row = px[y * w : (y + 1) * w]
        for x in range(0, w, 2):
            hi = row[x] & 0x0F
            lo = (row[x + 1] & 0x0F) if (x + 1) < w else 0
            pixel_data.append((hi << 4) | lo)
        if pad:
            pixel_data.extend(b"\x00" * pad)
    pal_bytes = bytearray()
    for r, g, b in pal_entries:
        pal_bytes.extend(struct.pack("<BBBB", b, g, r, 0))
    offset = 14 + 40 + len(pal_bytes)
    file_size = offset + len(pixel_data)
    file_hdr = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, offset)
    dib_hdr = struct.pack("<IIIHHIIIIII", 40, w, h, 1, 4, 0, len(pixel_data), 0, 0, 16, 16)
    with open(path, "wb") as f:
        f.write(file_hdr + dib_hdr + pal_bytes + pixel_data)

for _z2 in ["fmi_mermaid_cove", "ryuga_tube", "plaza_bridge", "coral_heels"]:
    _p = f"graphics/{_z2}.bmp"
    if os.path.exists(_p):
        _im = _PILImage.open(_p).convert("RGB")
        _save_bmp_4bpp(_im, _p)
        print(f"[OK] Saved true 4bpp 40-byte BMP: {_p} ({_im.size}, 15 colors + index 0 magenta)")
