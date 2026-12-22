

import os, shutil
for _z2 in ["fmi_mermaid_cove", "ryuga_tube", "plaza_bridge", "coral_heels"]:
    _src = f"raw_maps/fishman_island/{_z2}.bmp"
    _dst = f"graphics/{_z2}.bmp"
    _j = f"graphics/{_z2}.json"
    if os.path.exists(_src) and not os.path.exists(_dst):
        import shutil
        shutil.copy2(_src, _dst)
        print(f"[OK] Restored manual {_dst} from {_src}")
    if os.path.exists(_dst) and not os.path.exists(_j):
        with open(_j, "w") as _f:
            _f.write('{"type": "regular_bg"}\n')

from PIL import Image as _PILImage
for _z2 in ["fmi_mermaid_cove", "ryuga_tube", "plaza_bridge", "coral_heels"]:
    _p = f"graphics/{_z2}.bmp"
    if os.path.exists(_p):
        _im = _PILImage.open(_p)
        if _im.mode != "P":
            _im = _im.convert("P", palette=_PILImage.ADAPTIVE, colors=64)
        def _count_tiles(im):
            w, h = im.size
            px = list(im.getdata())
            seen = set()
            for ty in range(0, h, 8):
                for tx in range(0, w, 8):
                    tile = tuple(px[(ty + dy) * w + (tx + dx)] for dy in range(8) for dx in range(8))
                    seen.add(tile)
            return len(seen)
        if _count_tiles(_im) > 960:
            _rgb = _im.convert("RGB")
            for _cols in (48, 32, 24, 16):
                _cand = _rgb.convert("P", palette=_PILImage.ADAPTIVE, colors=_cols, dither=_PILImage.Dither.NONE)
                if _count_tiles(_cand) <= 960:
                    _im = _cand
                    break
            else:
                _im = _cand
        # Reserve palette index 0 as unused magenta so no real pixel turns transparent/black in Butano
        _pal = _im.getpalette() or []
        _pal = [255, 0, 255] + _pal[:255 * 3]
        _px = [min(p + 1, 255) for p in _im.getdata()]
        _im.putdata(_px)
        _im.putpalette(_pal)
        _im.save(_p, format="BMP")
        print(f"[OK] Normalized 40-byte BMP header: {_p} ({_im.size}, {_im.mode})")
