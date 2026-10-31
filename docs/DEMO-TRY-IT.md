# Try the Sentinel demo yourself (replay-only copy)

**EMULATED · NOT REAL HARDWARE.** This copy plays saved runs of an emulated server controller (OpenBMC in QEMU).
Nothing here starts a run, talks to a server or touches any machine. Every line on screen was recorded from a real probe
during a real run on the emulator; nothing is made up for the demo.

## What you get

A folder (`build/demo-static/`, also zipped as `build/sentinel-demo-static.zip`, about 0.4 MB) of plain web files. It has the same
screens as the live console:

- **Scenarios**: the stories, each with a "Replay saved run" link. The "Run live" buttons are switched off and say
  *replay of a saved emulator run, not real hardware*.
- **Replay**: hop by hop, with the **Plain / Engineering** toggle.
- **Evidence** (with the tamper-proof ledger check), **Bug vs fix**, **Blind window**, **Rack**, **Break it**, **Peer**, **TPM key**, **Hold release**, **Soak** (24 h soak, image footprint, CVE triage), **What it took**, **Present**.

Saved runs inside (14): the three flagships (`bad-night-in-the-rack`, `flagship-update-under-fire`, `flagship-rack-day`),
E31e, E32b, E39b, E42 (key present and key removed), plus the runs the Bug-vs-fix, Blind-window and Rack screens need
(forged-part-refused with and without the fix, E37, E38, E25, E26). The list is `demo/bundles.txt`.
Each run keeps only its trace, result, environment note, ledger and (where it exists) temperature or power curve.

## Differences from the live console (honest list)

- Run buttons, Composer "Save" and "Run", and "Step through" are switched off.
- The Composer cannot check a story (that needs the server). You can still browse the block palette.
- "Show raw record" (the raw probe file behind a hop) is not included.
- The ledger "Verify now" button shows the check made **when the demo was built**, with that time, not a new check.
- Six of the 14 runs show no ledger on their Evidence page: their saved bundles do not carry one that the checker can read (E37 and E38 among them). Nothing is invented in its place.
- The "What it took" counts are of this copy's folder contents for runs and stories, and of the project for the rest.
- The soak result is shown as it was measured, including its failed memory-growth check.

## Build it

On the Mac (needs Node and the project's `.venv`, both already there):

```bash
make demo-static
```

This builds the console in replay-only mode, copies the curated runs, writes the data files, and zips the folder.
Check it with `make demo-static-test` (10 Playwright checks, including replay of four stories and proof that no
run/live button or network call to a server works).

## Host it (pick one)

Nothing is published for you. The folder is plain files, so:

1. **Your own computer, now:** `cd build/demo-static && python3 -m http.server 8080`, then open <http://localhost:8080>.
   (Opening `index.html` by double-click does not work: browsers block loading the data files from disk.)
2. **Send to your manager:** send `build/sentinel-demo-static.zip`. They unzip it and run the same one-line command above (a Mac already has Python 3).
3. **A link, no install:** upload the unzipped folder to any static host (GitHub Pages, Netlify, Cloudflare Pages, Azure Static Web Apps, an S3 bucket, an nginx folder).
   Links inside are relative, so a sub-folder address works. Put a password in front of it (the host's access control) if it should not be public.
   Think before making it public: it shows the project's design and the run evidence, but no accounts, no secrets and no exploit details. (One block description in the palette names the public upstream default string `0penBmc`, as part of describing a hardening check.)

For a version where the manager can press **Run** on a live emulator, see [DEMO-LIVE-SERVER.md](DEMO-LIVE-SERVER.md).

## Not verified

Tested in Chromium (Playwright) on the Mac only. Not tried on Safari, Firefox or phones, and not tried on any real static host.
