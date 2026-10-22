# Update start paths (P07a task 3): summary only

Plain English: before any change to the pldmd update flow, every way an update can be started on our image was listed from the source, and each one is tested in task 3 to see whether the release check and the Coordinator's decision happen before the first byte is sent.

The detailed inventory (file and line references, candidate weaknesses in upstream pldm and bmcweb behaviour) is kept in the gitignored `docs/private/update-paths.md` under decision D-014: details of upstream update-manager behaviour are not written into tracked files until the OpenBMC security list has been asked.

What can be said here:
- Our own gated path (the per-component update object with PreUpdateTarget) runs the gate before the first RequestUpdate (shown on the wire by the P07 baseline, story E21, and again after the fix by stories E30 and E30a).
- The release check in the pre-update unit is therefore **not by itself enough** to claim that every update path is protected. The plan's sentence "every path passes the pre-unit" was a thing to verify, and the static reading answers no for some paths. The result of task 3 is the table in VERIFY.md (route / bytes reached the device / ledger / result). The design answer was: a pre-update check on every pldmd route that can be closed, plus the device-side activation permit for everything that bypasses pldmd (direct PLDM or raw MCTP senders). Both are demonstrated in the emulator only.
- Patch 0004 turned out to be about 340 lines (estimate in the plan: 20-30), because it also closes the legacy object, the activation race and the missing-configuration case, and passes the requested activation methods.

Status: the routes were measured on the P07 image before the fix and on the P07a images after it (VERIFY.md, task 3; bundles under evidence/P07a/final/e30*). The plan's sentence that every route passes the pre-update unit was false as drafted; patch 0004 (about 340 lines, widened with Nurul's approval in chat on 2026-10-22 and not by amending the approved PLAN) closes the routes through pldmd; direct PLDM senders on the BMC are for the device-side permit.
