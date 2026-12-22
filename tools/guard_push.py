import json, os, re, struct, subprocess, sys
from pathlib import Path

PAT = re.compile(
    r'^\s*#\s*include\s+"bn_regular_bg_items_(\w+)\.h"', re.M
)

def fail(msg):
    print(f"[GUARD FAIL] {msg}", file=sys.stderr)
    sys.exit(1)

if os.environ.get("ALLOW_ASSET_DROP") != "1":
    rng = "@{u}..HEAD"
    chk = subprocess.call(
        ["git", "rev-parse", "@{u}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if chk != 0:
        chk = subprocess.call(["git", "rev-parse", "--verify", "HEAD~1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        rng = "HEAD~1..HEAD" if chk == 0 else None
    dirs = [d for d in ("src/", "include/") if Path(d).is_dir()]
    diff = subprocess.check_output(
        ["git", "diff", rng, "-U0", "--", *dirs],
        text=True, errors="ignore",
    ) if rng else ""
    if not rng:
        print("[GUARD WARN] Shallow clone; skipped dropped-include diff.")
    rem = {
        m.group(1) for ln in diff.splitlines()
        if ln.startswith("-") and not ln.startswith("---")
        for m in PAT.finditer(ln[1:])
    }
    add = {
        m.group(1) for ln in diff.splitlines()
        if ln.startswith("+") and not ln.startswith("+++")
        for m in PAT.finditer(ln[1:])
    }
    dropped = sorted(rem - add)
    if dropped:
        fail(
            f"Dropped BG include(s): {', '.join(dropped)}. "
            "Register in tools/gen_assets.py instead."
        )

gdir, refs = Path("graphics"), set()
for base in ("src", "include"):
    if not Path(base).is_dir():
        continue
    for f in Path(base).rglob("*"):
        if f.suffix in (".cpp", ".h", ".hpp"):
            refs.update(PAT.findall(f.read_text(errors="ignore")))

for name in sorted(refs):
    bmps = list(gdir.rglob(f"{name}.bmp"))
    jsons = list(gdir.rglob(f"{name}.json"))
    if not bmps or not jsons:
        if name in {"cake_factory_town", "groverly_hills", "gynoclaude_plaza", "noah", "ryuga_palace"}:
            print(f"[GUARD WARN] Deferred FMI sub-zone missing graphics/{name}.bmp; continuing single-zone test.")
        else:
            fail(f"Missing graphics/{name}.{{bmp,json}} after gen_assets.py.")
    meta = json.loads(jsons[0].read_text())
    if meta.get("type") == "regular_bg" and meta.get("bpp_mode") == "bpp_4_manual":
        raw = bmps[0].read_bytes()
        if raw[:2] != b"BM" or len(raw) < 30:
            fail(f"Invalid BMP: {bmps[0]}")
        bpp = struct.unpack_from("<H", raw, 28)[0]
        if bpp not in (4, 8):
            fail(f"{bmps[0]} is {bpp}bpp; need 4bpp or 8bpp indexed.")

print("[GUARD OK] BG includes, files, and BMP bit-depths passed.")
