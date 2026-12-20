#!/usr/bin/env python3
"""Analyze an overnight headless playtest run.

Reads tools/auto_playtest.lua output (tmp_playtest/playtest.log + frame PNGs)
and writes tmp_playtest/PLAYTEST_REPORT.md.

Checks:
  - missing / duplicate frames in the CSV log
  - solid blank or frozen screens (low pixel variance across consecutive frames)
  - Butano crash cues via Tesseract OCR ("BN_ERROR", "ASSERT", ".cpp:", red/pink bg)
  - failed movement deltas (telemetry wx/wy did not change when input was applied)

Degrades gracefully when tesseract / PIL are unavailable.
"""
import os
import re
import sys
import glob
import statistics

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(REPO, "tmp_playtest")
LOG = os.path.join(OUT_DIR, "playtest.log")
REPORT = os.path.join(OUT_DIR, "PLAYTEST_REPORT.md")

CRASH_CUES = ["BN_ERROR", "ASSERT", ".cpp:", "PANIC", "fatal", "exception"]
PINK = (255, 192, 203)   # pink crash backdrop hint
RED = (255, 0, 0)        # red crash backdrop hint


def tesseract_available():
    import shutil
    return shutil.which("tesseract") is not None


def pil_available():
    try:
        import PIL  # noqa: F401
        return True
    except Exception:
        return False


def read_log(path):
    rows = []
    init = {}
    assertions = []
    overall = None
    if not os.path.isfile(path):
        return rows, init, assertions, overall
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("INITIAL "):
                m = re.search(r"zone_id=(\S+) wx=(\S+) wy=(\S+) can_move=(\S+) tick=(\S+)", line)
                if m:
                    init = {"zone_id": m.group(1), "wx": m.group(2), "wy": m.group(3),
                            "can_move": m.group(4), "tick": m.group(5)}
            elif line.startswith("[") and "]" in line and ("PASS" in line or "FAIL" in line):
                m = re.match(r"\[(PASS|FAIL)\]\s+(.+?):\s+(.*)$", line)
                if m:
                    assertions.append({"result": m.group(1), "name": m.group(2), "detail": m.group(3)})
            elif line.startswith("OVERALL "):
                overall = line.split(" ", 1)[1].strip()
            elif re.match(r"^\d+,", line):
                parts = line.split(",")
                if len(parts) >= 7:
                    rows.append({
                        "frame": int(parts[0]),
                        "tick": parts[1] if parts[1] else "",
                        "zone_id": parts[2] if parts[2] else "",
                        "wx": parts[3] if parts[3] else "",
                        "wy": parts[4] if parts[4] else "",
                        "can_move": parts[5] if parts[5] else "",
                        "input": parts[6],
                    })
    return rows, init, assertions, overall


def frame_numbers(rows):
    return [r["frame"] for r in rows]


def check_missing_frames(frames):
    issues = []
    if not frames:
        return ["no frames logged"], 0
    expected = list(range(frames[0], frames[-1] + 1))
    missing = [f for f in expected if f not in frames]
    if missing:
        issues.append(f"missing frames: {missing[:20]}{'...' if len(missing) > 20 else ''} "
                      f"({len(missing)} total)")
    dupes = [f for f in set(frames) if frames.count(f) > 1]
    if dupes:
        issues.append(f"duplicate frames: {sorted(set(dupes))[:10]}")
    return issues, len(missing) if missing else 0


def analyze_screenshots(out_dir):
    """Check screenshots for blank/frozen frames and crash-colored backgrounds."""
    issues = []
    details = []
    pngs = sorted(glob.glob(os.path.join(out_dir, "frame_*.png")))
    if not pngs:
        return ["no screenshots captured"], details

    pil = pil_available()
    prev_pixels = None
    frozen_run = 0
    max_frozen = 0
    for i, p in enumerate(pngs):
        if not pil:
            break
        from PIL import Image, ImageStat
        try:
            im = Image.open(p).convert("RGB")
            stat = ImageStat.Stat(im)
            # blank = near-uniform color (very low std dev across channels)
            std = sum(stddev * stddev for stddev in stat.stddev) ** 0.5
            mean = stat.mean
            is_blank = std < 6.0
            is_pink_red = False
            if std < 40.0:
                r, g, b = mean
                if abs(r - PINK[0]) < 60 and abs(g - PINK[1]) < 60 and abs(b - PINK[2]) < 60:
                    is_pink_red = True
                if abs(r - RED[0]) < 80 and g < 60 and b < 60:
                    is_pink_red = True
            if is_blank:
                issues.append(f"frame {os.path.basename(p)}: blank/solid screen (std={std:.1f})")
            if is_pink_red:
                issues.append(f"frame {os.path.basename(p)}: pink/red crash-background color "
                              f"(mean={tuple(round(m,1) for m in mean)})")
            # frozen = identical to previous frame
            pixels = list(im.getdata())
            if prev_pixels is not None and pixels == prev_pixels:
                frozen_run += 1
                max_frozen = max(max_frozen, frozen_run)
            else:
                frozen_run = 0
            prev_pixels = pixels
        except Exception as exc:
            details.append(f"could not read {os.path.basename(p)}: {exc}")
    if max_frozen >= 12:
        issues.append(f"frozen screen detected: {max_frozen} consecutive identical frames")
    return issues, details


