# One Piece GBA — Mandatory Rules & Self-Learning Loop

## 1. Read Past Mistakes FIRST (Every Session)
Before editing any file, ALWAYS read `Bugs/known_fixes.md` and run `git log --oneline -n 10`. Never repeat a logged mistake.

## 2. Known Past Failures (Do Not Repeat)
- **Never drop assets to pass CI (954e417):** If `tools/gen_assets.py` wipes or skips a requested asset (like `bg_fmi_entrance`), register it in `tools/gen_assets.py`. Never delete `#include` or BG references.
- **No uninitialized BGs (e93badc, d3464c6, b067b98):** Use `bn::optional<bn::regular_bg_ptr>` for optional layers (like `bg_fg` on FMI slot 5) and verify every `if(bg_fg)` / `->` access before committing.
- **Correct BMP format (302f544):** Butano `bpp_4_manual` `regular_bg` requires 8bpp indexed BMPs, never raw 32bpp BMPs.
- **Verify collision walkability (8c0487c, 4c0c5ff, 45958a9):** Never block stairs, landings, bridges, or gates; always run `python3 tools/check_masks.py`.

## 3. Self-Learning Rule (Log Every Failure)
If ANY edit, `gen_assets.py`, `check_masks.py`, `git push`, or `gh run watch` fails:
1. Diagnose the root cause with `gh run view --log-failed` (if CI failed).
2. Append a new entry to `Bugs/known_fixes.md` with:
   - **What failed**
   - **Where (exact file/line)**
   - **Why it happened**
   - **Rule to prevent repeating it**
3. Fix the root cause and commit both the fix and the updated `Bugs/known_fixes.md`.

## 4. Verification Gate
NEVER claim "done" or "no issues" until YOU run and pass:
1. `python3 tools/gen_assets.py`
2. `python3 tools/check_masks.py`
3. `git push`
4. `gh run watch` (must finish green)
