# Live demo server (Level 3): the manager presses Run on a live emulator

**EMULATED · NOT REAL HARDWARE.** The scripts here are written and dry-run on the Mac (localhost). **Update (P10, 2026-11-04): they have now been run
against the cloud VM** (over an SSH tunnel; 100 stories tried, 15 run live; see the P10 update below). HTTPS and the DNS name are still the owner's step.

If a recorded replay is enough, use [DEMO-TRY-IT.md](DEMO-TRY-IT.md) instead: free, nothing to switch on.

## P10 update (2026-11-03): final images, status page, what you do and what I do

**What runs where.** The Vercel site (see [DEPLOY-VERCEL.md](DEPLOY-VERCEL.md)) shows the saved replays and a **Live bench** page that checks `https://<name>.<region>.cloudapp.azure.com/api/health` (public, tiny). Awake: a link to the live bench. Asleep: the page says "sleeping or unreachable" and offers the replays. The live bench itself is the console on the VM (login, run one story at a time) running the final images `p10` and `p10-hardened`. Nothing on the public site can start the VM.

**Ports (you open them; I never change the firewall).**
| Port | Why | Source |
|---|---|---|
| 22/tcp | SSH for the installer and for you | already open from your range (`157.41.0.0/16`) |
| 443/tcp | HTTPS to the console (Caddy, certificate for the Azure DNS name) | the addresses that may use the live bench (a viewer's range, or `Internet` if you accept a public, login-protected page) |
| 80/tcp | only while Caddy gets its certificate the first time (Let's Encrypt) | `Internet` for that moment, then remove |
Never open 8765. Close 80 and 443 again when the demo is over (`az network nsg rule delete`).

**DNS label (one command from you after the VM is up; the IP changes at each start, the name does not).** The exact command with the resource names is printed by the installer notes in `LOG.md` of P10.

**Logins.** Make your own: `make-user.py build/demo-users <name> viewer|operator` (prints a password once). The installer copies `build/demo-users` to the VM. During my testing I used two temporary test logins; they are removed from the VM before any port is opened.

**Which stories can run live.** Only those that passed a live test on the VM are marked `live_ready` in the catalog; the others show "replay only". The VM uses the distribution's QEMU unless the project's own QEMU is built there (stories needing the I²C and USB lanes need it).

**Switch off.** `DEMO_CONFIRM=yes make demo-server-down` and check it prints `VM deallocated`.

## What it is

The normal console (`sentinel serve`) on the cloud VM `sentinel-vm`, behind a login. Two kinds of login:

| Role | Can do |
|---|---|
| **viewer** (give this to the manager) | look at every screen, replay saved runs, re-run the ledger check. Cannot start a run, save a story, or open the raw probe records. |
| **operator** (Nurul) | everything, including **Run live**. |

The console listens only on the VM's own loopback address (`127.0.0.1:8765`). Passwords are hashed (scrypt) in
`/etc/sentinel-demo/users`; five wrong passwords for one user name from one address lock that pair out for a minute (behind Caddy the address is taken from its `X-Forwarded-For`; through an SSH tunnel everyone shares one address, so only the user name separates them). The emulated BMC's own
default account (`bench/dev-credentials.yaml`) is never sent to the browser: it stays inside the VM, and the only
API that could echo a raw probe record is closed to viewers. The read-only rules are tested (`orchestrator/tests/test_demo_auth.py`, `make demo-server-local`).

## Files

- `orchestrator/sentinel/demo_auth.py`: login + roles (off unless `SENTINEL_DEMO_USERS` is set; `sentinel serve --host` other than localhost refuses to start without it).
- `scripts/demo-server/make-user.py`: writes a login and prints a random password once.
- `scripts/demo-server/vm.sh`: `up`, `down`, `status`, `push-images` (behind `make demo-server-up` / `demo-server-down`). Does nothing to the cloud unless `DEMO_CONFIRM=yes`.
- `scripts/demo-server/install.sh`, `sentinel-demo.service`, `Caddyfile.internal` (no domain) and `Caddyfile.domain` (real certificate): what runs on the VM (systemd unit; optional Caddy for HTTPS).
- `scripts/demo-server/local-dry-run.sh` (`make demo-server-local`): the same login on the Mac.

## Try it on the Mac first (free)

```bash
make demo-server-local
```

Prints ok/FAIL for 11 login checks and 3 WebSocket checks, then `DRY RUN PASSED`.

## Switch it on (Nurul does these; nothing here does them for you)

1. **Make the logins** (on the Mac), keep the passwords somewhere safe:
   ```bash
   .venv/bin/python scripts/demo-server/make-user.py build/demo-users manager viewer
   .venv/bin/python scripts/demo-server/make-user.py build/demo-users nurul operator
   ```
2. **Copy the flash images for live runs** (large, several hundred MB each; the replay screens work without them), only if live runs are wanted: `scripts/demo-server/vm.sh push-images` after step 4.
3. **Decide how the manager reaches it**, and open that door yourself (the VM's firewall rule `allow-ssh-mac-build` only allows your own IP today):
   - **A. SSH tunnel (recommended, nothing public).** Add the manager's public IP to a *new* SSH-only rule, and give them a key. They run
     `ssh -i <key> -L 8443:127.0.0.1:8765 nurul@<VM-IP>` and open <http://localhost:8443>. Traffic is encrypted by SSH.
   - **B. HTTPS with Caddy.** Open port 443 only to the manager's IP in the NSG, start with `DEMO_CADDY=1`. Without a domain Caddy makes its own certificate (the browser warns once); with a domain, start with `DEMO_HOST=demo.example.com` too (`install.sh` then uses `Caddyfile.domain`, the name must point at the VM and ports 80/443 be open to the viewer) and Caddy gets a real one.
   Never open 8765 (no TLS).
4. **Start** (the VM IP changes at each start; the script prints it):
   ```bash
   DEMO_CONFIRM=yes make demo-server-up
   ```
   Without `DEMO_CONFIRM=yes` it only prints what it would do. It starts the VM, builds the console if needed, copies the project and the 14 curated saved runs of `demo/bundles.txt` (into the VM's `runs/`, so the viewer has something to replay; your own `runs/` folder is never copied), installs the service and checks `/api/health`.
5. **Tell the manager** the address and the viewer login. Check the page shows the `EMULATED · NOT REAL HARDWARE` banner.

## Stop checklist (the VM bills by the hour until it is *deallocated*)

```bash
DEMO_CONFIRM=yes make demo-server-down      # stops the service, then deallocates the VM
scripts/demo-server/vm.sh status            # must say: VM deallocated
```
Then close the extra NSG rule. A plain "shutdown" inside the VM still bills. The VM's daily auto-shutdown is a safety net only.

## Cost

About **$0.19 per hour** while the VM runs (`Standard_D4s_v4`, estimate from the project's cost notes). A one-hour session is about $0.20; leaving it on for a day about $4.60.
The disk costs a little even when deallocated. Data transfer for a few viewers is negligible. No other paid service is used (Caddy and Let's Encrypt are free; a domain name, if you want one, is extra).

## Limits and honest warnings

- **Live runs are slow.** The BMC is emulated in software (QEMU TCG): a boot takes minutes and the flagships take tens of minutes to hours. One run at a time (the console answers 409 if busy). For a quick look use the saved runs.
- **Live runs on the VM are untested.** All evidence runs were made on the Mac (QEMU 11.1.2). The VM is x86_64 with Ubuntu's `qemu-system-arm`, probably older; some stories may behave differently or need the project's own QEMU build (`bench/build-qemu-openbmc.sh`). Treat the first live run as an experiment.
- **Images are large** and are not in git. They must be copied once per start of a fresh VM disk (`push-images`).
- **GPL / licences:** the flash images contain GPL and other open-source software (Linux, BusyBox and others). Letting someone *download or keep* an image counts as distributing it: you then owe them the licence texts and the matching source (or a written offer for it). Viewing the console through a browser does not hand over the image. Do not give out images before that is prepared; the SBOM in `evidence/P09/vex/` and the Yocto licence manifest are the starting points (not checked for completeness).
- **Clean room / claims:** the console shows open-source behaviour of an emulated OpenBMC only; no statement about any vendor's products.
- **Viewer is read-only by rule, not by magic:** the rules are in one file (`demo_auth.py`) and are tested, but have had no outside security review. Do not put real secrets on this VM. Keep the operator password to yourself.
- The hosted console has not been tested with several viewers at once.
