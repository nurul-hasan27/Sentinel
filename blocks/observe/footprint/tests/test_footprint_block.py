"""observe/footprint against a small buildhistory-format fixture (test data only, not evidence)."""
import asyncio, importlib.util
from pathlib import Path
from types import SimpleNamespace

_P = Path(__file__).resolve().parents[1] / "block.py"
_spec = importlib.util.spec_from_file_location("observe_footprint", _P); blockmod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(blockmod)


class Events(list):
    def __call__(self, **k): self.append(k)


def run(d, **p):
    ctx = SimpleNamespace(bench=None, emit=Events(), outputs={})
    p = {"buildhistory_dir": str(d), "image": "test", "prefix": "sentinel-", **p}
    blk = blockmod.Impl(); ctx.outputs = asyncio.run(blk.run(ctx, p)); return ctx, asyncio.run(blk.verify(ctx, p))


def test_sizes_and_share_come_from_the_file(tmp_path):
    (tmp_path / "installed-package-sizes.txt").write_text("900 KiB bmcweb\n80 KiB sentinel-daemons\n20 KiB sentinel-trust\n")
    (tmp_path / "image-info.txt").write_text("IMAGESIZE = 1234\nIMAGE_FEATURES = x\n")
    ctx, a = run(tmp_path)
    o = ctx.outputs
    assert o["packages"] == 3 and o["installed_kib"] == 1000 and o["sentinel_kib"] == 100 and o["sentinel_share_percent"] == 10.0
    assert o["image_size_kib"] == 1234 and all(x.ok for x in a)


def test_missing_folder_is_an_error(tmp_path):
    try:
        run(tmp_path / "nope"); assert False
    except RuntimeError as e:
        assert "no buildhistory" in str(e)


def test_real_saved_buildhistory_of_the_s19_default_image():
    """Reads the build files saved from the VM (evidence/P09/footprint); skipped where the evidence is absent."""
    import pytest
    d = Path(__file__).resolve().parents[4] / "evidence/P09/footprint/buildhistory-s19/default/buildhistory-image"
    if not (d / "installed-package-sizes.txt").exists():
        pytest.skip("saved buildhistory not present")
    ctx, a = run(d)
    assert ctx.outputs["packages"] > 200 and "sentinel-daemons" in ctx.outputs["sentinel_packages"] and all(x.ok for x in a)
