#!/usr/bin/env python3
"""run-queue.py — the P10 rerun queue. Plain English: runs the stories listed in docs/phases/P10-final-image-and-live-bench/RERUN-SET.yaml, one at a time,
on the p10 images only. It can be stopped and started again (it remembers what is done in evidence/P10/QUEUE.json). A failed story is tried again
up to 3 times in total; every attempt is kept as its own folder and a story that passed only after a failed attempt is marked flaky. Nothing is hidden.
Each finished attempt becomes evidence/P10/runs/<story>/<image>/attempt-<n>/ with the raw bundle, record.json and logs/.
Usage: run-queue.py [--limit N] [--only story,story] [--dry-run]     Needs a clean git tree outside evidence/ (bench/run-story-evidence.sh checks it)."""
import argparse, atexit, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
SET = ROOT / "docs/phases/P10-final-image-and-live-bench/RERUN-SET.yaml"
OUT = ROOT / "evidence/P10"
IMAGES = {"default": "evb-ast2600-p10", "hardened": "evb-ast2600-p10-hardened"}
MAX_ATTEMPTS = int(os.environ.get("QUEUE_MAX_ATTEMPTS", "3"))
CACHE = ROOT / "bench/.cache"
_sha = {}


def image_sha(variant):
    f = CACHE / f"{IMAGES[variant]}.static.mtd"
    if variant not in _sha:
        _sha[variant] = hashlib.sha256(f.read_bytes()).hexdigest()
    return _sha[variant]


def point_current_at(variant):
    """Stories that do not name an image boot bench/.cache/current.mtd: make that link the p10 image of this variant (found 2026-11-03: it was still s17)."""
    link, tmp = CACHE / "current.mtd", CACHE / "current.mtd.tmp"
    if tmp.is_symlink() or tmp.exists():
        tmp.unlink()
    tmp.symlink_to(f"{IMAGES[variant]}.static.mtd")
    os.replace(tmp, link)


def jobs():
    d = yaml.safe_load(SET.read_text())
    out = [(s, "default") for s in d["default"]]
    for s in d["hardened"]:
        out.append((s.split("@")[0], "hardened") if "@" in s else (s, "hardened"))
    return out


def load_q():
    f = OUT / "QUEUE.json"
    return json.loads(f.read_text()) if f.exists() else {}


def save_q(q):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "QUEUE.json").write_text(json.dumps(q, indent=1, sort_keys=True) + "\n")


def run_once(story, variant, attempt):
    env = dict(os.environ, PHASE="P10-raw", EVID_SUFFIX=f"-{variant}-a{attempt}")
    env["SENTINEL_IMAGE_DEFAULT"] = IMAGES["default"]
    env["SENTINEL_IMAGE_HARDENED"] = IMAGES["hardened"]
    # flagship stories have no hardened form of their own: ask for it with a variable
    story_file = ROOT / "stories" / f"{story}.yaml"
    if variant == "hardened" and "hardened" not in story:
        env["SENTINEL_SETS"] = f"--set image={IMAGES['hardened']}"
    t0 = time.time()
    p = subprocess.run(["bash", str(ROOT / "bench/run-story-evidence.sh"), str(story_file)], env=env, capture_output=True, text=True, cwd=ROOT)
    raw = ROOT / "evidence/P10-raw/final" / f"{story}-{variant}-a{attempt}"
    return p, raw, round(time.time() - t0)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--only", default=""); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    only = set(filter(None, a.only.split(",")))
    q, done_now = load_q(), 0
    orig = os.readlink(CACHE / "current.mtd") if (CACHE / "current.mtd").is_symlink() else None
    def restore():
        if orig:
            t = CACHE / "current.mtd.tmp"; t.symlink_to(orig); os.replace(t, CACHE / "current.mtd")
    atexit.register(restore)
    todo = [(s, v) for s, v in jobs() if (not only or s in only)]
    dirty = subprocess.run(["git", "status", "--porcelain", "--", ".", ":!evidence"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    if dirty and not a.dry_run:
        sys.exit("refusing: the git tree has uncommitted changes outside evidence/ (commit first, so every run names a real build):\n" + dirty[:300])
    for img in IMAGES.values():
        if not a.dry_run and not (ROOT / f"bench/.cache/{img}.static.mtd").exists():
            sys.exit(f"missing image bench/.cache/{img}.static.mtd")
    for story, variant in todo:
        key = f"{story}@{variant}"
        st = q.setdefault(key, {"story": story, "variant": variant, "image": IMAGES[variant], "status": "todo", "attempts": []})
        if st["status"] in ("ok", "failed"):
            continue
        if a.dry_run:
            print("would run", key); continue
        if a.limit and done_now >= a.limit:
            break
        while len(st["attempts"]) < MAX_ATTEMPTS:
            n = len(st["attempts"]) + 1
            point_current_at(variant)
            for _ in range(40):                              # a dirty tree is somebody editing: wait (up to ~20 min), it is not an attempt
                p, raw, secs = run_once(story, variant, n)
                if p.returncode == 2 and "working tree is not clean" in (p.stderr + p.stdout):
                    time.sleep(30); continue
                break
            att = {"n": n, "seconds": secs, "exit": p.returncode, "ok": False, "dir": None}
            if raw.exists():
                dest = OUT / "runs" / story / IMAGES[variant] / f"attempt-{n}"
                if dest.exists():
                    shutil.rmtree(dest)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(raw), str(dest))
                res = json.loads((dest / "result.json").read_text())
                att.update(ok=bool(res.get("ok")), dir=str(dest.relative_to(ROOT)), run_id=res.get("run_id"))
                booted = json.loads((dest / "env.json").read_text()).get("image_sha256")
                if booted != image_sha(variant):                  # the run must have booted the p10 image of this variant, else it does not count
                    att.update(ok=False, note=f"WRONG IMAGE: booted {str(booted)[:12]}, wanted {image_sha(variant)[:12]}")
                subprocess.run([sys.executable, str(ROOT / "bench/export-record.py"), str(dest), "--story-file", str(ROOT / "stories" / f"{story}.yaml"),
                                "--attempt", str(n), "--image-name", IMAGES[variant]], cwd=ROOT, capture_output=True)
            else:
                att["note"] = (p.stderr or p.stdout)[-300:]
            st["attempts"].append(att)
            save_q(q)
            print(f"{key} attempt {n}: {'ok' if att['ok'] else 'FAILED'} ({secs}s)", flush=True)
            if att["ok"]:
                break
        ok = any(x["ok"] for x in st["attempts"])
        st["status"] = "ok" if ok else "failed"
        st["flaky"] = ok and not st["attempts"][0]["ok"]
        save_q(q); done_now += 1
    left = [k for k, v in q.items() if v["status"] == "todo"]
    print(f"queue: {sum(v['status']=='ok' for v in q.values())} ok, {sum(v['status']=='failed' for v in q.values())} failed, {len(left)} todo")


if __name__ == "__main__":
    main()
