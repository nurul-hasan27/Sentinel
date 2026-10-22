#!/usr/bin/env bash
# approve.sh — run this YOURSELF (not Claude) after reading a phase PLAN.md (or a research stage report).
# Usage: scripts/approve.sh P02 ["optional note"]              approves the plan of a phase  -> APPROVED
#        scripts/approve.sh P07h R1 ["optional note"]          approves a research stage      -> APPROVED-R1
# A stage needs the plan approval first and the previous stage (R2 needs APPROVED-R1, ...); R1 needs only the plan. Stage names are R1, R2, ...
set -euo pipefail
PHASE="${1:?usage: scripts/approve.sh PNN [R<n>] [note]}"
STAGE=""; NOTE="${2:-}"
if [[ "${2:-}" =~ ^R[0-9]+$ ]]; then STAGE="$2"; NOTE="${3:-}"; fi
DIR=$(ls -d docs/phases/"${PHASE}"-* 2>/dev/null | head -n1 || true)
[[ -n "$DIR" && -f "$DIR/PLAN.md" ]] || { echo "No PLAN.md found for $PHASE under docs/phases/"; exit 1; }
PLAN_SHA=$(shasum -a 256 "$DIR/PLAN.md" | cut -c1-12)
if [[ -z "$STAGE" ]]; then
  [[ -f "$DIR/APPROVED" ]] && { echo "$PHASE is already approved: $(head -n1 "$DIR/APPROVED")"; exit 0; }
  MARK="$DIR/APPROVED"; WHAT="plan"
else
  [[ -f "$DIR/APPROVED" ]] || { echo "$PHASE: approve the plan first (scripts/approve.sh $PHASE)"; exit 1; }
  N="${STAGE#R}"
  if (( N > 1 )); then
    PREV="$DIR/APPROVED-R$((N - 1))"
    [[ -f "$PREV" ]] || { echo "$PHASE: $STAGE needs $(basename "$PREV") first"; exit 1; }
  fi
  MARK="$DIR/APPROVED-$STAGE"; WHAT="stage $STAGE"
  [[ -f "$MARK" ]] && { echo "$PHASE $STAGE is already approved: $(head -n1 "$MARK")"; exit 0; }
fi
{
  echo "Approved by: $(git config user.name 2>/dev/null || whoami) on $(date -u +%Y-%m-%dT%H:%MZ)"
  echo "PLAN.md sha256: $PLAN_SHA"
  [[ -n "$STAGE" ]] && echo "Stage: $STAGE"
  [[ -n "$NOTE" ]] && echo "Note: $NOTE"
} > "$MARK"
git add "$MARK" "$DIR/PLAN.md" 2>/dev/null && git commit -qm "chore($PHASE): approve $WHAT ($PLAN_SHA)" 2>/dev/null || true
echo "Approved $PHASE $WHAT (PLAN.md $PLAN_SHA). Tell Claude: \"$PHASE ${STAGE:+$STAGE }approved, go ahead.\""
