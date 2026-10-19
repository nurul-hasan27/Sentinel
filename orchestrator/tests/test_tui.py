from pathlib import Path
from sentinel.tui import SentinelApp, replay_feeder

FIX = Path(__file__).parent / "fixtures" / "hello-trace.jsonl"

async def test_tui_replays_real_trace():
    app = SentinelApp("replay", replay_feeder(str(FIX)), str(FIX))
    async with app.run_test(size=(160, 40)) as pilot:
        for _ in range(50):
            await pilot.pause(0.1)
            if len(app.events) >= 30: break
        assert len(app.events) == 30
        assert app.steps and all(s["state"] == "pass" for s in app.steps.values())
        await pilot.press("e", "space")
        assert app.eng is True and app.paused is True
