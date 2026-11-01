#!/usr/bin/env bash
# a1-soak-live.sh — live view of the P09 amendment-1 soak (60 cycles on s18). Plain English: shows which cycle and step the emulated BMC is on, and how big the Coordinator is now compared with its first size.
# Usage: scripts/a1-soak-live.sh      (refreshes every 10 s; Ctrl-C leaves the view and does not stop the soak)
cd "$(dirname "$0")/.." || exit 1
while true; do
  clear
  r=$(ls -td runs/*soak-segment* 2>/dev/null | head -1)
  echo "P09 A1 soak on s18 (emulated BMC, QEMU)    now $(date -u +%H:%M:%SZ)"
  echo "limit: Coordinator start size must stay within 5 % (same as the first soak, not changed)"
  echo "--------------------------------------------------------------------------"
  head -1 evidence/P09-A1/soak/soak-log.txt 2>/dev/null | cut -c1-80
  if [[ -n "$r" && -f "$r/trace.jsonl" ]]; then
    cyc=$(grep -o 'Cycle [0-9]*:' "$r/story.resolved.yaml" 2>/dev/null | wc -l | tr -d ' ')
    done_c=$(jq -r 'select(.title_plain|tostring|test("^Cycle [0-9]+:"))|.title_plain' "$r/trace.jsonl" 2>/dev/null | wc -l | tr -d ' ')
    last=$(tail -1 "$r/trace.jsonl" | jq -r '"\(.block_id)  -  \(.title_plain)  (\(.result|tostring|.[0:40]))"' 2>/dev/null)
    el=$(tail -1 "$r/trace.jsonl" | jq -r '(.t_ms/60000)|floor' 2>/dev/null)
    echo "cycle ${done_c:-?} of 60 started    elapsed ${el:-?} min    (a bad-firmware cycle every 4th)"
    echo "doing now : $last"
    if [[ -f "$r/soak.jsonl" ]]; then
      n=$(wc -l < "$r/soak.jsonl" | tr -d ' ')
      first=$(head -1 "$r/soak.jsonl" | jq -r '.units["sentinel-coordinator.service"].pss_kb // "?"')
      now=$(tail -1 "$r/soak.jsonl" | jq -r '.units["sentinel-coordinator.service"].pss_kb // "?"')
      mx=$(jq -s '[.[].units["sentinel-coordinator.service"].pss_kb // empty]|max' "$r/soak.jsonl")
      boots=$(jq -s '[.[].units["sentinel-coordinator.service"].pid // empty]|unique|length' "$r/soak.jsonl")
      echo "recorder  : $n samples, $boots Coordinator starts seen"
      echo "Coordinator size: first ${first} kB   now ${now} kB   highest ${mx} kB   (old build: 1949 -> 4957 kB)"
      jq -r '"\(.t|floor)s  coordinator \(.units["sentinel-coordinator.service"].pss_kb // "-") kB  free RAM \(.mem_avail_kb) kB"' <(tail -6 "$r/soak.jsonl") 2>/dev/null
    fi
  else
    echo "no run folder yet"
  fi
  echo; echo "soak log:"; tail -4 evidence/P09-A1/soak/soak-log.txt 2>/dev/null | cut -c1-140
  sleep 10
done
