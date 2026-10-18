#!/usr/bin/env bash
# approve.sh — run this YOURSELF (not Claude) after reading a phase PLAN.md.
# Usage: scripts/approve.sh P02 ["optional note"]
set -euo pipefail
PHASE="${1:?usage: scripts/approve.sh PNN [note]}"
NOTE="${2:-}"
DIR=$(ls -d docs/phases/"${PHASE}"-* 2>/dev/null | head -n1 || true)
[[ -n "$DIR" && -f "$DIR/PLAN.md" ]] || { echo "No PLAN.md found for $PHASE under docs/phases/"; exit 1; }
[[ -f "$DIR/APPROVED" ]] && { echo "$PHASE is already approved: $(head -n1 "$DIR/APPROVED")"; exit 0; }
PLAN_SHA=$(shasum -a 256 "$DIR/PLAN.md" | cut -c1-12)
{
  echo "Approved by: $(git config user.name 2>/dev/null || whoami) on $(date -u +%Y-%m-%dT%H:%MZ)"
  echo "PLAN.md sha256: $PLAN_SHA"
  [[ -n "$NOTE" ]] && echo "Note: $NOTE"
} > "$DIR/APPROVED"
git add "$DIR/APPROVED" "$DIR/PLAN.md" 2>/dev/null && git commit -qm "chore($PHASE): approve plan ($PLAN_SHA)" 2>/dev/null || true
echo "Approved $PHASE (PLAN.md $PLAN_SHA). Tell Claude: \"$PHASE approved, start building.\""
