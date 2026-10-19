import copy, pytest

GOOD = {
    "schema": "sentinel.trace/v1", "scenario_id": "hello-bmc", "run_id": "r1", "seq": 0, "t_ms": 0,
    "ts": "2026-10-20T10:00:00Z", "plane": "system", "block_id": "system/bmc-boot",
    "from": "operator", "to": "qemu-host", "kind": "send", "title_plain": "Start the BMC",
    "result": "started", "status": "ok", "source": {"probe": "orchestrator", "ref": "step:1"},
}

@pytest.fixture
def good_event():
    return copy.deepcopy(GOOD)
