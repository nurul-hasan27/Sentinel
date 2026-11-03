# Put the replay site and the cloud-bench status page on Vercel (Nurul's step)
Plain English: Vercel serves the folder `site/` as it is. It runs no build. The folder holds the saved replays and the status page that checks whether the cloud bench is awake.

**What visitors get.** Every screen with the saved replays. A **Live bench** page that says "awake", "waking up", "sleeping or unreachable", or "error", and a link to the live bench when it is awake. Nothing on the site can switch the cloud machine on. All of it is labelled "emulated, not real hardware".

## Build the folder (on the Mac)
```bash
make site BENCH_URL=https://<name>.<region>.cloudapp.azure.com
git add site && git commit -m "site: refresh"
```
Use the Azure DNS name from `docs/DEMO-LIVE-SERVER.md` (step "DNS label"). Without `BENCH_URL` the Live bench page says no cloud bench is connected.

## Connect Vercel
1. Vercel dashboard → Add New → Project → import this private repository.
2. Framework preset: **Other**. Root directory: the repository root. Build command: leave empty. Output directory: `site` (also set in `vercel.json`).
3. Deploy. Every push that changes `site/` redeploys.
4. Check: open `<project>.vercel.app/#/live`. With the cloud machine off it must say "sleeping", not show a browser error; with it on it must say "awake".

## Things to know
- **The site is public** to anyone who has the address (the repository stays private). It shows saved emulator runs only: no logins, no keys. If you want it private, use Vercel's password protection (paid plans).
- The status check is a plain read of `https://<bench>/api/health` from the visitor's browser; nothing is stored. It needs the cloud bench to have HTTPS (Caddy with the DNS name).
- `status.json` is optional: publish `{"state":"sleeping","since":"<time>"}` next to the site (and set `VITE_STATUS_URL` at build time) if you want the page to say since when.
