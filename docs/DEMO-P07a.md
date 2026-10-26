# Demo runbook · P07a (about 20 minutes, everything live on the Mac)

**What the audience sees:** an emulated rack with an emulated BMC. Every result is a real run of a real emulator and a real OpenBMC image; nothing is replayed from invented data. **Say this first, and keep the banner on screen: "emulated, not real hardware".**

Build and start the console once, in a terminal on the Mac:

```bash
make console-build
make console
```

Open http://localhost:8765 (the banner "EMULATED · NOT REAL HARDWARE" is at the top of every screen). Live stories start from the **Scenarios** page ("Run live", with "Step" to pause between steps); finished runs open from **Evidence** and replay exactly as they ran.

## The story for a manager (the one-minute version)
"A BMC firmware update is where things go wrong. We took the five weak spots an independent review found, and a sixth question: what happens while the BMC itself restarts. For each one there is a story that fails without the fix and passes with it, and every claim comes with its run bundle."

## Run order (each is one command; replay of the recorded run works if the machine is busy)

| # | Story | Live command | What to point at (30-90 s each) |
|---|---|---|---|
| 1 | **Wrong file refused** `E30` | `sentinel run stories/e30-release-refused.yaml` | Eight wrong packages (unsigned list, wrong key, expired, revoked, modified, below minimum, changed list, none) are refused, each with a reason and a ledger entry, **before a single byte is sent to the device**; the good package then installs. |
| 2 | **No side doors** `E30a` | `sentinel run stories/e30a-update-path-probe.yaml --set path=legacy-dbus --set expect=blocked` | Seven other ways of starting an update; the device sees zero bytes on six of them. |
| 3 | **A restart cannot switch firmware** `E31a` | `sentinel run stories/e31a-reset-forced-line.yaml` | The reset line is forced; the device restarts and keeps the old firmware because it has no permit for the stored image. |
| 4 | **Two people, not a typed name** `E32` | `sentinel run stories/e32-hold-release.yaml` | A leak hold stays on until two different people with signed approvals release it; a typed-in name is refused. |
| 5 | **The evidence cannot be quietly erased** `E33` | `sentinel run stories/e33-ledger-witness.yaml` | The witness on another machine keeps its own copy and raises a lasting alarm when the ledger is cut, deleted or re-keyed. |
| 6 | **The blind window** `E37` / `E38` | open `#/blind` after both are recorded, or live: `sentinel run stories/e37-bmc-restart-classic.yaml` then `...e38-bmc-restart-prepared.yaml` | **Best slide:** two temperature curves side by side. Classic restart: the model rack passes the 70 °C line, the host loses its work, the leak starts and nobody answers. Prepared restart: peak about 56-59 °C, a watchdog alarm after 31 s, the leak answered 3 s after the Coordinator was ready. |
| 7 | **A bad BMC image** `E39` | `sentinel run stories/e39-bmc-bad-image-prepared.yaml` (takes about 7 minutes) | The new image is damaged; the bench plays the BMC's hardware watchdog and starts the good copy after 5 minutes; the rack stayed safe the whole time. |
| 8 | **Two cables cut** `three-lane-failover` | `sentinel run stories/three-lane-failover.yaml` | Serial then I²C cut mid-stream; the reports move down the chain; none lost. |

Tip for time: do 1, 4, 6 live (about 10 minutes) and show 2, 3, 5, 7, 8 as recorded runs from the **Evidence** screen.

## Questions you should expect, and the honest answers
- **"Is this real hardware?"** No. QEMU with an OpenBMC image, an emulated accelerator, a model rack. The point is the logic and the evidence trail; real timings and real fan behaviour are the next step (hardware).
- **"Does it stop someone with root on the BMC?"** No. Root can stop the gate or the witness sender; the design raises alarms and keeps off-box evidence. Stopping root needs a hardware root of trust (TPM or secure element), which is **not** built yet.
- **"Is the BMC update itself tested?"** The restart is a reboot of the same image and the recovery is the bench relaunching the emulator with the other image. The real update manager is a separate piece of work (security-list gate, decision D-014).
- **"What did you not manage?"** The TPM-held key, the peer-BMC story, real-hardware recovery, one unrelated unit test that fails on this Mac, and the cause inside the BMC's MCTP daemon that makes an I²C lane stall about half the time (the bench now detects and repeats it).

## Numbers you can quote (all from run bundles; image s10, emulated timing)
- E38 prepared restart, 3 of 3 runs: peak rack temperature 55.8-59.1 °C (model limit 70), watchdog alarm after 30.6-31.1 s, leak answered 3-4 s after ready, no event lost.
- E37 classic restart: rack past 70 °C (peak 135 °C in the model), host work lost after 62 s, the leak was not answered.
- E39 damaged BMC image: back in 362-371 s, rack safe.
- Evidence set: more than 110 passing story runs on the final images; 130 C++ tests under ASan/UBSan; the wire traces agree with an independent decoder on 116,589 packets.

## If something misbehaves live
Stop QEMU (`make bench-down-local`), start again; a story that fails at start-up (attestation, boot) is a known emulator hiccup and runs fine the second time. Never hide a failed run: open it in **Evidence**, the bundle says what happened.
