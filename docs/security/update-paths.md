# Update start paths (P07a task 3): summary only

Plain English: before any change to the pldmd update flow, every way an update can be started on our image was listed from the source, and each one is tested in task 3 to see whether the release check and the Coordinator's decision happen before the first byte is sent.

The detailed inventory (file and line references, candidate weaknesses in upstream pldm and bmcweb behaviour) is kept in the gitignored `docs/private/update-paths.md` under decision D-014: details of upstream update-manager behaviour are not written into tracked files until the OpenBMC security list has been asked.

What can be said here:
- Our own gated path (the per-component update object with PreUpdateTarget) runs the gate before the first RequestUpdate [reading of the code; E30 will prove it on the wire].
- The release check in the pre-update unit is therefore **not by itself enough** to claim that every update path is protected. The plan's sentence "every path passes the pre-unit" was a thing to verify, and the static reading answers no for some paths. The result of task 3 will be a table "path / gate runs / test / result" filled with run evidence, and the design answer is: pre-update check on every pldmd path we can close, plus the device-side activation token (task 4) for everything that bypasses pldmd (direct PLDM or raw MCTP senders). Both are demonstrated in the emulator only.
- The hash-passing change (patch 0004) is estimated at 20–30 lines of C++ plus a crypto dependency; its final size depends on how many pldmd paths it must cover.

Status: static inventory done and independently produced by a subagent; **not yet proven on the image**. Decision needed from Nurul before patch 0004 grows beyond the plan: see the LOG entry of 2026-10-22.
