import json, shutil
from pathlib import Path
from fastapi.testclient import TestClient
from sentinel.server import create_app

FIX = Path(__file__).parent / "fixtures"

def mk(tmp_path):
    runs = tmp_path / "runs"; (runs / "r1").mkdir(parents=True)
    shutil.copy(FIX / "hello-trace.jsonl", runs / "r1" / "trace.jsonl")
    shutil.copy(FIX / "dbus.jsonl", runs / "r1" / "dbus.jsonl")
    (runs / "r1" / "result.json").write_text(json.dumps({"run_id": "r1", "story": "hello-bmc", "ok": True, "steps": []}))
    st = tmp_path / "stories"; st.mkdir()
    return create_app(runs_dir=runs, stories_dir=st), TestClient(create_app(runs_dir=runs, stories_dir=st))

def test_blocks_and_runs(tmp_path):
    _, c = mk(tmp_path)
    assert {b["id"] for b in c.get("/api/blocks").json()} >= {"system/bmc-boot", "observe/redfish-get"}
    assert c.get("/api/runs").json()[0]["run_id"] == "r1"
    assert len(c.get("/api/runs/r1/trace").json()["events"]) == 30

def test_replay_ws_streams_same_events(tmp_path):
    _, c = mk(tmp_path)
    with c.websocket_connect("/ws/replay/r1?delay=0") as ws:
        assert ws.receive_json()["mode"] == "replay"
        evs = []
        while (m := ws.receive_json())["type"] == "event": evs.append(m["event"])
    assert evs == c.get("/api/runs/r1/trace").json()["events"]

def test_validate_rejects_bad_story_and_path_traversal(tmp_path):
    _, c = mk(tmp_path)
    r = c.post("/api/validate", json={"yaml_text": "story: x\ntitle: X\nsteps:\n  - use: nope/x\n"}).json()
    assert r["ok"] is False and "unknown block" in r["error"]
    assert c.get("/api/runs/..%2Fetc/trace").status_code in (400, 404)

def test_raw_source_drawer(tmp_path):
    _, c = mk(tmp_path)
    first = json.loads((FIX / "dbus.jsonl").read_text().splitlines()[0])
    r = c.get("/api/runs/r1/raw/dbus.jsonl", params={"ref": first["ref"]})
    assert r.status_code == 200 and r.json()["ref"] == first["ref"]


def test_dotdot_names_rejected(tmp_path):
    _, c = mk(tmp_path)
    for url in ("/api/stories/..", "/api/runs/../raw/x.jsonl?ref=a", "/api/runs/../trace"):
        assert c.get(url).status_code in (400, 404), url
    assert c.get("/api/stories/..").status_code != 500


def test_step_gate_over_websocket_with_fake_bench(tmp_path):
    """Run a tiny story with step=true: server announces 'waiting', continues only after POST /next."""
    import time
    runs = tmp_path / "runs"; runs.mkdir()
    st = tmp_path / "stories"; st.mkdir()
    (st / "p.yaml").write_text("story: p\ntitle: P\nsteps:\n  - pause: one\n  - pause: two\n")
    with TestClient(create_app(bench_factory=lambda: type("B", (), {})(), runs_dir=runs, stories_dir=st)) as c:   # one event loop for all calls
      r = c.post("/api/run", json={"story": "p.yaml", "step": True}).json()
      with c.websocket_connect(f"/ws/run/{r['run_id']}") as ws:
          assert ws.receive_json()["type"] == "hello"
          m = ws.receive_json(); assert m["type"] == "waiting" and m["step"] == 1
          assert c.post(f"/api/run/{r['run_id']}/next").status_code == 200
          seen = []
          while True:
              m = ws.receive_json(); seen.append(m["type"])
              if m["type"] == "waiting":
                  assert m["step"] == 2; assert c.post(f"/api/run/{r['run_id']}/next").status_code == 200
              if m["type"] == "done": break
          assert "event" in seen
      assert c.post(f"/api/run/{r['run_id']}/next").status_code == 409
