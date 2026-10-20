# P02 evidence (final image)

Image sha256 b46feb4218026dc60db0ee744f4bb130718d871382c4afde4690a1a6cf5adf7d (OpenBMC evb-ast2600 + meta-sentinel, rebuild #3) · host: Apple M1 Mac · emulated, not real hardware.
Lanes: serial A/B (QEMU UART sockets), I²C (QEMU `mctp-i2c-bridge`), USB (QEMU `usb-mctp`), path = two endpoints on one I²C bus.
QEMU: serial-only stories (e01–e03, hbm-error-cable-cut) ran on Homebrew QEMU 11.1.2; I²C/USB/failover stories ran on the OpenBMC fork 11.0.2 with our two patches (bench/build-qemu-openbmc.sh).
Evidence runs were made from a git working tree with uncommitted changes (`sentinel_git_dirty` in env.json); the image hash identifies the BMC side exactly.

| Story | Result | QEMU | Reports sent | Unconfirmed (no ack seen) | Stored & matching / sent | Missing | Duplicates | Switch time ms |
|---|---|---|---|---|---|---|---|---|
| e01-lane-a | PASS | Homebrew | 1000 | 1 | 1000/1000 | 0 | 2 | - |
| e02-lane-cut | PASS | Homebrew | 300 | 2 | 300/300 | 0 | 3 | 2058 |
| e03-switch-time | PASS | Homebrew | 11 | 0 | 11/11 | 0 | 0 | 2087, 2082, 2082, 2250, 2092, 2081, 2084, 2092, 2104, 2475 |
| hbm-error-cable-cut | PASS | Homebrew | 2 | 0 | 2/2 | 0 | 0 | 2090 |
| lane-i2c | PASS | fork+patches | 200 | 0 | 200/200 | 0 | 0 | - |
| lane-usb | PASS | fork+patches | 200 | 0 | 200/200 | 0 | 0 | - |
| path-switch | PASS | fork+patches | 30 | 0 | 30/30 | 0 | 0 | 2095 |
| three-lane-failover | PASS | fork+patches | 60 | 0 | 60/60 | 0 | 1 | 2094, 2196 |

"Unconfirmed" is the accelerator's view (no acknowledgement). "Missing" is the truth: every file in /var/cper on the BMC is hashed and compared with every record sent.
Duplicates are reports delivered twice (late acknowledgement, or resend after a switch); they are counted, never hidden.
Switch time = first unanswered send → first acknowledgement on the other lane; dominated by the configured detection time (1 s timeout × 2 tries). Failover cuts (e02, three-lane-failover, path-switch) happen mid-stream; e03-switch-time cuts between single reports.
Captured traffic: `tshark-captured-crosscheck.txt` (tshark vs our decoder on every captured packet). Note: i2c/usb captures hold the MCTP packets exchanged with the QEMU bridge devices, not I²C or USB transport framing; serial captures hold the MCTP packet inside each DSP0253 frame.
Other files: cper-oracle-tests.txt (libcper agrees), tshark-crosscheck-tests.txt (synthetic packets), image-build.txt, image-boot-facts.txt, shots/bytes-to-fields.png, playwright.txt, pytest.txt, sse-live.txt, interim-image-p02a/ (earlier runs on the first P02 image).
