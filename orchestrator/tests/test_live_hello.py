import json, os, pytest
from pathlib import Path
from sentinel.bench import LocalBench
from sentinel.runner import run_story
from sentinel.trace import validate_run

pytestmark = pytest.mark.skipif(os.environ.get("SENTINEL_LIVE") != "1", reason="live bench test (SENTINEL_LIVE=1)")
ROOT = Path(__file__).resolve().parents[2]

async def test_hello_bmc_live(tmp_path):
    rd = await run_story(ROOT / "stories/hello-bmc.yaml", LocalBench(), runs_dir=tmp_path)
    res = json.loads((rd / "result.json").read_text())
    assert res["ok"]
    assert validate_run(rd / "trace.jsonl") == []
    evs = [json.loads(l) for l in (rd / "trace.jsonl").read_text().splitlines()]
    assert all(e["source"]["probe"] for e in evs)
    assert {"emulator", "redfish", "dbus"} <= {e["source"]["probe"] for e in evs}
