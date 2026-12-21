#!/usr/bin/env bash
set -euo pipefail
gh auth status >/dev/null || { echo "[SHIP FAIL] Run: gh auth login"; exit 1; }
git push
SHA="$(git rev-parse HEAD)"
echo "[SHIP] Waiting for build.yml on ${SHA:0:7}..."
RID=""
for _ in $(seq 1 18); do
  RID="$(gh run list --commit "$SHA" --workflow build.yml --limit 1 --json databaseId --jq '.[0].databaseId // empty')"
  [ -n "$RID" ] && break
  sleep 5
done
[ -n "$RID" ] || { echo "[SHIP FAIL] No build.yml run found for ${SHA:0:7}"; exit 1; }
if ! gh run watch "$RID" --exit-status; then
  mkdir -p tmp_playtest Bugs
  (gh run view "$RID" --log-failed || true) | tail -n 60 > tmp_playtest/last_ci_fail.log
  {
    printf '\n### CI Fail %s (%s, run %s)\n```\n' "$(date -u +%Y-%m-%dT%H:%MZ)" "${SHA:0:7}" "$RID"
    tail -n 25 tmp_playtest/last_ci_fail.log
    printf '```\n'
  } >> Bugs/known_fixes.md
  echo "[SHIP FAIL] Logged to Bugs/known_fixes.md"
  cat tmp_playtest/last_ci_fail.log
  exit 1
fi
echo "[SHIP OK] build.yml run $RID passed (${SHA:0:7})."
