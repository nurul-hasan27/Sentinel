# P06 · LOG (append as you go; newest at the bottom)

## 2026-10-21 · T1-T2 baseline of the default image
Type: discovery. IPMI-over-LAN on (UDP 623), root never forced to change its password (shadow last-change 2011), signature check not compiled into phosphor-software-manager (no key, no signature strings), Redfish allows anonymous only on `/redfish/v1/`. External doors: 22, 443, 2200, 623/udp, 5353/udp (mDNS, not documented). The remote console (5900) listens on loopback only: my first reading listed it as open because the first probe did not separate loopback sockets (corrected in BASELINE.md).

## 2026-10-21 · T3-T4 route table and prober
Type: decision + discovery. 323 route declarations parsed from bmcweb at the pin (with our six patches). First live sweep: 1,120 requests in 210 s, **0 routes open to a stranger**, 2 explained differences (own-account-only rule inside the handler). Findings on the way: (1) bmcweb authenticates before it routes, so a signed-in user gets 404 (not 403) for routes absent in the build: counted, not a finding; (2) HEAD responses carry a body that breaks keep-alive framing (httpx "illegal status line"): HEAD gets a fresh connection; (3) "All connection attempts failed" under load: retry twice. CI gate `make shield` (mock BMC with one broken route fails and names it).

## 2026-10-21 · T8-T9 hardened image: four findings, five builds
Type: error + discovery (ADR 0023).
1. First hardened build failed: `do_copy_signing_pubkey ... FileNotFoundError .../activationdata/OpenBMC/publickey`: switching variants leaves an empty key directory in the sysroot and stock `get_pubkey_type()` takes `os.listdir()[0]`. Fix: pre-function removes empty key directories.
2. `PATCH Password` on the hardened image answered HTTP 500. Serial console login showed "You are required to change your password immediately ... Module is unknown": removing the IPMI package left `pam_ipmicheck.so`/`pam_ipmisave.so` in `/etc/pam.d/common-password`. Upstream avoids it through the distro feature (`libpam-no-ipmi-rmcp`); we apply the same three edits on the image. Time lost: ~40 min.
3. A bit-flipped package on the hardened image (verify-signature on) was logged "Signature Validation failed" and still reached Activation=Active: code-mgmt refuses only in field mode, which needs the BMC updater service and a u-boot environment this image does not have. Fix: one-hunk patch `patches/phosphor-bmc-code-mgmt/0001`. Evidence of the advisory behaviour kept (evidence/P06/signature-advisory.txt).
4. A correctly signed package was refused: the verifier also checks `image-full.sig`, a signature over the concatenated per-file signatures (bmc/image_verify.cpp verifyFullImage); the package builder now produces it.
Default variant rebuilt from the same layer = P05 image bit for bit (281d3b24bf02). Cost ≈ 0.3 h on the VM.
Also: I ran `git checkout -- .` by mistake while cleaning up and lost four uncommitted edits (bench.py, bmc-boot, PAM step, software-manager bbappend); redone from memory and committed at once. Lesson: commit before any cleanup command; never use `git checkout -- .`.

## 2026-10-21 · T10 the update manager aborts (private finding)
Type: discovery (security-relevant, details in docs/private, not here). While uploading test packages the BMC's update manager aborted with a heap-corruption message; reproducible in several sequences; needs an authenticated administrator. Not analysed further; follows D-014. Stories were restructured to one accepted package per boot, and `shield/bad-image` reports an abort as its own finding.

## 2026-10-21 · IPMI cannot be switched off through Redfish on this build
Type: discovery. `PATCH ManagerNetworkProtocol {IPMI:{ProtocolEnabled:false}}` answers 405 PropertyNotWritable (read-only at our bmcweb pin) and srvcfg-manager publishes no per-service objects. The brief's "IPMI toggle via Redfish" is wrong for this pin (corrected). E16 mitigates by stopping and disabling the units (SSH, dev) and by not installing the service (hardened).

## 2026-10-21 · T6 CVE watch
Type: decision (ADR 0027). sbom-cve-check 1.3.5 from PyPI in its own venv; CVE List shallow clone 4.4 GB; first scan of the hardened SBOM: 123 advisories mention parts of the image, 37 at CVSS >= 7 (python3, openssl, glibc, expat, zlib, libvncserver ...), none triaged; second run: 0 new.

## 2026-10-21 · T5 fuzz tooling
Type: dead ends then success (ADR 0026). Homebrew LLVM already present. Hurdles on macOS: libpldm needs `asm/byteorder.h` and `uchar.h` (shims), its Linux-only transport and C++ bindings do not build (libc++ rejects its `extern "C"` includes), meson option names. Both targets build and run (about 100,000 executions per second). Third target (MANIFEST reader) cut, see ADR 0026.
