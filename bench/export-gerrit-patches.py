#!/usr/bin/env python3
"""export-gerrit-patches.py <git-dir> <base> <tip> <repo> <out-dir> [<seed-change>...]
Plain English: turns the rebased commits between <base> and <tip> into numbered patch files for meta-sentinel, each
tagged with 'Upstream-Status: Submitted [<Gerrit link>]' (Yocto requires the tag). Change numbers come from Gerrit's
'related changes' list for the seed change(s), matched by subject. Read-only towards Gerrit."""
import json, subprocess, sys, urllib.request, pathlib, re
gitdir, base, tip, repo, out = sys.argv[1:6]; seeds = sys.argv[6:]
G = "https://gerrit.openbmc.org"
def get(u): return json.loads(urllib.request.urlopen(G + u).read().decode().split("\n", 1)[1])
subj2num = {}
for s in seeds:
    for x in get(f"/changes/{repo.replace('/', '%2F')}~{s}/revisions/current/related")["changes"]:
        subj2num[x["commit"]["subject"]] = x["_change_number"]
revs = subprocess.run(["git", "-C", gitdir, "rev-list", "--reverse", f"{base}..{tip}"], capture_output=True, text=True, check=True).stdout.split()
outp = pathlib.Path(out); outp.mkdir(parents=True, exist_ok=True)
for n, r in enumerate(revs, 1):
    subj = subprocess.run(["git", "-C", gitdir, "log", "-1", "--format=%s", r], capture_output=True, text=True).stdout.strip()
    num = subj2num.get(subj)
    patch = subprocess.run(["git", "-C", gitdir, "format-patch", "-1", "--stdout", r], capture_output=True, text=True).stdout
    tag = f"Upstream-Status: Submitted [{G}/c/{repo}/+/{num}]" if num else "Upstream-Status: Submitted [Gerrit, number not matched]"
    patch = re.sub(r"^---$", tag + "\n---", patch, count=1, flags=re.M)
    slug = re.sub(r"[^a-z0-9]+", "-", subj.lower()).strip("-")[:60]
    (outp / f"{n:04d}-{num or 'x'}-{slug}.patch").write_text(patch)
    print(f"{n:04d} {num} {subj}")
