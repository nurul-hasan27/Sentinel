# P10 VERIFY
Independent verifier (subagent) ran 2026-11-04; findings and my response:
| # | Criterion | Result | Evidence |
|---|---|---|---|
|1|Source frozen, tested|MET|evidence/P10/checks/*.log (696 passed in saved log; a later run 701 passed, 2 skipped, 1 warning, console output not saved); C++ sanitizers 161; Linux memory test OK|
|2|Images from one commit|PARTLY|sha256 match manifests (920697…6142, 511efa…96ac); tag p10-src=bbaabbb. Manifests hand-written; default image's package list lost|
|3|Ledger fix present|PARTLY|unit + Linux memory test pass; no symbol check on the images|
|4|Rerun complete|MET on counts, with deviations|53 queued: 50 ok, 3 dropped; e24b 1 of 4; see PLAN Amendment 2|
|5|Only the new image|MET|59 of 59 attempts match p10 sha; 2 flagged dirty-tree runs|
|6|Records exact|MET|`python bench/check-records.py evidence/P10/runs` gives: checked 59 records, 0 problems|
|7|Catalog complete|PARTLY|100/71/42 counts right; carried label corrected after review (evidence is s17, ledger path changed); soak-segment-1..3 have no saved older evidence|
|8|Console on new data|NOT MET|replay site still uses 14 curated P04-P09 bundles; no API v2|
|9|Status page|PARTLY|17 bench tests + 11 static tests passed in session; logs not saved|
|10|Live bench on VM|PARTLY|evidence/P10/live/results.jsonl: 100 tried, 15 ok; no HTTPS run, no viewer-refused evidence|
|11|VM-off drill|NOT MET|not done yet (needs Nurul's DNS/Caddy setup)|
Fixed after review: carried-story label, DEMO-LIVE-SERVER.md, reuse register, docs. Not fixed: items marked PARTLY/NOT MET above.

## Addendum 2026-11-04 (after the review)
- Criterion 8 (console on new data): replay site rebuilt from p10 runs (`scripts/make_bundles.py`): 50 p10 runs + 51 older-image runs, 97 of 100 stories with replay; 16 static browser tests and 49 server-backed browser tests pass. API v2 was not built.
- Live check: 100 stories tried on the VM, 15 run live (`evidence/P10/live/results.jsonl`). HTTPS and the VM-off drill are the owner's steps.
- Nurul accepted the open items and closed the phase in chat on 2026-11-04.
