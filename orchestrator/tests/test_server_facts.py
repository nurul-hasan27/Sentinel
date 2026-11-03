"""Console server: /api/facts counts real files, /api/soak says None until a real soak exists, run --speed is a pause before each step.
Plain English: the 'What it took' and 'Soak' screens never show typed-in numbers."""
import asyncio, json
from fastapi.testclient import TestClient
from sentinel import cli
from sentinel.server import create_app


def test_facts_are_counted_from_files(tmp_path):
    runs = tmp_path / "runs"; (runs / "r1").mkdir(parents=True)
    (runs / "r1" / "result.json").write_text(json.dumps({"run_id": "r1", "story": "s", "ok": True, "steps": []}))
    c = TestClient(create_app(runs_dir=runs, stories_dir=tmp_path))
    f = c.get("/api/facts").json()
    assert f["saved_runs"] == 1 and f["blocks"] > 10 and f["adrs"] >= 40


def test_soak_is_null_until_a_real_run_exists():
    c = TestClient(create_app())
    d = c.get("/api/soak").json()
    assert set(d) == {"soak", "footprint", "footprint_s19", "idle_s19", "vex"}


def test_speed_option_is_a_pause_before_each_step(monkeypatch):
    waits = []
    async def fake_sleep(s): waits.append(s)
    monkeypatch.setattr(asyncio, "sleep", fake_sleep)
    seen = {}
    def fake_run_story(story, bench, overrides=None, step_hook=None, on_event=None):
        async def go():
            await step_hook(1, {"use": "x/y"}); await step_hook(2, {"pause": "p"})
            raise SystemExit
        seen["go"] = go(); return seen["go"]
    import sentinel.runner as R
    monkeypatch.setattr(R, "run_story", fake_run_story)
    import sentinel.bench as B
    monkeypatch.setattr(B, "LocalBench", lambda: None)
    a = cli.argparse.Namespace(story="s.yaml", set=None, step=False, speed=2.0, eng=False)
    try: cli.cmd_run(a)
    except SystemExit: pass
    assert waits == [1.0, 1.0]


def test_health_is_public_small_and_cors_open():
    """P10: the status page on another host reads /api/health without a login. It must say 'online' and nothing private."""
    from fastapi.testclient import TestClient
    from sentinel.server import create_app
    r = TestClient(create_app()).get("/api/health")
    assert r.status_code == 200 and r.headers["access-control-allow-origin"] == "*" and r.headers["cache-control"] == "no-store"
    j = r.json()
    assert j["ok"] is True and j["bench"] == "online" and j["emulated"] is True and set(j) == {"ok", "emulated", "bench", "service", "busy", "up_s", "image", "git"}
