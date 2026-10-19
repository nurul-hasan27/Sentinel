# Upstream status

| Item | Repo | Gerrit / list link | State (draft/posted/in review/merged/abandoned) | Owner contact | Notes |
|---|---|---|---|---|---|
| CVE-2026-16141 RAKP default key ('0penBmc') | openbmc/phosphor-net-ipmid | https://gerrit.openbmc.org/q/project:openbmc/phosphor-net-ipmid | **no fix found** (checked 2026-10-20: 3 open, 12 recent merged changes; none address it; closest merged: 89641 "Use cryptoMemcmp for compare in RAKP", 2026-05-04, unrelated) | – | Public CVE (CVSS 8.1 v3.1; 9.2 per one v4 source). Sentinel plan: IPMI-over-LAN off by default (P06, H5). Report any patch through OpenBMC's security process first. |
