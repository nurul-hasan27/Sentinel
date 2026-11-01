"""observe/footprint — image footprint from saved Yocto buildhistory files (P09, deviation 27). Plain English: reads the build's own
list of installed package sizes and says how much of the image is Sentinel's. README: blocks/observe/footprint/README.md"""
from pathlib import Path
from sentinel.blocks import ROOT
from sentinel.sdk import Assertion, Block


def read_sizes(path: Path) -> dict[str, int]:
    """installed-package-sizes.txt lines look like '1234 KiB name' (buildhistory); returns name -> KiB."""
    out = {}
    for line in path.read_text().splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] == "KiB" and parts[0].isdigit():
            out[parts[2]] = int(parts[0])
    return out


def read_info(path: Path) -> dict[str, str]:
    """image-info.txt lines look like 'KEY = value'."""
    out = {}
    for line in path.read_text().splitlines():
        if " = " in line:
            k, v = line.split(" = ", 1); out[k.strip()] = v.strip()
    return out


def summarise(d: Path, prefix: str = "sentinel-", top: int = 10) -> dict:
    sizes = read_sizes(d / "installed-package-sizes.txt")
    info = read_info(d / "image-info.txt") if (d / "image-info.txt").exists() else {}
    total = sum(sizes.values())
    ours = {k: v for k, v in sizes.items() if k.startswith(prefix)}
    return {"packages": len(sizes), "installed_kib": total, "sentinel_packages": ours, "sentinel_kib": sum(ours.values()),
            "sentinel_share_percent": round(100 * sum(ours.values()) / total, 2) if total else 0.0,
            "image_size_kib": int(info["IMAGESIZE"]) if info.get("IMAGESIZE", "").isdigit() else None,
            "largest": sorted(sizes.items(), key=lambda kv: -kv[1])[:top], "source": str(d)}


class Impl(Block):
    async def run(self, ctx, p):
        d = Path(p["buildhistory_dir"])
        d = d if d.is_absolute() else ROOT / d
        if not (d / "installed-package-sizes.txt").exists():
            raise RuntimeError(f"no buildhistory image folder at {d} (expected installed-package-sizes.txt)")
        s = summarise(d, p["prefix"])
        ctx.emit(title_plain=f"Footprint of {p['image']}: Sentinel {s['sentinel_kib']} KiB of {s['installed_kib']} KiB installed ({s['sentinel_share_percent']} %)",
                 result=f"{s['packages']} packages, {len(s['sentinel_packages'])} Sentinel", frm="operator", to="operator", kind="result", ref="footprint:buildhistory",
                 plain="Read from the build's own list of installed package sizes (Yocto buildhistory), not typed in. Installed sizes, uncompressed; the flash image is compressed.")
        return {"image": p["image"], **{k: s[k] for k in ("packages", "installed_kib", "sentinel_kib", "sentinel_share_percent", "image_size_kib", "source")},
                "sentinel_packages": s["sentinel_packages"], "largest": s["largest"]}

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("the build lists installed packages", o["packages"] > 0, f"{o['packages']} packages"),
                Assertion("Sentinel packages are found in the image", len(o["sentinel_packages"]) > 0, ", ".join(sorted(o["sentinel_packages"]))),
                Assertion("the Sentinel share is computed from the same list", abs(o["sentinel_share_percent"] - round(100 * o["sentinel_kib"] / o["installed_kib"], 2)) < 1e-9,
                          f"{o['sentinel_kib']} / {o['installed_kib']} KiB")]
