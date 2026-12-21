# One Piece GBA Repo Rules (Mandatory)
1. NEVER drop, remove, or revert a requested asset from `raw_maps/`, `graphics/`, or `src/` just to make CI pass. If `tools/gen_assets.py` wipes or skips a file, register it in `tools/gen_assets.py` instead.
2. NEVER claim a task is "done" or "no issues" until YOU have run and verified:
   - `python3 tools/gen_assets.py`
   - `python3 tools/check_masks.py`
   - `git status -s` (confirming all intended `raw_maps/`, `graphics/`, `tools/`, and `src/` files are staged/committed)
   - `git push`
   - `gh run watch` (must finish green)
3. If `gh run watch` fails, inspect the failure with `gh run view --log-failed`, fix the root cause, and re-push until CI is green. Do not ask the user to run `git` or `gh` checks manually.
4. Keep edits minimal and modular. Do not rewrite unrelated zones or files.
