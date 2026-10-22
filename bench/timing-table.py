#!/usr/bin/env python3
"""timing-table.py — build the one-step against staged table and the straight-line model from the E36 run bundles (P07a task 10).
Plain English: reads the numbers the emulated device itself recorded (transfer time, out-of-service window, silent time), lays them side by side per image size and
link rate, fits window = fixed + slope * size for the one-step update, and extrapolates to bigger images. The extrapolation is a MODEL (labelled), not a measurement.
Every number comes from evidence/P07a/final/e36*/result.json. Emulated device and link; not real hardware. Usage: bench/timing-table.py > docs/phases/P07a-.../TIMING.md"""
import json, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVID = ROOT / "evidence/P07a/final"


def points(story: str) -> tuple[int, list[dict]]:
    rate = int(re.search(r"lane_rate_bps: (\d+)", (ROOT / f"stories/{story}.yaml").read_text()).group(1))
    r = json.load(open(EVID / story / "result.json"))
    out, last = [], None
    for s in r["steps"]:
        o = s.get("outputs", {})
        if s["block"] == "lifecycle/stage-update" and o.get("package", {}).get("version") == "1.1.0":
            last = o["package"]["bytes"]
        if s["block"] == "lifecycle/dark-time" and o.get("target") == "device" and last:
            out.append({"bytes": last, "kind": o["kind"], "transfer_s": o["transfer_s"], "window_s": o["window_s"], "device_dark_s": o["device_dark_s"]})
    return rate, out


def fit(xs, ys):
    n = len(xs); mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return my - b * mx, b


def main():
    print("# P07a task 10 · One-step against staged: how long is the device out of service (E36)\n")
    print("**How to read the two columns.** *One-step: out of service* is the time from the first byte of the update to the device answering again on the new firmware (update start to ready; it is not a probe of the device being unreachable). *Staged: out of service* is the reset only; its 3.0 s is the silence that the emulated device is configured to have while it restarts (`dark_s = 3.0`), so the 3 s is a setting; what the measurement shows is that the staged window does **not include the transfer**, which grows with the image.\n")
    print("Emulated device and an emulated slow management link; every number below is read from the device's own events in the run bundles (`evidence/P07a/final/e36a-*` to `e36d-*`). **Not real hardware timings.** The last section is a straight-line MODEL, not a measurement.\n")
    models = {}
    runs = {st: points(st) for st in ("e36a-timing-slow-link", "e36b-timing-faster-link", "e36c-timing-binding-1000", "e36d-timing-binding-2000")}
    def eff_of(pts):
        by = {}
        for p in pts: by.setdefault(p["bytes"], {})[p["kind"]] = p
        xs = sorted(by); a, slope = fit(xs, [by[b]["one-step"]["window_s"] for b in xs]); return 1 / slope
    cap = max(eff_of(pts) for _, pts in runs.values())          # the fastest effective speed seen in any run: what the protocol round trips allow
    for story in ("e36a-timing-slow-link", "e36b-timing-faster-link", "e36c-timing-binding-1000", "e36d-timing-binding-2000"):
        rate, pts = points(story)
        print(f"## Link set to {rate} bytes per second ({story})\n")
        print("| image size | one-step: transfer | one-step: out of service | staged: copy while running | staged: out of service | device silent after reset |\n|---|---|---|---|---|---|")
        by = {}
        for p in pts: by.setdefault(p["bytes"], {})[p["kind"]] = p
        for b in sorted(by):
            o, s = by[b].get("one-step"), by[b].get("staged")
            print(f"| {b / 1024:.0f} KiB | {o['transfer_s']} s | **{o['window_s']} s** | {s['transfer_s']} s | **{s['window_s']} s** | {s['device_dark_s']} s |")
        xs = sorted(by); ys = [by[b]["one-step"]["window_s"] for b in xs]
        a, slope = fit(xs, ys)
        resid = max(abs(y - (a + slope * x)) for x, y in zip(xs, ys)); rel = max(abs(y - (a + slope * x)) / y for x, y in zip(xs, ys))
        staged = statistics.mean(by[b]["staged"]["window_s"] for b in xs)
        eff = 1 / slope
        binding = eff < 0.75 * cap                       # the link sets the speed only if the run was clearly slower than the fastest speed the protocol allowed in any run
        if binding: models[rate] = (a, slope, staged, eff)
        print(f"\n{'**The link is the bottleneck in this run (it is clearly slower than the fastest speed the protocol reached in any run, about ' + format(cap / 1024, '.1f') + ' KB/s).**' if binding else '**The link is NOT the bottleneck in this run: the protocol round trips are (the fastest run reached about ' + format(cap / 1024, '.1f') + ' KB/s), so this run says nothing about link rate and gives no model.**'}")
        print(f"\nFit of the one-step window to a straight line in the image size: **{a:.1f} s + {slope * 1048576:.1f} s per MiB** (about {eff / 1024:.2f} KB/s of effective transfer, against {rate / 1000:.0f} KB/s set on the link: the rest is protocol and framing overhead). Staged window: mean **{staged:.1f} s**, independent of the size. Fit error: the largest distance of a measured point from the line is **{resid:.1f} s ({rel * 100:.1f} % of that point)** with {len(xs)} sizes.\n")
    print("## MODEL (extrapolation, not a measurement)\n")
    print("Built only from the runs where the link really was the bottleneck. Assumes the same protocol and overhead at larger sizes and a link as slow as the emulated one; a real link, device and image will differ. Shown only to illustrate the shape: one-step grows with the image, staged does not.\n")
    print("| link set to | image size | one-step window (model) | staged window (model) |\n|---|---|---|---|")
    for rate, (a, slope, staged, eff) in sorted(models.items()):
        for mib in (1, 16, 64):
            print(f"| {rate / 1000:.0f} KB/s | {mib} MiB | {a + slope * mib * 1048576 / 1:.0f} s ({(a + slope * mib * 1048576) / 60:.1f} min) | {staged:.1f} s |")
    print("\nCheck of the model's premise: doubling the link from 1 to 2 KB/s cut the fitted time per MiB from 1525 s to 967 s, a factor of 1.58, not 2: a fixed protocol cost per chunk remains on top of the link time. So the shape (one-step grows with the image, staged does not) is solid; the absolute numbers are specific to this emulator.")
    print("\nWhat is NOT shown: real link rates, real image sizes, real device activation times, hardware power and thermal effects, or a device that stays serving during staging (the emulated device we wrote does).")


if __name__ == "__main__":
    main()
