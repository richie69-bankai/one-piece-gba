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

# =============================================================================
# ALABASTA FULL ISLAND (2048x1024 -> 8 CONNECTED 512x512 9-BANK 4BPP ZONES)
# =============================================================================
_ALA_SRC = "raw_maps/alabasta/arabasta_2048x1024.png"
_ALA_ZONES = [
    ("bg_ala_nw_lagoon",       0, 0),  # (r=0, c=0) NW Oasis Lagoon & Pyramid West
    ("bg_ala_pyramid_north",   0, 1),  # (r=0, c=1) Ziggurat / Pyramid & North River
    ("bg_ala_alubarna_falls",  0, 2),  # (r=0, c=2) NE Alubarna Fortress, Stairs & Waterfall
    ("bg_ala_east_camp",       0, 3),  # (r=0, c=3) NE Alubarna East & East Camp
    ("bg_ala_west_mesas",      1, 0),  # (r=1, c=0) SW/W Mesas & Western Oasis
    ("bg_ala_central_ruins",   1, 1),  # (r=1, c=1) Central Ruins & Sandora River
    ("bg_ala_nanohana_harbor", 1, 2),  # (r=1, c=2) Nanohana Harbor, Quay & Piers (Spawn)
    ("bg_ala_se_coast",        1, 3),  # (r=1, c=3) SE Coast & East Camp South
]

if os.path.exists(_ALA_SRC):
    _need_ala = [z for z in _ALA_ZONES if not (os.path.exists(f"graphics/{z[0]}.bmp") and os.path.exists(f"graphics/{z[0]}.json"))]
    if _need_ala:
        import sys as _sys
        import numpy as _np
        _sys.path.insert(0, "tools")
        import img_to_gba_map as _i2g
        _full_arr = _np.array(_PILImage.open(_ALA_SRC).convert("RGB"), dtype=_np.uint8)
        for _zname, _zr, _zc in _need_ala:
            _sub = _i2g.snap_gba_15bit(_full_arr[_zr * 512 : (_zr + 1) * 512, _zc * 512 : (_zc + 1) * 512])
            _tb, _tl, _pal = _i2g.quantize_4bpp_multibank(_sub, num_banks=9)
            _idx, _recon, _st = _i2g.dedup_and_merge_tiles(_sub, _tb, _tl, _pal, max_tiles=960)
            _nt = _i2g.verify_gba_4bpp_bmp(_idx, _pal, num_banks=9, max_tiles=960, label=_zname)
            _i2g.write_bmp_8bpp(f"graphics/{_zname}.bmp", _idx, 512, 512, _pal)
            _i2g.write_butano_json(f"graphics/{_zname}.json", colors_count=len(_pal))
            print(f"[ALA OK] graphics/{_zname}.bmp (512x512, 9b/{len(_pal)}c) | tiles={_nt}/960 | PSNR={_st.get('psnr_db', _st.get('psnr', 0)):.2f} dB")

# =============================================================================
# DAWN ISLAND FULL ISLAND (3072x3072 -> 12x12 GRID OF 256x256 4BPP CHUNKS)
# Max raw unique 8x8 tiles per 256x256 chunk is 910 <= 960 -> ZERO lossy tile
# merging! Shared 9-bank (144-color) 15-bit GBA master palette prevents border
# seam pops; pure-ocean chunks share a single 2-tile bg_dawn_ocean.bmp.
# =============================================================================
_DAWN_SRC = "raw_maps/dawn_island/dawn_island_3072x3072.png"

