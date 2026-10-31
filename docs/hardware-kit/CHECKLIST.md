# Hardware checklist (a person fills this in; the script does not check it)
Every result below must say **"real hardware, board X"** with the board named. Leave a box empty if it was not done.

## Before
- [ ] Board name and revision: ________  Serial number: ________  Photo of the board and serial attached: ______
- [ ] Who runs this (name): ________  Date: ________  Lab / location: ________
- [ ] Flash chip and programmer (clip model): ________
- [ ] Original flash image read back and saved (see FLASH-RESTORE.md), sha256: ________
- [ ] Power: switchable PDU or smart plug, model: ________, and the exact off/on commands: ________
- [ ] Serial console cable connected and a log file being saved
- [ ] Network: BMC on a private lab network, not reachable from the internet
- [ ] BMC default password changed (the emulator's `0penBmc` must not be used on a board)

## Flash and boot
- [ ] Image flashed: file ________ sha256 ________ (must match the release list)
- [ ] Image read back from the chip and sha256 equal to the file
- [ ] First boot reached login; time to Redfish up: ____ s

## Kit run (script)
- [ ] `preflight` run without `--dry-run`, with `--board --operator --serial`: report says "claimed by the operator"
- [ ] `redfish-validate` installed and run: errors ____ warnings ____
- [ ] `power-diff` with real sensors: Redfish ____ W, monitoring page ____ W
- [ ] `soak --minutes 240` or longer: growth judged: yes / no
- [ ] `power-cycle --cycles 20` through the PDU: all returned? ____/20; ledger kept? yes / no
- [ ] Ledger chain verified OFF the BMC with `orchestrator/sentinel/ledger_verify.py` on a copy of `/var/lib/sentinel/ledger.jsonl`

## Features that need devices (only if the board has them)
- [ ] Stories that need no accelerator: hold release by two users (E32b), first-login (E17a), route sweep (E15b): result ________
- [ ] TPM present? yes / no. If yes, E42 result ________
- [ ] Real accelerator on MCTP/SPDM? yes / no. If no, say so: those stories stay emulator-only

## After
- [ ] Original image restored (FLASH-RESTORE.md), boot verified
- [ ] Report and logs saved with the board name in the folder name
- [ ] Anything surprising written down, with the exact message
