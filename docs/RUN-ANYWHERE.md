# Run Sentinel at zero cost (website) and live anywhere (image)

**EMULATED · NOT REAL HARDWARE.** From 2026-12 the project uses no paid cloud machine. The Azure VM was removed.

## 1. The website: free, always on

The public site is the folder `site/` served by **Vercel (Hobby plan, free)**. It plays the 101 saved runs (real recordings of the emulated BMC). It needs no server and no database, so it costs nothing.

- Live address: the Vercel project connected to this repository (Vercel dashboard → project → Domains).
- Every push to `main` that changes `site/` redeploys it.
- The **Live bench** page says "Live runs are switched off on this site". That is by design: no cloud machine, no cost.

Rebuild the site after a change (on any machine with Node 20+ and Python 3.11+):
```bash
make site                      # no BENCH_URL: the site has no live bench
git add site && git commit -m "site: refresh" && git push
```
Note: `site/data/runs/` must be committed. `.gitignore` has an exception for it (`!site/data/runs/`).

Free alternatives to Vercel, if ever needed: Netlify, Cloudflare Pages or GitHub Pages. All of them can serve the `site/` folder as it is.

## 2. The BMC image: kept on GitHub, free

The two final flash images are files of the GitHub release
[`phase-10-done`](https://github.com/nurul-hasan27/Sentinel/releases/tag/phase-10-done):

| File | What | sha256 |
|---|---|---|
| `evb-ast2600-p10.static.mtd` (64 MB) | default image: runs the stories | `920697080101a282b61f4bef094f251f0d721c11a2e1422f359ff226a0816142` |
| `evb-ast2600-p10-hardened.static.mtd` (64 MB) | hardened image | `511efa21211db6362bc1192af77bdac154b23a1ae7f35beb106b8593e8bb96ac` |

Release files are free to store and download. They are not in git history, so the repository stays small.

Older images are in a second release, [`images-archive`](https://github.com/nurul-hasan27/Sentinel/releases/tag/images-archive): s17 (the image the 50 carried stories were recorded on), s18, s19 (default and hardened), the stock OpenBMC image, the p10 hardened update package, the Yocto build settings and the OpenBMC revision (`26cceb0ee7732d506c03efc959f5bbb1b8c8a297`, 2026-10-19). Boot one with `IMG=<file> bench/qemu-local.sh up`.

## 3. Run stories live, whenever you want

### A. On your Mac (free)
```bash
brew install qemu                 # once
git clone https://github.com/nurul-hasan27/Sentinel.git && cd Sentinel
scripts/get-images.sh             # downloads both images, checks sha256, sets bench/.cache/current.mtd
python3 -m venv .venv && .venv/bin/pip install -r orchestrator/requirements.lock && .venv/bin/pip install -e .   # the sentinel command (Python 3.14)
bench/qemu-local.sh up            # boots the emulated BMC (a few minutes)
bench/qemu-local.sh smoke         # checks SSH and Redfish answer
.venv/bin/sentinel run stories/hello-bmc.yaml           # a story, live, in the terminal
bench/qemu-local.sh down          # stop
```
Web console with Run live: `make console` (opens on localhost). Hardened image: `IMG=bench/.cache/evb-ast2600-p10-hardened.static.mtd bench/qemu-local.sh up`.

Some stories need extra emulator tools (the I²C/USB lanes need the project's own QEMU build `bench/build-qemu-openbmc.sh`; the trust stories need the SPDM emulator `bench/build-spdm-emu.sh`). Without them those stories stop at the step that needs the tool; everything still replays.

### B. On any Linux machine or VM (Ubuntu 24.04)
```bash
sudo apt install -y qemu-system-arm python3-venv git curl
git clone https://github.com/nurul-hasan27/Sentinel.git && cd Sentinel
scripts/get-images.sh && python3 -m venv .venv
.venv/bin/pip install -r orchestrator/requirements.lock && .venv/bin/pip install --ignore-requires-python -e .   # Ubuntu 24.04 has Python 3.12
bench/qemu-local.sh up && bench/qemu-local.sh smoke
```
Free options: a spare PC, or a cloud free tier. A paid VM costs only while it runs: delete it (not only stop it) when done.

### C. A public live bench again (optional, costs money while on)
The scripts in `scripts/demo-server/` (see `docs/DEMO-LIVE-SERVER.md`) install the console behind a login and HTTPS on a fresh Ubuntu VM. Then rebuild the site with `make site BENCH_URL=https://<vm-name>` so the Live page links to it. Delete the VM afterwards.

## What was removed (2026-12)
Azure resource group `rg-sentinel` (VM `sentinel-vm`, its 200 GB disk with the Yocto build cache, public IP, DNS name, firewall, network). Not kept, on purpose: the Yocto build tree, sstate cache and source downloads (about 87 GB). They are re-creatable: rebuilding an image from source takes several hours on a new machine (`bench/build-image.sh`, OpenBMC revision above, settings in `build-conf.tar.gz`). Every image that was built is kept in the two releases.

Already lost before the cleanup (with the old Mac folder, not on the VM): the private half of the throw-away P06 test signing key. Stories that sign test packages for the hardened image need a new key (`openssl genrsa`) and a rebuilt hardened image, as `bench/keys/README.md` says.
