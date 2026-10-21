# Block · lifecycle/stage-update
Status: prototype · Features: L1, L2, L3 · Since: P07 · Emulated device, test packages · Staged flow depends on an open upstream patch (pldm Gerrit 93800)

## In plain words
The operator hands new firmware to the BMC. Before a single byte goes out, a gate asks the Safety Coordinator "may an update start now?". If yes, the BMC sends the firmware to the accelerator, which checks it and stores it in its **spare bank**. A one-step update then switches the device to it; a **staged** update stays in the spare bank until the device is reset (see `lifecycle/activate`). Like a pharmacy that first asks the ward "is it a good moment?" and then delivers the new medicine to the ward fridge.

## What happens inside (step by step)
1. Block: builds the package (pldm's own `pldm_fwup_pkg_creator.py`) and a *forced* rollback package for the firmware running now; stores both under `/var/lib/sentinel/packages` on the BMC (the "package store").
2. Block → pldmd: `Software.Update.StartUpdate(fd, ApplyTime)` on the device's component object.
3. pldmd → `sentinel-update-gate@…`: the PreUpdateTarget unit asks `Decide(firmware.activate)` (or `firmware.stage` for `OnReset`) → Coordinator → ledger. `allow` or the update ends here (`update_failed`, stage "gate").
4. pldmd ⇄ device: RequestUpdate, PassComponentTable, UpdateComponent, then the device pulls the image with RequestFirmwareData; TransferComplete, VerifyComplete (integrity check inside the device), ApplyComplete.
5. One-step: ActivateFirmware, the device restarts on the other bank and `sentinel-update-attest` runs (see `lifecycle/post-update-attest`). Staged: the post unit records `update_staged` and a window waits for the activation.

```mermaid
sequenceDiagram
  participant O as Operator
  participant P as pldmd (update agent)
  participant G as update gate
  participant C as Coordinator
  participant D as Device (bank A running, bank B spare)
  O->>P: StartUpdate(package)
  P->>G: PreUpdateTarget
  G->>C: Decide(firmware.activate | firmware.stage)
  C-->>G: allow / defer / deny (ledger)
  G-->>P: ok / stop
  P->>D: RequestUpdate, UpdateComponent
  D->>P: RequestFirmwareData (many)
  D->>P: TransferComplete, VerifyComplete, ApplyComplete
  P->>D: ActivateFirmware
```

## Parameters
| Name | Type | Default | Effect |
|---|---|---|---|
| version | string | 1.1.0 | firmware version in the package |
| form | enum | good | `good`; `corrupt` (image fails the device's own integrity check); `bad-firmware` (valid, but measures like tampered firmware); `hangs` (valid and attests, then stops answering 5 s after it starts) |
| staged | bool | false | the image needs a device reset to take effect; apply time OnReset; gate asks `firmware.stage` |
| wait_s | int | 180 | how long to wait for the outcome |
| expect_outcome | enum | "" | `activated`, `staged`, `refused_gate`, `failed` |

## Requires / provides
Requires `device.attached` (use `trust/attach-device` with `firmware`); provides `update.started`.

## Engineering detail
`orchestrator/sentinel/lifecycle/packages.py` (package header **format 1**: the update agent at our pin reads packages with libpldm's legacy decoder, which accepts only that revision), `common.py`; BMC side `meta-sentinel/recipes-sentinel/sentinel-lifecycle`. Updates must go to the *component* object of the device: the device-level object has an empty component table (pldm inventory_manager.cpp creates it before the table is parsed). Device side: `emulators/accelerator/{banks,fd,device}.py` with libpldm's `pldm_fd` responder through `fdshim/fd_shim.c`.

## Reused vs new code
Reused: pldm fw-update (update agent), libpldm firmware-device responder, `pldm_fwup_pkg_creator.py`, the `PreUpdateTarget` hook. Carried: pldm 93800 (Staged state; rebased by hand, `patches/pldm/0003`). New: package forms, banks, gate/attest units, Coordinator rules (`firmware.stage`, `firmware.rollback`).

## How it is verified
Unit tests (`tests/`), device tests (`emulators/accelerator/tests`), stories E20, E20b, E21, E22. The wire probe shows the real PLDM type 5 frames; decoders are cross-checked with tshark.

## Known limits
Emulated device, TCG timing, test packages with no vendor signature. Staged update uses an unmerged upstream change. The BMC's own image is not updated here (QEMU cannot swap flash banks).

## History
See `docs/phases/P07-lifecycle/LOG.md`.
