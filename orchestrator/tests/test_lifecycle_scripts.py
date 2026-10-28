"""The BMC-side shell programs, run on this machine with stub commands (busctl, systemctl, pldmtool ...). The live proof is stories E21-E23b."""
import os, stat, subprocess, textwrap, time
from pathlib import Path
import pytest

FILES = Path(__file__).resolve().parents[2] / "meta-sentinel/recipes-sentinel/sentinel-lifecycle/files"


def stub(dirpath: Path, name: str, body: str):
    p = dirpath / name; p.write_text("#!/bin/sh\n" + textwrap.dedent(body)); p.chmod(p.stat().st_mode | stat.S_IEXEC)


@pytest.fixture
def box(tmp_path):
    bindir = tmp_path / "bin"; bindir.mkdir()
    state = tmp_path / "state"; state.mkdir()
    for c in ("logger",): stub(bindir, c, 'echo "$@" >> "$STATE/log"\n')
    stub(bindir, "sha256sum", 'for f in "$@"; do h=$(shasum -a 256 "$f" 2>/dev/null | cut -d" " -f1) || exit 1; [ -n "$h" ] && echo "$h  $f" || exit 1; done\n')
    BUSCTL = r"""echo "$@" >> "$STATE/busctl"
case "$*" in
  *IssuePermit*) if [ -f "$STATE/decide" ]; then sed 's/"[^"]*" [0-9]*$/"" 5/' "$STATE/decide"; else echo "(ssst) \"allow\" \"default-allow\" \"$(printf 'ab%.0s' $(seq 1 83))\" 1"; fi;;
  *CheckRelease*) cat "$STATE/release" 2>/dev/null || echo 'bsst true "ok" "on the signed release list" 3';;
  *Decide*) cat "$STATE/decide" 2>/dev/null || echo '(ssst) "allow" "default-allow" "ok" 1';;
  *Record*) cat "$STATE/record_rc" >/dev/null 2>&1 && exit 1; echo "t 1";;
  *Holds*) echo "as 0";;
esac
"""
    stub(bindir, "busctl", BUSCTL)
    stub(bindir, "systemctl", 'echo "$@" >> "$STATE/systemctl"\ncase "$1" in is-active) u=$2; [ "$u" = --quiet ] && u=$3; st=$(cat "$STATE/state_$u" 2>/dev/null || echo active); [ "$2" = --quiet ] || echo $st; [ $st = active ] && exit 0 || exit 3;; esac\nexit 0\n')
    stub(bindir, "pldmtool", 'echo "$@" >> "$STATE/pldmtool"\ncase "$*" in *raw*) cat "$STATE/permit_rx" 2>/dev/null || echo "pldmtool: Rx: 00 3f 01 00";; esac\nexit 0\n')
    env = {**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}", "STATE": str(state), "RUN": str(tmp_path / "run"), "STORE": str(tmp_path / "store"),
           "SENTINEL_LIFECYCLE_CONF": str(tmp_path / "none.conf")}
    # the scripts source /usr/lib/sentinel/lifecycle.sh: run copies with that path rewritten
    lib = tmp_path / "lifecycle.sh"; lib.write_text((FILES / "lifecycle.sh").read_text())
    def script(name):
        p = tmp_path / name; p.write_text((FILES / name).read_text().replace("/usr/lib/sentinel/lifecycle.sh", str(lib))); p.chmod(0o755); return p
    return SimpleBox(tmp_path, env, state, script)


class SimpleBox:
    def __init__(self, tmp, env, state, script): self.tmp, self.env, self.state, self.script = tmp, env, state, script
    def run(self, name, *args, timeout=20, extra=None):
        return subprocess.run(["sh", str(self.script(name)), *args], env={**self.env, **(extra or {})}, capture_output=True, text=True, timeout=timeout)
    def log(self): return (self.state / "log").read_text() if (self.state / "log").exists() else ""
    def busctl(self): return (self.state / "busctl").read_text() if (self.state / "busctl").exists() else ""


def roll_args(box, apply="Immediate"):
    """Gate arguments of the stored rollback package (the announcement counts only for that exact file)."""
    import hashlib
    store = box.tmp / "store"; store.mkdir(exist_ok=True); (store / "rollback.pldm").write_bytes(b"the old package")
    return f"boardName=B,applyTime={apply},sha256=" + hashlib.sha256(b"the old package").hexdigest()