if os.path.exists(_DAWN_SRC):
    _need_ocean = not (os.path.exists("graphics/bg_dawn_ocean.bmp") and os.path.exists("graphics/bg_dawn_ocean.json"))
    # Check if we need to generate any 256x256 chunk (fast check via sentinel chunk c7_9 Foosha)
    _need_chunks = _need_ocean or not (os.path.exists("graphics/bg_dawn_c7_9.bmp") and os.path.exists("graphics/bg_dawn_c7_9.json"))
    if _need_chunks:
        import sys as _sys
        import numpy as _np
        _sys.path.insert(0, "tools")
        import img_to_gba_map as _i2g
        _dawn_arr = _i2g.snap_gba_15bit(_np.array(_PILImage.open(_DAWN_SRC).convert("RGB"), dtype=_np.uint8))
        # Build one shared 9-bank (144-color) 15-bit GBA master palette across the full 3072x3072 map
        _sample_blocks = _dawn_arr.reshape(384, 8, 384, 8, 3)[::6, :, ::6, :, :].reshape(512, 512, 3)
        _, _, _dawn_pal = _i2g.quantize_4bpp_multibank(_sample_blocks, num_banks=9, em_iters=12, seed=42)
        _banks_rgb = _np.array([[_dawn_pal[b * 16 + s] for s in range(1, 16)] for b in range(9)], dtype=_np.float32)
        _pw = _i2g.PERCEPTUAL_SQRT_W.astype(_np.float32)
        _banks_w = _banks_rgb * _pw[None, None, :]

        def _quantize_dawn_256(_sub, _label):
            _tiles = _sub.reshape(32, 8, 32, 8, 3).transpose(0, 2, 1, 3, 4).reshape(1024, 64, 3)
            _keys = (_tiles[..., 0].astype(_np.int32) << 16) | (_tiles[..., 1].astype(_np.int32) << 8) | _tiles[..., 2].astype(_np.int32)
            _uk, _inv = _np.unique(_keys.reshape(-1), return_inverse=True)
            _tcid = _inv.reshape(1024, 64)
            _urgb = _np.stack([((_uk >> 16) & 0xFF), ((_uk >> 8) & 0xFF), (_uk & 0xFF)], axis=1).astype(_np.float32)
            _uw = _urgb * _pw[None, :]
            _best_err_b = _np.empty((9, len(_uk)), dtype=_np.float32)
            _best_slot_b = _np.empty((9, len(_uk)), dtype=_np.uint8)
            for _b in range(9):
                _diff = _uw[:, None, :] - _banks_w[_b][None, :, :]
                _d2 = (_diff * _diff).sum(axis=2)
                _sl = _np.argmin(_d2, axis=1)
                _best_slot_b[_b] = (_sl + 1).astype(_np.uint8)
                _best_err_b[_b] = _d2[_np.arange(len(_uk)), _sl]
            _tile_bank_err = _best_err_b[:, _tcid].sum(axis=2)
            _tb = _np.argmin(_tile_bank_err, axis=0).astype(_np.uint8)
            _tl = _best_slot_b[_tb[:, None], _tcid].reshape(1024, 8, 8)
            _idx, _recon, _st = _i2g.dedup_and_merge_tiles(_sub, _tb, _tl, _dawn_pal, max_tiles=960)
            _nt = _i2g.verify_gba_4bpp_bmp(_idx, _dawn_pal, num_banks=9, max_tiles=960, label=_label)
            _i2g.write_bmp_8bpp(f"graphics/{_label}.bmp", _idx, 256, 256, _dawn_pal)
            _i2g.write_butano_json(f"graphics/{_label}.json", colors_count=len(_dawn_pal))
            return _nt, _st.get('psnr_db', _st.get('psnr', 0.0))

        if _need_ocean:
            _nt, _psnr = _quantize_dawn_256(_dawn_arr[0:256, 0:256], "bg_dawn_ocean")
            print(f"[DAWN256 OK] graphics/bg_dawn_ocean.bmp (256x256, 9b/144c) | tiles={_nt}/960 | PSNR={_psnr:.2f} dB")

        _max_nt = 0
        _total_nt = 0
        _land_cnt = 0
        for _r in range(12):
            for _c in range(12):
                _sub = _dawn_arr[_r * 256 : (_r + 1) * 256, _c * 256 : (_c + 1) * 256]
                _raw_t = _sub.reshape(32, 8, 32, 8, 3).transpose(0, 2, 1, 3, 4).reshape(1024, 192)
                if len(_np.unique(_raw_t, axis=0)) <= 4:
                    continue  # Pure ocean -> uses shared bg_dawn_ocean
                _cname = f"bg_dawn_c{_r}_{_c}"
                if not (os.path.exists(f"graphics/{_cname}.bmp") and os.path.exists(f"graphics/{_cname}.json")):
                    _nt, _psnr = _quantize_dawn_256(_sub, _cname)
                    _max_nt = max(_max_nt, _nt)
                    _total_nt += _nt
                    _land_cnt += 1
        if _land_cnt:
            print(f"[DAWN256 DONE] Generated {_land_cnt} land/coast 256x256 chunks | max_tiles={_max_nt}/960 | total_tiles={_total_nt}")



