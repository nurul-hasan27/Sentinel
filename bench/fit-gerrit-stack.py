#!/usr/bin/env python3
"""fit-gerrit-stack.py <repo> <git-dir> <out-dir> <change>...  (read-only; posts nothing)
Plain English: downloads each listed open Gerrit change at its newest patchset, in order, and tries to apply them one
after another on a scratch copy of our pinned source, so we know which ones fit before we build.
Writes <out-dir>/NNNN-<change>-ps<patchset>.patch for every change that applied and prints a table."""
import base64, json, subprocess, sys, tempfile, urllib.request, pathlib, shutil

repo, gitdir, out = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); changes = sys.argv[4:]
G = "https://gerrit.openbmc.org"
def get(u):
    t = urllib.request.urlopen(G + u).read().decode(); return json.loads(t.split("\n", 1)[1])
out.mkdir(parents=True, exist_ok=True)
tmp = pathlib.Path(tempfile.mkdtemp())
subprocess.run(["git", "clone", "-q", "--shared", str(gitdir), str(tmp / "w")], check=True)
w = tmp / "w"
rows = []
for n, c in enumerate(changes, 1):
    info = get(f"/changes/{repo.replace('/', '%2F')}~{c}/?o=CURRENT_REVISION")
    ps = info["revisions"][info["current_revision"]]["_number"]
    raw = urllib.request.urlopen(f"{G}/changes/{repo.replace('/', '%2F')}~{c}/revisions/current/patch").read()
    patch = base64.b64decode(raw)
    r = subprocess.run(["git", "apply", "--index", "-"], input=patch, cwd=w, capture_output=True)
    ok = r.returncode == 0
    if ok:
        subprocess.run(["git", "-c", "user.email=x@x", "-c", "user.name=x", "commit", "-q", "-m", f"change {c}"], cwd=w, check=True)
        name = f"{n:04d}-{c}-ps{ps}.patch"
        subprocess.run(["bash", "-c", "true"])
        (out / name).write_bytes(patch)
    rows.append((c, ps, info["subject"][:60], "yes" if ok else "NO: " + r.stderr.decode().strip().splitlines()[0][:90], info["status"]))
print("| Change | Patchset | Subject | Applies in order? | Gerrit status |\n|---|---|---|---|---|")
for r in rows: print("| " + " | ".join(map(str, r)) + " |")
shutil.rmtree(tmp, ignore_errors=True)