def test_staging_question_only_for_a_package_that_cannot_switch_the_device_by_itself(box):
    """Measured on the P07 image: an 'OnReset' label on a package that activates automatically switched the device while a leak hold was open."""
    base = "boardName=B,applyTime=OnReset,sha256=" + "ab" * 32 + ",pkgversion=x,size=5,activation="
    box.run("sentinel-update-gate", base + "4")                          # medium-specific reset only: really staged
    assert "firmware.stage" in box.busctl() and "firmware.activate" not in box.busctl()
    for bits in ("1", "2", "3", "5", ""):                                # automatic, self-contained, both, mixed, field missing
        (box.state / "busctl").unlink()
        box.run("sentinel-update-gate", base + bits)
        assert "firmware.activate" in box.busctl() and "firmware.stage" not in box.busctl(), bits


def test_gate_asks_the_right_question_for_each_apply_time(box):
    assert box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate").returncode == 0
    assert "firmware.activate" in box.busctl()
    box.run("sentinel-update-gate", "boardName=B,applyTime=OnReset,activation=4")
    assert "firmware.stage" in box.busctl()
    run = box.tmp / "run"; run.mkdir(exist_ok=True); (run / "window.lock").mkdir(exist_ok=True); (run / "rollback").write_text(str(int(time.time())))
    (box.state / "busctl").unlink()
    box.run("sentinel-update-gate", roll_args(box))
    assert "firmware.rollback" in box.busctl()


def test_a_stale_rollback_marker_does_not_weaken_the_gate(box):
    run = box.tmp / "run"; run.mkdir(exist_ok=True)
    (run / "rollback").write_text(str(int(time.time()) - 5000)); (run / "window.lock").mkdir(exist_ok=True)      # too old
    box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate")
    assert "firmware.activate" in box.busctl() and "firmware.rollback" not in box.busctl()
    (box.state / "busctl").unlink(); (run / "rollback").write_text(str(int(time.time()))); (run / "window.lock").rmdir()      # no window running
    box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate")
    assert "firmware.activate" in box.busctl() and "firmware.rollback" not in box.busctl()


def test_activation_and_rollback_need_a_permit_that_the_device_accepts(box):
    box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate,sha256=" + "ab" * 32 + ",activation=1")
    log = box.busctl(); tool = (box.state / "pldmtool").read_text()
    assert "IssuePermit" in log and "firmware.activate" in log and "raw -m 9 -d 0x80 0x3f 0x01 0xab" in tool           # sent to the device as the OEM command, 83 bytes
    assert tool.count("0xab") == 83


def test_staging_alone_asks_no_permit(box):
    box.run("sentinel-update-gate", "boardName=B,applyTime=OnReset,sha256=" + "ab" * 32 + ",activation=4")
    assert "firmware.stage" in box.busctl() and "IssuePermit" not in box.busctl() and " raw " not in (box.state / "pldmtool").read_text()


def test_gate_stops_when_the_device_does_not_accept_the_permit(box):
    (box.state / "permit_rx").write_text("pldmtool: Rx: 00 3f 01 82\n")                                           # completion code 0x82: bad signature
    r = box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate,sha256=" + "ab" * 32 + ",activation=1")
    assert r.returncode == 1 and "Record ss update_failed" in box.busctl() and "device-refused-permit" in box.busctl()


def test_device_reset_gives_the_permit_before_it_pulses_the_line(box):
    r = box.run("sentinel-device-reset")
    assert r.returncode == 0 and "IssuePermit" in box.busctl() and "raw" in (box.state / "pldmtool").read_text()


def test_gate_refuses_a_package_that_is_not_on_the_signed_release_list(box):
    (box.state / "release").write_text('bsst false "unlisted" "not on the list" 9\n')
    r = box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate,sha256=" + "ab" * 32 + ",pkgversion=x,size=5")
    assert r.returncode == 1
    log = box.busctl()
    assert "CheckRelease" in log and "Decide" not in log                     # the question about the leak is never even asked
    assert '"sha256":"' + "ab" * 32 + '"' in log                                # the hash from pldmd reaches the Coordinator
    assert (box.tmp / "run" / "failed.marker").exists()                       # the task watcher must not write a second failure


def test_gate_refuses_when_no_hash_is_given_by_pldmd(box):
    (box.state / "release").write_text('bsst false "unlisted" "no hash" 9\n')
    assert box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate").returncode == 1


