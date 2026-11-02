# P07h VERIFY (R3 part 1)
| Check | Command | Real result |
|---|---|---|
| Series applies at its parent | git am -3 of 96364-96367 on dfb79e8 | all 4 applied (evidence/P07h/R3-A12/apply-attempts.md); on 71b1b2b it fails |
| Image builds | bench/rebuild-and-fetch.sh evb-ast2600-p07h-s20 | build 3 ok (builds 1-2 failed, see LOG) |
| A1 control | E20b x5, E20 x5 on s19 | 10/10 passed; evidence/P07h-A1/SUMMARY.md |
| A12 | E20c x5 s20, x3 s19; E20b x3, E20 x3 s20 | 14/14 passed; GetStatus after activation 5/5 (s20) vs 0/3 (s19); evidence/P07h-A12 |
| Unit tests | make test | first run 6 failed (block default), after fix 696 passed / 2 skipped; logs in evidence/P07h-A12/ |
| Not run | A2, A3, series failure case | – |
