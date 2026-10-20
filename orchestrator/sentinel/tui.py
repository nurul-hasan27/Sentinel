"""tui.py — Textual terminal UI: steps (left), live event log (middle), hop detail (right).
Plain English: the terminal version of the demo. Works live and for replay.
Keys: space pause · n next step · e engineering lines · b bundle path · q quit.
See docs/DEMO_SYSTEM.md section 7."""
from __future__ import annotations
import asyncio
from pathlib import Path
from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Horizontal
from textual.widgets import Footer, Header, RichLog, Static

PLANE_COLOUR = {"core": "cyan", "signal": "green", "trust": "magenta", "shield": "red", "lifecycle": "yellow",
                "facility": "blue", "scale": "bright_blue", "system": "white", "observe": "bright_cyan"}


class SentinelApp(App):
    CSS = """
    #steps {width: 34; border: round $primary; padding: 0 1;}
    #log {width: 1fr; border: round $primary;}
    #detail {width: 46; border: round $primary; padding: 0 1;}
    #banner {height: 1; background: $warning; color: black; text-align: center;}
    """
    BINDINGS = [("space", "toggle_pause", "Pause"), ("n", "next_step", "Next step"),
                ("e", "toggle_eng", "Engineering"), ("b", "bundle", "Bundle path"), ("q", "quit", "Quit")]

    def __init__(self, mode: str, feeder, bundle: str = "", step_mode: bool = False):
        super().__init__()
        self.mode, self.feeder, self.bundle, self.step_mode = mode, feeder, bundle, step_mode
        self.paused = False; self.eng = False
        self.steps: dict[int, dict] = {}
        self._go = asyncio.Event(); self._go.set()
        self._step_gate = asyncio.Event()
        self.events: list[dict] = []

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(f"{self.mode.upper()} · emulated, not real hardware", id="banner")
        with Horizontal():
            yield Static("Steps", id="steps")
            yield RichLog(id="log", wrap=True)
            yield Static("Select an event: details appear here", id="detail")
        yield Footer()

    async def on_mount(self):
        self.title = "Sentinel"; self.sub_title = f"{self.mode}"
        self.run_worker(self._feed(), exclusive=True)

    async def _feed(self):
        await self.feeder(self)

    # called by feeders
    async def push(self, ev: dict):
        await self._go.wait()
        self.events.append(ev)
        ref = ev["source"]["ref"]
        if ev["source"]["probe"] == "orchestrator" and ref.startswith("step:"):
            n = int(ref.split(":")[1])
            if ev["kind"] == "send": self.steps[n] = {"title": ev["title_plain"], "state": "running"}
            elif ev["kind"] in ("result", "error"): self.steps.setdefault(n, {"title": ev["title_plain"]})["state"] = "pass" if ev["status"] == "ok" else "fail"
        self._render_event(ev)

    def _render_event(self, ev):
        colour = PLANE_COLOUR.get(ev["plane"], "white")
        mark = {"ok": ("✓", "green"), "fail": ("✗", "red"), "skipped": ("–", "grey50")}[ev["status"]]
        log = self.query_one("#log", RichLog)
        log.write(Text.assemble((f"{ev['t_ms']:>6} ms ", colour), (mark[0] + " ", mark[1]), (ev["title_plain"], "bold"),
                                f" — {ev['result']} ", (f"(via {ev['source']['probe']})", "dim")))
        if ev.get("plain"): log.write(Text("          " + ev["plain"], style="italic"))
        if self.eng and ev.get("detail_eng"): log.write(Text("          " + ev["detail_eng"], style="dim"))
        icon = {"running": "…", "pass": "✓", "fail": "✗"}
        self.query_one("#steps", Static).update(Text("Steps\n" + "\n".join(f"{icon[s['state']]} {n}. {s['title'][:26]}" for n, s in sorted(self.steps.items()))))
        d = [Text(ev["title_plain"], style="bold"), Text(f"{ev['from']} → {ev['to']}"), Text(f"kind: {ev['kind']} · {ev['status']}"),
             Text(f"result: {ev['result'][:120]}"), Text(f"source: {ev['source']['probe']} @ {ev['source']['ref'][:60]}")]
        if ev.get("detail_eng"): d.append(Text(f"eng: {ev['detail_eng'][:200]}"))
        if ev.get("analogy"): d.append(Text(f"like: {ev['analogy']}"))
        if ev.get("fields"):
            d.append(Text("decoded fields (byte range):", style="bold"))
            for f in ev["fields"][:14]:
                br = f["byte_range"]; d.append(Text(f"  {f['name']} = {f['value']}  [{br[0]}-{br[1]}]" if br else f"  {f['name']} = {f['value']}"))
        self.query_one("#detail", Static).update(Text("\n").join(d))

    async def step_gate(self, i: int, step: dict):
        """Called by the runner before each step when --step is on."""
        if not self.step_mode: return
        self._step_gate.clear()
        self.query_one("#log", RichLog).write(Text(f"— press n for step {i} ({step.get('use') or 'pause'}) —", style="bold yellow"))
        await self._step_gate.wait()

    def action_toggle_pause(self):
        self.paused = not self.paused
        (self._go.clear if self.paused else self._go.set)()
        self.sub_title = f"{self.mode} {'(paused)' if self.paused else ''}"

    def action_next_step(self): self._step_gate.set()
    def action_toggle_eng(self): self.eng = not self.eng
    def action_bundle(self): self.query_one("#log", RichLog).write(Text(f"bundle: {self.bundle}"))


def replay_feeder(run: str, delay_s: float = 0.0):
    from .replay import load_events
    async def feed(app: SentinelApp):
        for ev in load_events(run):
            await app.push(ev)
            if delay_s: await asyncio.sleep(delay_s)
    return feed


def live_feeder(story: str, sets: dict | None):
    from .bench import LocalBench
    from .runner import run_story
    async def feed(app: SentinelApp):
        loop = asyncio.get_running_loop()
        def on_event(ev): loop.create_task(app.push(ev))
        rd = await run_story(story, LocalBench(), overrides=sets, step_hook=app.step_gate, on_event=on_event)
        app.bundle = str(rd)
    return feed
