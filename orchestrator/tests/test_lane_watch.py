"""sentinel-lane-watch (BMC-side lane recovery, P09) run on this machine with stub commands. The live proof is story E41b."""
import os, stat, subprocess, textwrap
from pathlib import Path
import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "meta-sentinel/recipes-phosphor/mctp/sentinel-mctp-lanes/sentinel-lane-watch.sh"


def stub(d: Path, name: str, body: str):
    p = d / name; p.write_text("#!/bin/sh\n" + textwrap.dedent(body)); p.chmod(p.stat().st_mode | stat.S_IEXEC)


@pytest.fixture
def box(tmp_path):
    bindir = tmp_path / "bin"; bindir.mkdir(); st = tmp_path / "st"; st.mkdir()
    stub(bindir, "logger", 'echo "$@" >> "$ST/log"\n')
    stub(bindir, "mctp", 'echo "7: dev mctpi2c9 index 7 ..."\n')
    # busctl: SetupEndpoint answers "yisb 9 1 ... " unless $ST/setup_fails exists; Remove and Record are logged
    stub(bindir, "busctl", r'''echo "$@" >> "$ST/busctl"
case "$*" in
  *SetupEndpoint*) [ -e "$ST/setup_fails" ] && exit 1; [ -e "$ST/heals" ] && touch "$ST/alive"; echo 'yisb 9 1 "/au/com/codeconstruct/mctp1/networks/1/endpoints/9" true';;
  *Remove*) exit 0;;
  *Record*) echo "t 1";;
esac
''')
    # pldmtool GetTID: ok while $ST/alive exists
    stub(bindir, "pldmtool", '[ -e "$ST/alive" ]\n')
    conf = tmp_path / "lanes.conf"; conf.write_text("i2c mctpi2c9 0x20\n")
    env = {**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}", "ST": str(st), "LANE_WATCH_CONF": str(conf), "LANE_WATCH_STATE": str(tmp_path / "state"),
           "LANE_WATCH_ONCE": "1", "LANE_WATCH_TICK": "0", "LANE_WATCH_FAILS": "3"}
    return tmp_path, st, env


def tick(env, n=1):
    for _ in range(n): subprocess.run(["sh", str(SCRIPT)], env=env, capture_output=True, text=True, timeout=20)


def read(p: Path): return p.read_text() if p.exists() else ""


def test_first_pass_sets_the_endpoint_up_and_remembers_it(box):
    tmp, st, env = box
    tick(env)
    assert (tmp / "state" / "i2c.eid").read_text().strip() == "9"
    assert "SetupEndpoint ay 1 0x20" in read(st / "busctl")


def test_an_answering_device_is_left_alone(box):
    tmp, st, env = box
    (st / "alive").write_text("")
    tick(env, 5)
    assert "Remove" not in read(st / "busctl")
    assert read(st / "busctl").count("SetupEndpoint") == 1


def test_three_silent_checks_forget_and_set_the_endpoint_up_again_and_record_it(box):
    tmp, st, env = box
    (st / "alive").write_text("")
    tick(env)                                   # set up, answers
    (st / "alive").unlink()                     # the device was reset and now is silent
    (st / "heals").write_text("")               # setting the endpoint up again gives the device its address back
    tick(env, 2)
    assert "Remove" not in read(st / "busctl"), "two silent checks are not enough"
    tick(env)
    bus = read(st / "busctl")
    assert "endpoints/9 au.com.codeconstruct.MCTP.Endpoint1 Remove" in bus
    assert bus.count("SetupEndpoint") == 2
    assert "lane_recovered" in bus and '"old_eid":9' in bus and '"new_eid":9' in bus


def test_a_failed_recovery_is_recorded_and_the_next_try_waits(box):
    tmp, st, env = box
    (st / "alive").write_text("")
    tick(env)
    (st / "alive").unlink()
    tick(env, 3)
    assert "lane_recovery_failed" in read(st / "busctl")
    (st / "setup_fails").write_text("")
    before = read(st / "busctl").count("SetupEndpoint")
    tick(env, 3)
    assert read(st / "busctl").count("SetupEndpoint") - before <= 1, "a lane that cannot be set up is not hammered every tick"


def test_no_interface_no_action(box):
    tmp, st, env = box
    stub(Path(env["PATH"].split(":")[0]), "mctp", "exit 0\n")
    tick(env, 3)
    assert "SetupEndpoint" not in read(st / "busctl")
