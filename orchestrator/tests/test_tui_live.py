"""The terminal UI driven through a real live run (needs the emulated bench: SENTINEL_LIVE=1).
Steps through story E05 with the 'n' key exactly as a presenter would, then checks the screen model and the bundle."""
import asyncio, json, os
from pathlib import Path
import pytest
from sentinel.tui import SentinelApp, live_feeder
from sentinel.trace import validate_run

pytestmark = pytest.mark.skipif(os.environ.get("SENTINEL_LIVE") != "1", reason="live bench test (SENTINEL_LIVE=1)")
ROOT = Path(__file__).resolve().parents[2]


async def test_tui_steps_through_a_live_story():
    app = SentinelApp("live", live_feeder(str(ROOT / "stories/e05-fatal-drain.yaml"), None), "", step_mode=True)
    async with app.run_test(size=(180, 50)) as pilot:
        for _ in range(900):                     # up to ~3 minutes
            await pilot.pause(0.2)
            if not app._step_gate.is_set():      # the runner waits for the presenter
                await pilot.press("n")
            if app.bundle and app.steps and all(s["state"] in ("pass", "fail") for s in app.steps.values()) and len(app.steps) >= 8:
                break
        await pilot.press("e")                   # engineering lines on
        out = os.environ.get("SENTINEL_TUI_SVG")
        if out: Path(out).write_text(app.export_screenshot(title="Sentinel · live run of E05 (emulated)"))
        assert app.bundle, "the run did not finish"
        assert all(s["state"] == "pass" for s in app.steps.values()), app.steps
        assert all(e["source"]["probe"] for e in app.events)
        assert {"wire", "dbus", "journal", "ssh"} <= {e["source"]["probe"] for e in app.events}
    assert validate_run(Path(app.bundle) / "trace.jsonl") == []
    assert json.loads((Path(app.bundle) / "result.json").read_text())["ok"]