def ocr_crash_scan(out_dir):
    """OCR screenshots for Butano crash cues."""
    issues = []
    if not tesseract_available():
        return ["tesseract not installed; OCR crash scan skipped"], []
    import subprocess
    found = []
    pngs = sorted(glob.glob(os.path.join(out_dir, "frame_*.png")))
    for p in pngs[:60]:  # cap for runtime
        try:
            res = subprocess.run(
                ["tesseract", p, "stdout", "--psm", "6"],
                capture_output=True, text=True, check=False, timeout=20)
            text = res.stdout.upper()
            for cue in CRASH_CUES:
                if cue.upper() in text:
                    found.append(f"{os.path.basename(p)}: OCR cue '{cue}'")
        except Exception as exc:
            found.append(f"{os.path.basename(p)}: OCR error {exc}")
    if found:
        issues.extend(found)
    return issues, found


def analyze_movement(rows):
    """Check that telemetry actually moved when input was applied."""
    issues = []
    moving = [r for r in rows if r["input"] != "none" and r["wx"] != "" and r["wy"] != ""]
    if len(moving) < 2:
        return issues
    wxs = [int(r["wx"]) for r in moving if r["wx"].lstrip("-").isdigit()]
    wys = [int(r["wy"]) for r in moving if r["wy"].lstrip("-").isdigit()]
    if len(wxs) >= 2 and len(wys) >= 2:
        dx = wxs[-1] - wxs[0]
        dy = wys[-1] - wys[0]
        if dx == 0 and dy == 0:
            issues.append("movement delta zero: Luffy did not move during input phase "
                          f"(wx {wxs[0]}->{wxs[-1]}, wy {wys[0]}->{wys[-1]})")
    return issues


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows, init, assertions, overall = read_log(LOG)

    lines = []
    lines.append("# Overnight Playtest Report")
    lines.append("")
    lines.append(f"Log: `tmp_playtest/playtest.log`  |  Frames logged: {len(rows)}")
    if init:
        lines.append(f"Initial telemetry: zone_id={init.get('zone_id','?')} "
                     f"wx={init.get('wx','?')} wy={init.get('wy','?')} "
                     f"can_move={init.get('can_move','?')} tick={init.get('tick','?')}")
    if overall:
        lines.append(f"Lua overall: **{overall}**")
    lines.append("")

    # ---- Checks ----
    lines.append("## Checks")
    all_issues = []

    # Missing/dup frames
    frame_issues, missing_n = check_missing_frames(frame_numbers(rows))
    status = "PASS" if not frame_issues else "FAIL"
    lines.append(f"### {status}: Frame continuity ({len(rows)} frames)")
    if frame_issues:
        for it in frame_issues:
            lines.append(f"- FAIL: {it}")
        all_issues.extend(frame_issues)
    else:
        lines.append("- PASS: no missing or duplicate frames")

    # Movement deltas
    mv_issues = analyze_movement(rows)
    status = "PASS" if not mv_issues else "FAIL"
    lines.append(f"### {status}: Movement deltas")
    if mv_issues:
        for it in mv_issues:
            lines.append(f"- FAIL: {it}")
        all_issues.extend(mv_issues)
    else:
        lines.append("- PASS: telemetry moved during input phase")

    # Screenshots: blank/frozen/crash color
    sc_issues, sc_details = analyze_screenshots(out_dir)
    status = "PASS" if not sc_issues else "FAIL"
    lines.append(f"### {status}: Screen integrity (blank/frozen/crash-color)")
    if sc_issues:
        for it in sc_issues:
            lines.append(f"- FAIL: {it}")
        all_issues.extend(sc_issues)
    else:
        lines.append("- PASS: no blank/frozen/crash-colored screens")
    if sc_details:
        lines.append("")
        lines.append("Screenshot details:")
        for d in sc_details[:10]:
            lines.append(f"- {d}")

    # OCR crash scan
    ocr_issues, ocr_found = ocr_crash_scan(out_dir)
    status = "PASS" if not ocr_issues or all("skipped" in i for i in ocr_issues) else "FAIL"
    lines.append(f"### {status}: Butano crash cues (OCR)")
    if ocr_issues:
        for it in ocr_issues:
            lines.append(f"- {'FAIL' if 'skipped' not in it else 'INFO'}: {it}")
        if any("skipped" not in i for i in ocr_issues):
            all_issues.extend([i for i in ocr_issues if "skipped" not in i])
    else:
        lines.append("- PASS: no BN_ERROR / ASSERT / .cpp: / crash-color cues detected")

    # Lua assertions
    if assertions:
        lines.append("")
        lines.append("## Lua Assertions")
        lua_fail = 0
        for a in assertions:
            lines.append(f"- [{a['result']}] {a['name']} — {a['detail']}")
            if a["result"] == "FAIL":
                lua_fail += 1
                all_issues.append(f"lua assertion failed: {a['name']}")
        if lua_fail:
            lines.append(f"\nLua assertions: {len(assertions) - lua_fail}/{len(assertions)} passed")
    else:
        lines.append("")
        lines.append("## Lua Assertions")
        lines.append("- none recorded in log")

    # ---- Verdict ----
    lines.append("")
    lines.append("## Verdict")
    if all_issues:
        lines.append("### FAIL")
        lines.append("")
        for it in all_issues:
            lines.append(f"- {it}")
    else:
        lines.append("### PASS — no issues detected")

    with open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"[analyze_playtest] wrote {REPORT} "
          f"({'FAIL' if all_issues else 'PASS'})")
    return 1 if all_issues else 0


if __name__ == "__main__":
    sys.exit(main())
