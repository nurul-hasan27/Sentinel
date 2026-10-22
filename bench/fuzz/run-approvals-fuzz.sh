#!/usr/bin/env bash
# run-release-fuzz.sh <seconds> — build and run the release-list parser fuzz target with Homebrew LLVM (Apple clang has no libFuzzer).
# Plain English: 10 minutes of random input against the release-list reader, with memory and undefined-behaviour checkers on.
# Output: evidence/P07a/fuzz-approvals/approvals.log and summary.txt. Crash inputs would go to docs/private/fuzz-crashes (gitignored).
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; SECS="${1:-600}"; B="$ROOT/bench/.cache/p07a/fuzz-approvals"; OUT="$ROOT/evidence/P07a/fuzz-approvals"
CXX=/opt/homebrew/opt/llvm/bin/clang++; S="$ROOT/daemons/sentinel-coordinator/src"
mkdir -p "$B/corpus" "$B/crashes" "$OUT" "$ROOT/docs/private/fuzz-crashes"
INC="$(pkg-config --cflags nlohmann_json openssl 2>/dev/null)"; LIBS="$(pkg-config --libs openssl 2>/dev/null)"
$CXX -std=c++20 -O1 -g -fsanitize=address,undefined,fuzzer -fno-omit-frame-pointer $INC -I"$S" \
  "$ROOT/bench/fuzz/harness/approvals_fuzz.cpp" "$S/approvals.cpp" "$S/crypto.cpp" "$S/ledger.cpp" $LIBS -o "$B/fuzz-approvals" || exit 1
python3 - "$B/corpus" <<'PY'
import json,sys,pathlib
d=pathlib.Path(sys.argv[1])
roster={"format":"sentinel.approvers/v1","approvers":[{"id":"alice","role":"safety-officer","pub":"a"*64},{"id":"carol","role":"facility-engineer","pub":"b"*64}],"holds":{"leak-critical":["safety-officer","facility-engineer"],"default":["operator","safety-officer"]},"key_id":"k",
        "approvals":[{"approver":"alice","nonce":"c"*16,"expires":1700003600,"signature":"d"*128},{"approver":"carol","nonce":"e"*16,"expires":1700003600,"signature":"f"*128}]}
(d/"seed-signed").write_bytes(b"\x01"+json.dumps(roster).encode()); (d/"seed-raw").write_bytes(b"\x00"+json.dumps(roster).encode())
PY
rm -f "$B/crashes/"*
ASAN_OPTIONS=detect_leaks=0 "$B/fuzz-approvals" -max_total_time="$SECS" -max_len=65536 -artifact_prefix="$B/crashes/" -print_final_stats=1 "$B/corpus" > "$OUT/approvals.log" 2>&1
rc=$?; crashes=$(ls "$B/crashes" | wc -l | tr -d ' ')
[[ "$crashes" != "0" ]] && cp "$B/crashes/"* "$ROOT/docs/private/fuzz-crashes/" 2>/dev/null
execs=$(grep -E "stat::number_of_executed_units" "$OUT/approvals.log" | awk '{print $2}'); cov=$(grep -E "^#[0-9]+.*cov:" "$OUT/approvals.log" | tail -n 1 | grep -o "cov: [0-9]*")
echo "fuzz-approvals seconds=$SECS exit=$rc execs=${execs:-?} ${cov:-cov: ?} crashes=$crashes corpus=$(ls "$B/corpus" | wc -l | tr -d ' ')" | tee "$OUT/summary.txt"
