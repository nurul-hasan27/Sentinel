"""P08 task 1: several emulated BMCs side by side. The shell script is run with a fake QEMU (a script that records its arguments and sleeps), in a temporary base folder,
so no real emulator is started and a running bench is never touched."""
import os, subprocess, time
from pathlib import Path
import pytest
from sentinel.satellite import ports_for

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "bench/qemu-local.sh"


@pytest.fixture
def env(tmp_path):
    fake = tmp_path / "fake-qemu"
    fake.write_text('#!/bin/sh\necho "$@" > "$SENTINEL_RUN_BASE_ARGS.$$"\nexec sleep 300\n'); fake.chmod(0o755)
    base = tmp_path / "run"
    e = {**os.environ, "QEMU": str(fake), "SENTINEL_RUN_BASE": str(base), "SENTINEL_RUN_BASE_ARGS": str(tmp_path / "args"), "IMG": str(tmp_path / "img")}
    e.pop("INSTANCE", None)
    yield e, base, tmp_path
    subprocess.run([str(SCRIPT), "down"], env=e, capture_output=True)


def up(e, n=None):
    ee = {**e, **({"INSTANCE": str(n)} if n is not None else {})}
    r = subprocess.run([str(SCRIPT), "up"], env=ee, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return ee


def wait_args(tmp: Path, want: int = 1) -> str:
    for _ in range(50):
        got = [p.read_text() for p in tmp.glob("args.*") if p.read_text().strip()]
        if len(got) >= want: return " ".join(got)
        time.sleep(0.1)
    return ""


def alive(base: Path, n: int) -> bool:
    d = base if n == 0 else Path(f"{base}-{n}")
    f = d / "qemu.pid"
    if not f.exists(): return False
    try: os.kill(int(f.read_text()), 0); return True
    except OSError: return False


def test_ports_and_folders_follow_the_instance_number():
    assert ports_for(0)["ssh"] == 2222 and ports_for(0)["https"] == 2443 and str(ports_for(0)["run"]) == "/tmp/sentinel"
    assert ports_for(3)["ssh"] == 2252 and ports_for(3)["https"] == 2473 and str(ports_for(3)["run"]) == "/tmp/sentinel-3"
    with pytest.raises(ValueError): ports_for(10)


def test_instance_zero_keeps_the_ports_every_older_story_uses(env):
    e, base, tmp = env
    up(e)
    args = wait_args(tmp)
    assert "hostfwd=tcp:127.0.0.1:2222-:22" in args and "hostfwd=tcp:127.0.0.1:2443-:443" in args and "sentinel-bmc0" in args
    assert alive(base, 0)


def test_two_instances_run_side_by_side_on_their_own_ports(env):
    e, base, tmp = env
    up(e, 0); up(e, 2)
    args = wait_args(tmp, 2)
    assert "2242-:22" in args and "2463-:443" in args and "sentinel-bmc2" in args
    assert alive(base, 0) and alive(base, 2)


def test_down_with_an_instance_stops_only_that_one_and_down_alone_stops_all(env):
    e, base, tmp = env
    up(e, 0); up(e, 1); up(e, 2); time.sleep(0.3)
    subprocess.run([str(SCRIPT), "down"], env={**e, "INSTANCE": "1"}, capture_output=True)
    time.sleep(0.3)
    assert alive(base, 0) and not alive(base, 1) and alive(base, 2)
    subprocess.run([str(SCRIPT), "down"], env=e, capture_output=True)
    time.sleep(0.3)
    assert not alive(base, 0) and not alive(base, 2)


def test_a_bad_instance_number_is_refused(env):
    e, base, tmp = env
    r = subprocess.run([str(SCRIPT), "up"], env={**e, "INSTANCE": "x"}, capture_output=True, text=True)
    assert r.returncode == 2