def test_the_rollback_announcement_only_counts_for_the_stored_rollback_package(box):
    run = box.tmp / "run"; run.mkdir(exist_ok=True); (run / "window.lock").mkdir(exist_ok=True); (run / "rollback").write_text(str(int(time.time())))
    store = box.tmp / "store"; store.mkdir(exist_ok=True); (store / "rollback.pldm").write_bytes(b"the old package")
    import hashlib
    good = hashlib.sha256(b"the old package").hexdigest()
    box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate,sha256=" + "cd" * 32)       # some other file
    assert "firmware.activate" in box.busctl() and "firmware.rollback" not in box.busctl()
    assert (run / "rollback").exists()                                                         # not consumed
    (box.state / "busctl").unlink()
    box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate,sha256=" + good)
    assert "firmware.rollback" in box.busctl() and not (run / "rollback").exists()


def test_gate_stops_the_update_on_defer_and_deny_and_records_it(box):
    for verdict in ("defer", "deny", "error"):
        (box.state / "decide").write_text(f'(ssst) "{verdict}" "some-rule" "because" 5\n')
        (box.state / "busctl").unlink(missing_ok=True)
        r = box.run("sentinel-update-gate", "boardName=B,applyTime=Immediate")
        assert r.returncode == 1, verdict
        assert "Record ss update_failed" in box.busctl() and '"stage":"gate"' in box.busctl() and verdict in box.busctl()


def test_device_reset_is_refused_unless_the_coordinator_allows(box):
    (box.state / "decide").write_text('(ssst) "defer" "leak-blocks-firmware" "leak" 5\n')
    r = box.run("sentinel-device-reset")
    assert r.returncode == 3 and "update_failed" in box.busctl()


def _golden(box, content="rules-v1"):
    live = box.tmp / "etc" / "sentinel"; live.mkdir(parents=True); f = live / "rules.json"; f.write_text(content)
    gold = box.tmp / "gold"; (gold / str(live).lstrip("/")).mkdir(parents=True)
    (gold / str(f).lstrip("/")).write_text(content)
    import hashlib
    (gold / "MANIFEST.sha256").write_text(f"{hashlib.sha256(content.encode()).hexdigest()}  {f}\n")
    return f, gold


