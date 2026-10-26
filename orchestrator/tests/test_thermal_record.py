"""thermal_record: the model rack's curve is kept with a run and served by the console's server. A MODEL; the file says so."""
import json, sys
from pathlib import Path
from types import SimpleNamespace
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "emulators"))
from thermal.plant import ThermalPlant
from thermal.host import HostEmu
from sentinel.thermal_record import write_thermal


def fake_service():
    plant = ThermalPlant(on_bmc_loss="stop"); host = HostEmu(plant)
    for _ in range(40): plant.step(0.5)
    return SimpleNamespace(plant=plant, hostemu=host, state=lambda: {"plant": plant.snapshot(), "host": host.snapshot()})


def test_curve_marks_and_label_are_written(tmp_path):
    svc = fake_service()
    write_thermal(tmp_path, svc, {"restart_s": 5.0, "back_s": 15.0})
    d = json.loads((tmp_path / "thermal.json").read_text())
    assert d["model"] is True and "not real hardware" in d["label"] and d["limit_c"] == 70.0
    assert len(d["samples"]) == 40 and d["samples"][0][0] < d["samples"][-1][0]
    assert d["marks"] == {"restart_s": 5.0, "back_s": 15.0} and d["host_tripped"] is False


def test_a_broken_service_never_breaks_a_run(tmp_path):
    write_thermal(tmp_path, object(), {})
    assert not (tmp_path / "thermal.json").exists()


def test_server_serves_the_curve_and_404s_without_it(tmp_path):
    from fastapi.testclient import TestClient
    from sentinel.server import create_app
    run = tmp_path / "20261026T000000-x"; run.mkdir()
    (run / "result.json").write_text(json.dumps({"run_id": run.name, "story": "x", "ok": True}))
    (run / "trace.jsonl").write_text("")
    write_thermal(run, fake_service(), {"restart_s": 1.0})
    c = TestClient(create_app(runs_dir=tmp_path))
    assert c.get(f"/api/runs/{run.name}/thermal").json()["model"] is True
    other = tmp_path / "20261026T000001-y"; other.mkdir(); (other / "result.json").write_text(json.dumps({"run_id": other.name, "story": "y", "ok": True})); (other / "trace.jsonl").write_text("")
    assert c.get(f"/api/runs/{other.name}/thermal").status_code == 404
