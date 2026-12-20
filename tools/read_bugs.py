#!/usr/bin/env python3
"""Run tesseract OCR on Bugs/*.png and write Bugs/ocr_report.txt.

Degrades gracefully when tesseract is not installed (lists the PNGs without OCR text).
Run:  python3 tools/read_bugs.py
"""
import os
import subprocess
import glob

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUGS_DIR = os.path.join(REPO, "Bugs")
OUT = os.path.join(BUGS_DIR, "ocr_report.txt")


def tesseract_available():
    return subprocess.run(["which", "tesseract"],
                          capture_output=True, text=True).returncode == 0


def main():
    pngs = sorted(glob.glob(os.path.join(BUGS_DIR, "*.png")))
    blocks = []
    blocks.append("# Bugs screenshot OCR report")
    blocks.append("")
    blocks.append(f"Screenshots found: {len(pngs)}")
    blocks.append("")
    if not tesseract_available():
        blocks.append("NOTE: tesseract is not installed on this host; OCR text omitted.")
        blocks.append("Install tesseract-ocr and re-run `python3 tools/read_bugs.py` to populate.")
        blocks.append("")
        for p in pngs:
            blocks.append(f"- {os.path.relpath(p, REPO)}")
        blocks.append("")
    else:
        for p in pngs:
            rel = os.path.relpath(p, REPO)
            blocks.append(f"## {rel}")
            blocks.append("")
            try:
                res = subprocess.run(
                    ["tesseract", p, "stdout", "--psm", "6"],
                    capture_output=True, text=True, check=False)
                text = res.stdout.strip()
                if text:
                    blocks.append(text)
                else:
                    blocks.append("(no text detected)")
            except Exception as exc:  # pragma: no cover - defensive
                blocks.append(f"(OCR failed: {exc})")
            blocks.append("")
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(blocks) + "\n")
    print(f"[read_bugs] wrote {OUT} ({len(pngs)} pngs, tesseract={'yes' if tesseract_available() else 'no'})")


if __name__ == "__main__":
    main()