def test_heal_restores_a_damaged_config_file_and_records_fingerprints_only(box):
    f, gold = _golden(box)
    f.write_text("GARBAGE{{")
    p = subprocess.Popen(["sh", str(box.script("sentinel-heal"))], env={**box.env, "GOLD": str(gold), "TICK": "1", "STARTUP_GRACE_S": "0", "UNITS": "x.service", "SPOOL": str(box.tmp / "spool")}, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(3); p.terminate()
    assert f.read_text() == "rules-v1"
    b = box.busctl()
    assert "Record ss config_restored" in b and "GARBAGE" not in b and "expected_sha256" in b
    assert "restart sentinel-coordinator.service" in (box.state / "systemctl").read_text()


def test_heal_keeps_the_fact_when_the_coordinator_is_down_and_sends_it_later(box):
    f, gold = _golden(box)
    f.write_text("damaged")
    (box.state / "record_rc").write_text("1")                   # every Record fails: the Coordinator is down
    spool = box.tmp / "spool"
    p = subprocess.Popen(["sh", str(box.script("sentinel-heal"))], env={**box.env, "GOLD": str(gold), "TICK": "1", "STARTUP_GRACE_S": "0", "UNITS": "x.service", "SPOOL": str(spool)}, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(2.5)
    assert spool.exists() and "config_restored" in spool.read_text()
    (box.state / "record_rc").unlink()                           # the Coordinator is back
    time.sleep(3); p.terminate()
    assert not spool.exists() or spool.read_text() == ""


def _heal(box, gold, units, secs):
    p = subprocess.Popen(["sh", str(box.script("sentinel-heal"))], env={**box.env, "GOLD": str(gold), "TICK": "1", "STARTUP_GRACE_S": "0", "UNITS": units, "SPOOL": str(box.tmp / "spool")},
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(secs); p.terminate()


def test_heal_does_not_touch_a_unit_that_is_still_starting(box):
    f, gold = _golden(box)
    (box.state / "state_mctpd.service").write_text("activating")
    _heal(box, gold, "mctpd.service", 3.5)
    assert "restart mctpd.service" not in (box.state / "systemctl").read_text()


def test_heal_restarts_a_unit_that_stays_down_and_records_it(box):
    f, gold = _golden(box)
    (box.state / "state_pldmd.service").write_text("failed")
    _heal(box, gold, "pldmd.service", 4)
    assert "restart pldmd.service" in (box.state / "systemctl").read_text()


def test_heal_waits_before_its_first_look(box):
    f, gold = _golden(box)
    f.write_text("damaged")
    p = subprocess.Popen(["sh", str(box.script("sentinel-heal"))], env={**box.env, "GOLD": str(gold), "TICK": "1", "STARTUP_GRACE_S": "30", "UNITS": "x.service", "SPOOL": str(box.tmp / "spool")},
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(2); p.terminate()
    assert f.read_text() == "damaged"        # nothing touched during the start-up grace period


def test_attest_of_a_rollback_never_starts_a_new_window(box):
    run = box.tmp / "run"; run.mkdir(exist_ok=True); (run / "window.lock").mkdir(exist_ok=True); (run / "rollback").write_text(str(int(time.time())))
    (box.tmp / "store").mkdir(exist_ok=True); (box.tmp / "store" / "rollback.version").write_text("1.0.0")
    stub(box.tmp / "bin", "systemd-run", 'echo "$@" >> "$STATE/systemd-run"\n')
    stub(box.tmp / "bin", "pldmtool", 'case "$*" in *GetFirmwareParameters*) echo \'"ActiveComponentImageSetVersionString": "1.0.0",\';; esac\nexit 0\n')
    (box.state / "busctl").unlink(missing_ok=True)
    stub(box.tmp / "bin", "busctl", 'echo "$@" >> "$STATE/busctl"\ncase "$*" in *LastAttestation*) echo \'(sssxt) "trusted" "match" "1.0.0" 7 \'$(date +%s);; *Record*) echo "t 1";; esac\nexit 0\n')
    r = box.run("sentinel-update-attest", "boardName=B,applyTime=Immediate", timeout=60, extra={"ATTEST_WAIT_S": "6"})
    assert not (box.state / "systemd-run").exists(), r.stdout + r.stderr


def _watch(box, journal_text, marker=False, busctl_body=None):
    stub(box.tmp / "bin", "pldmtool", 'echo "$@" >> "$STATE/pldmtool"\nexit 0\n')
    stub(box.tmp / "bin", "journalctl", f"cat <<'EOF2'\n{journal_text}\nEOF2\n")
    stub(box.tmp / "bin", "busctl", busctl_body or 'echo "$@" >> "$STATE/busctl"\ncase "$*" in *get-property*) exit 1;; esac\nexit 0\n')
    run = box.tmp / "run"; run.mkdir(exist_ok=True)
    if marker: (run / "failed.marker").write_text("")
    (box.state / "busctl").unlink(missing_ok=True)
    box.run("sentinel-update-task-watch", "/x", timeout=30)
    return box.busctl()


END = "Oct 22 00:12:31 evb pldmd[269]: Firmware update time: 28749ms"


def test_task_watch_records_a_failure_even_when_the_task_object_is_already_gone(box):
    b = _watch(box, "Oct 22 00:12:30 evb pldmd[269]: Failed to verify component endpoint ID '9' and version '1.1.0' with transfer result - '1'\n" + END)
    assert "Record ss update_failed" in b and "Failed to verify component" in b and '"stage":"device"' in b
    assert "CancelUpdate" in (box.state / "pldmtool").read_text()          # the device is told to leave update mode


def test_task_watch_catches_an_update_that_ended_without_applying_even_with_no_failure_line(box):
    b = _watch(box, "Oct 22 00:12:30 evb pldmd[269]: Failed to decode cancel update component response for endpoint ID '9'\n" + END)
    assert "Record ss update_failed" in b and "cancel update component" in b
    b = _watch(box, END)
    assert "ended before the device applied the image" in b


def test_task_watch_stays_quiet_after_a_good_update_and_when_a_unit_already_recorded_the_failure(box):
    b = _watch(box, "Oct 22 00:12:29 evb pldmd[269]: Component endpoint ID '9' with '1.1.0' apply complete.\n" + END)
    assert "Record" not in b
    b = _watch(box, "Oct 22 00:12:30 evb pldmd[269]: Failed to verify component\n" + END, marker=True)
    assert "Record" not in b


def test_wait_coordinator_waits_for_a_restarting_coordinator_and_gives_up_after_the_limit(box):
    flag = box.state / "coord_down"
    stub(box.tmp / "bin", "busctl", 'echo "$@" >> "$STATE/busctl"\n[ -f "$STATE/coord_down" ] && { rm -f "$STATE/coord_down"; exit 1; }\ncase "$*" in *Holds*) echo "as 0";; esac\nexit 0\n')
    flag.write_text("")
    probe = box.tmp / "probe.sh"
    probe.write_text(f". {box.tmp / 'lifecycle.sh'}\nwait_coordinator 30 && echo up || echo gave-up\n")
    r = subprocess.run(["sh", str(probe)], env=box.env, capture_output=True, text=True, timeout=30)
    assert r.stdout.strip() == "up"
    stub(box.tmp / "bin", "busctl", 'exit 1\n')
    probe.write_text(f". {box.tmp / 'lifecycle.sh'}\nwait_coordinator 3 && echo up || echo gave-up\n")
    r = subprocess.run(["sh", str(probe)], env=box.env, capture_output=True, text=True, timeout=30)
    assert r.stdout.strip() == "gave-up"


def test_the_rollback_announcement_is_good_for_one_update_only(box):
    run = box.tmp / "run"; run.mkdir(exist_ok=True); (run / "window.lock").mkdir(exist_ok=True); (run / "rollback").write_text(str(int(time.time())))
    box.run("sentinel-update-gate", roll_args(box))
    assert "firmware.rollback" in box.busctl() and (run / "rollback.running").exists() and not (run / "rollback").exists()
    (box.state / "busctl").unlink()
    box.run("sentinel-update-gate", roll_args(box))           # a second update during the rollback gets no pass
    assert "firmware.activate" in box.busctl() and "firmware.rollback" not in box.busctl()


def test_a_stale_window_lock_does_not_switch_later_windows_off(box):
    run = box.tmp / "run"; run.mkdir(exist_ok=True); lock = run / "window.lock"; lock.mkdir(exist_ok=True); (lock / "pid").write_text("999999")     # no such process
    box.run("sentinel-update-window", "failed", "1.1.0", timeout=30)
    assert "removing a stale window lock" in box.log()
    lock2 = run / "window.lock"
    lock2.mkdir(exist_ok=True); (lock2 / "pid").write_text(str(os.getpid()))       # a live owner: this test process
    (box.state / "log").unlink(missing_ok=True)
    box.run("sentinel-update-window", "failed", "1.1.0", timeout=30)
    assert "another window is already running" in box.log()


def test_a_staging_request_that_activated_itself_is_checked_as_an_activation(box):
    st = box.tmp / "store"; st.mkdir(exist_ok=True); (st / "incoming.version").write_text("1.1.0")
    stub(box.tmp / "bin", "systemd-run", 'echo "$@" >> "$STATE/systemd-run"\n')
    stub(box.tmp / "bin", "pldmtool", 'case "$*" in *GetFirmwareParameters*) echo \'"ActiveComponentImageSetVersionString": "1.1.0",\';; esac\nexit 0\n')
    stub(box.tmp / "bin", "busctl", 'echo "$@" >> "$STATE/busctl"\ncase "$*" in *LastAttestation*) echo \'(sssxt) "trusted" "match" "1.1.0" 7 \'$(date +%s);; *Record*) echo "t 1";; esac\nexit 0\n')
    box.run("sentinel-update-attest", "boardName=B,applyTime=OnReset", timeout=60, extra={"ATTEST_WAIT_S": "6"})
    assert "update_staged" not in box.busctl() and "update_activated" in box.busctl()
    assert " active " in (box.state / "systemd-run").read_text()


def test_start_update_waits_for_the_update_interface_after_a_device_reset(box):
    """Found in the P07a regression (E23): right after a device reset the update agent had not published its interface again."""
    bindir = box.tmp / "bin"
    stub(bindir, "sleep", "exit 0\n")                                # do not really wait
    stub(bindir, "busctl", r"""echo "$@" >> "$STATE/busctl"
case "$*" in
  *tree*) echo /xyz/openbmc_project/software/PLDM_Device_1_Component_0;;
  *get-property*) echo 's "1.0.0"';;
  *StartUpdate*) n=$(cat "$STATE/n" 2>/dev/null || echo 0); n=$((n+1)); echo $n > "$STATE/n"
      if [ $n -le 2 ]; then echo "Call failed: Unknown method StartUpdate or interface xyz.openbmc_project.Software.Update." >&2; exit 1; fi
      echo 'o "/xyz/openbmc_project/software/task"';;
esac
""")
    (box.tmp / "pkg.pldm").write_bytes(b"x")
    r = subprocess.run(["sh", "-c", f". {box.tmp}/lifecycle.sh; start_update {box.tmp}/pkg.pldm Immediate; echo RC=$?"], env=box.env, capture_output=True, text=True, timeout=20)
    assert "RC=0" in r.stdout and (box.state / "n").read_text().strip() == "3", r.stdout + r.stderr


def test_start_update_gives_up_on_an_answer_that_is_not_a_missing_interface(box):
    bindir = box.tmp / "bin"
    stub(bindir, "sleep", "exit 0\n")
    stub(bindir, "busctl", r"""echo "$@" >> "$STATE/busctl"
case "$*" in
  *tree*) echo /xyz/openbmc_project/software/PLDM_Device_1_Component_0;;
  *get-property*) echo 's "1.0.0"';;
  *StartUpdate*) n=$(cat "$STATE/n" 2>/dev/null || echo 0); echo $((n+1)) > "$STATE/n"; echo "Call failed: Access denied" >&2; exit 1;;
esac
""")
    (box.tmp / "pkg.pldm").write_bytes(b"x")
    r = subprocess.run(["sh", "-c", f". {box.tmp}/lifecycle.sh; start_update {box.tmp}/pkg.pldm Immediate; echo RC=$?"], env=box.env, capture_output=True, text=True, timeout=20)
    assert "RC=1" in r.stdout and (box.state / "n").read_text().strip() == "1", r.stdout + r.stderr


# --- P09 (finding F4): a staged update's wait for its activation survives a BMC reboot -------------------------------------

def _staged_attest(box):
    store = box.tmp / "store"; store.mkdir(exist_ok=True); (store / "incoming.version").write_text("2.0.0")
    stub(box.tmp / "bin", "systemd-run", 'echo "$@" >> "$STATE/systemd-run"\n')
    stub(box.tmp / "bin", "pldmtool", 'case "$*" in *GetFirmwareParameters*) echo \'"ActiveComponentImageSetVersionString": "1.0.0",\';; esac\nexit 0\n')
    return box.run("sentinel-update-attest", "boardName=B,applyTime=OnReset", timeout=60)


def test_staging_pass_one_leaves_a_marker_and_starts_the_waiter(box):
    r = _staged_attest(box)
    marker = box.tmp / "store" / "pending-activation.json"
    assert marker.exists(), r.stdout + r.stderr
    assert '"version":"2.0.0"' in marker.read_text()
    assert "sentinel-update-window" in (box.state / "systemd-run").read_text() and "waiting" in (box.state / "systemd-run").read_text()


def test_resume_at_boot_starts_the_waiter_again_and_records_it(box):
    _staged_attest(box); (box.state / "systemd-run").unlink()        # the BMC rebooted: the temporary waiter is gone, the marker is not
    (box.state / "busctl").unlink(missing_ok=True)
    r = box.run("sentinel-update-resume", timeout=30)
    assert "waiting" in (box.state / "systemd-run").read_text() and "2.0.0" in (box.state / "systemd-run").read_text(), r.stdout + r.stderr
    assert "update_wait_resumed" in box.busctl()
    assert (box.tmp / "store" / "pending-activation.json").exists()      # the waiter removes it when the wait ends, not the resume unit


def test_resume_ignores_and_removes_a_stale_marker(box):
    _staged_attest(box); (box.state / "systemd-run").unlink()
    (box.tmp / "store" / "incoming.version").write_text("3.0.0")      # a newer package was stored meanwhile
    box.run("sentinel-update-resume", timeout=30)
    assert not (box.state / "systemd-run").exists()
    assert not (box.tmp / "store" / "pending-activation.json").exists()


def test_resume_without_a_marker_does_nothing(box):
    stub(box.tmp / "bin", "systemd-run", 'echo "$@" >> "$STATE/systemd-run"\n')
    box.run("sentinel-update-resume", timeout=30)
    assert not (box.state / "systemd-run").exists()


def test_the_waiter_removes_the_marker_when_a_newer_update_replaces_it(box):
    store = box.tmp / "store"; store.mkdir(exist_ok=True)
    (store / "pending-activation.json").write_text('{"device":"1_9","version":"2.0.0","since":1}\n')
    (store / "incoming.version").write_text("9.9.9")                   # replaced
    stub(box.tmp / "bin", "sleep", "exit 0\n")
    box.run("sentinel-update-window", "waiting", "2.0.0", timeout=30)
    assert not (store / "pending-activation.json").exists()
