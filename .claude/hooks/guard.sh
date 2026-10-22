#!/usr/bin/env bash
# guard.sh — PreToolUse hook. Keeps two promises the instructions alone can't:
#  1. Only Nurul approves phases (no tool may create/change/remove APPROVED files).
#  2. Upstream clones under upstream/ are never edited in place (use patches/).
# Exit 2 blocks the tool call and shows the message to Claude.
INPUT=$(cat)
TOOL=$(printf '%s' "$INPUT" | jq -r '.tool_name // empty')

if [[ "$TOOL" == "Edit" || "$TOOL" == "Write" || "$TOOL" == "MultiEdit" || "$TOOL" == "NotebookEdit" ]]; then
  FILE=$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // .tool_input.notebook_path // empty')
  FILE="${FILE//\\//}"
  BASE="$(basename -- "$FILE")"
  if [[ "$BASE" == "APPROVED" || "$BASE" == APPROVED-* ]]; then       # APPROVED-R1 etc. are research-stage approvals (P07h)
    echo "Blocked: only Nurul approves phases and research stages (scripts/approve.sh). Ask him to review PLAN.md or the stage report." >&2
    exit 2
  fi
  if [[ "$FILE" == */upstream/* || "$FILE" == upstream/* ]]; then
    echo "Blocked: don't edit upstream clones in place. Put the change in patches/<repo>/ and apply it via meta-sentinel." >&2
    exit 2
  fi
fi

if [[ "$TOOL" == "Bash" ]]; then
  CMD=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty')
  if printf '%s' "$CMD" | grep -q 'approve\.sh'; then
    echo "Blocked: scripts/approve.sh is for Nurul to run himself." >&2
    exit 2
  fi
  if printf '%s' "$CMD" | grep -qE 'APPROVED' && printf '%s' "$CMD" | grep -qE '(>|touch|tee|cp |mv |rm |install |ln |sed -i|truncate|dd )'; then
    echo "Blocked: commands may read APPROVED files but never create, change or remove them." >&2
    exit 2
  fi
fi
exit 0
