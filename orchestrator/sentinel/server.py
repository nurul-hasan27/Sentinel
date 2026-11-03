"""server.py — FastAPI + WebSocket backend for the web console.
Plain English: lets the browser list blocks and stories, start a live run, watch events
as they happen, and replay any saved run. Binds to localhost only.
See docs/DEMO_SYSTEM.md section 8."""
from __future__ import annotations
import asyncio, json, os, re, time
from datetime import datetime, timezone
from pathlib import Path
import yaml
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from .blocks import ROOT, load_all
from . import story as story_mod
from .replay import load_events

RUNS = Path(os.environ.get("SENTINEL_RUNS", ROOT / "runs"))
STORIES = ROOT / "stories"
SAFE = re.compile(r"^[A-Za-z0-9._-]+$")


class RunRequest(BaseModel):
    story: str
    vars: dict = {}
    step: bool = False


class ValidateRequest(BaseModel):
    yaml_text: str
    vars: dict = {}


class SaveRequest(BaseModel):
    name: str
    yaml_text: str


class LiveRun:
    """Messages (events and 'waiting' notices) are kept so a late WebSocket still sees the whole run."""
    def __init__(self, run_id: str):
        self.run_id, self.messages, self.done, self.error = run_id, [], False, None
        self.queues: list[asyncio.Queue] = []
        self.gate = asyncio.Event(); self.waiting: dict | None = None

    def _send(self, msg: dict):
        self.messages.append(msg)
        for q in self.queues: q.put_nowait(msg)

    def push(self, ev: dict):
        self._send({"type": "event", "event": ev})

    async def step_hook(self, i: int, step: dict):
        """Called by the runner before each step when the run was started with step=true."""
        self.gate.clear()
        self.waiting = {"step": i, "label": step.get("use") or ("pause: " + step.get("pause", "")) if step.get("use") or step.get("pause") else "wait_until"}
        self._send({"type": "waiting", **self.waiting})
        await self.gate.wait()
        self.waiting = None
        self._send({"type": "resumed", "step": i})

    def finish(self, error: str | None = None):
        self.done, self.error = True, error
        for q in self.queues: q.put_nowait(None)


def create_app(bench_factory=None, runs_dir: Path | None = None, stories_dir: Path | None = None) -> FastAPI:
    runs_dir = runs_dir or RUNS; stories_dir = stories_dir or STORIES
    app = FastAPI(title="Sentinel console API")
    live: dict[str, LiveRun] = {}
    state = {"busy": False}

    def safe(name: str) -> str:
        if not SAFE.match(name) or name in (".", "..") or name.startswith(".."): raise HTTPException(400, "bad name")
        return name

    started_at = time.time()

    @app.get("/api/health")
    def health():
        """Public (also without login, see demo_auth): lets the status page on another host tell 'online' from 'sleeping'. Says nothing private:
        no names, no paths, no keys. CORS is open for this one read-only path only."""
        from fastapi.responses import JSONResponse
        body = {"ok": True, "emulated": True, "bench": "online", "service": "sentinel-console", "busy": bool(state["busy"]),
                "up_s": int(time.time() - started_at), "image": os.environ.get("SENTINEL_IMAGE_NAME"), "git": os.environ.get("SENTINEL_GIT_SHA")}
        return JSONResponse(body, headers={"Access-Control-Allow-Origin": "*", "Cache-Control": "no-store"})

    @app.get("/api/blocks")
    def blocks(): return [{**m.data, "params_schema": m.params_schema()} for m in load_all().values()]

    @app.get("/api/nodes")
    def nodes(): return yaml.safe_load((ROOT / "docs/nodes.yaml").read_text())

    @app.get("/api/stories")
    def stories():
        out = []
        for p in sorted(stories_dir.glob("*.yaml")):
            d = yaml.safe_load(p.read_text()) or {}
            out.append({"file": p.name, "story": d.get("story"), "title": d.get("title"), "audience_note": d.get("audience_note"),
                        "vars": d.get("vars", {}), "steps": len(d.get("steps", [])),
                        "uses": [s["use"] for s in d.get("steps", []) if isinstance(s, dict) and "use" in s]})
        return out

    @app.get("/api/stories/{name}")
    def story_text(name: str):
        p = stories_dir / safe(name)
        if not p.exists(): raise HTTPException(404)
        return {"file": name, "yaml_text": p.read_text()}

    @app.post("/api/validate")
    def validate(req: ValidateRequest):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as tf:
            tf.write(req.yaml_text); tmp = Path(tf.name)
        try:
            s = story_mod.load(tmp, req.vars)
            return {"ok": True, "steps": len(s["steps"])}
        except (story_mod.StoryError, ValueError, yaml.YAMLError) as e:
            return {"ok": False, "error": str(e)}
        finally:
            tmp.unlink(missing_ok=True)

    @app.post("/api/stories")
    def save(req: SaveRequest):
        name = safe(req.name if req.name.endswith(".yaml") else req.name + ".yaml")
        r = validate(ValidateRequest(yaml_text=req.yaml_text))
        if not r["ok"]: raise HTTPException(422, r["error"])
        (stories_dir / name).write_text(req.yaml_text)
        return {"saved": name}

    @app.get("/api/runs")
    def runs():
        out = []
        for d in sorted(runs_dir.glob("*/result.json"), reverse=True):
            r = json.loads(d.read_text())
            out.append({"run_id": r["run_id"], "story": r["story"], "ok": r["ok"], "date": datetime.fromtimestamp(d.stat().st_mtime, timezone.utc).isoformat()})
        return out

    @app.get("/api/facts")
    def facts():
        """Counts of what exists right now, read from the files (What it took screen). Nothing typed in by hand."""
        adr = ROOT / "docs" / "adr"
        evid = ROOT / "evidence"
        return {"blocks": len(load_all()), "stories": len(list(stories_dir.glob("*.yaml"))), "saved_runs": len(list(runs_dir.glob("*/result.json"))),
                "adrs": len([f for f in adr.glob("0*.md")]) if adr.exists() else 0,
                "evidence_bundles": len(list(evid.glob("**/result.json"))) if evid.exists() else 0,
                "phases_closed": len(list((ROOT / "docs" / "phases").glob("*/REPORT.md"))) if (ROOT / "docs" / "phases").exists() else 0}

    @app.get("/api/soak")
    def soak():
        """The soak and footprint summaries once they exist (evidence/P09/soak/summary.json, footprint.json); otherwise says so. Never invented."""
        out = {}
        for k, f in (("soak", "soak/summary.json"), ("footprint", "footprint/footprint.json"), ("footprint_s19", "footprint/footprint-s19.json"), ("vex", "vex/summary.json")):
            p = ROOT / "evidence" / "P09" / f
            out[k] = json.loads(p.read_text()) if p.exists() else None
        # idle RAM and CPU of the s19 images, computed from the saved raw files by bench/idle-summary.py
        ip = ROOT / "evidence" / "P09" / "footprint" / "idle-s19" / "summary.json"
        out["idle_s19"] = json.loads(ip.read_text()) if ip.exists() else None
        return out

    @app.get("/api/proof")
    def proof():
        """Saved hardware-kit results (P09 Stage C dry run and refusal) and the CVE triage rows, read from evidence/P09. Never invented."""
        import csv
        base = ROOT / "evidence" / "P09"
        out: dict = {"hwkit": {}, "vex_rows": None}
        # "hwkit-dryrun" is the full dry run with the power model and the DMTF validator (review fix 3);
        # "hwkit-dryrun-earlier" is the first dry run (validator skipped, power-diff not available)
        for name, rel in (("hwkit-dryrun", "deviations/track-C/37/hwkit-full-dryrun"), ("hwkit-dryrun-earlier", "hwkit-dryrun"), ("hwkit-refusal", "hwkit-refusal")):
            d = base / rel
            if (d / "result.json").exists():
                out["hwkit"][name] = {"result": json.loads((d / "result.json").read_text()),
                                      "steps": {f.stem: json.loads(f.read_text()) for f in sorted(d.glob("step-*.json"))}}
        t = base / "vex" / "triage.csv"
        if t.exists():
            out["vex_rows"] = list(csv.DictReader(t.read_text().splitlines()))
        return out

    @app.get("/api/runs/{run_id}/trace")
    def trace(run_id: str):
        p = runs_dir / safe(run_id)
        if not (p / "trace.jsonl").exists(): raise HTTPException(404)
        return {"run_id": run_id, "mode": "replay", "events": list(load_events(p))}

    def _ledger_view(run_id: str):
        """Evidence ledger copied into a run: the chain, plus an independent verification of it (fixture-free: real files only)."""
        from . import ledger_verify as LV
        p = runs_dir / safe(run_id)
        if not (p / "ledger.jsonl").exists() or not (p / "ledger.pub").exists(): raise HTTPException(404)
        lines = [l for l in (p / "ledger.jsonl").read_text().splitlines() if l.strip()]
        w = p / "ledger.witness.json"
        pub = (p / "ledger.pub").read_text().strip()
        if not re.fullmatch(r"[0-9a-fA-F]{64}", pub):
            # some P07a bundles saved a broken public key (e.g. "a"): say so instead of failing with a 500
            raise HTTPException(422, f"this run's saved ledger.pub is not a valid Ed25519 public key ({len(pub)} characters), so its ledger cannot be checked")
        r = LV.verify(lines, pub, json.loads(w.read_text()) if w.exists() else None)
        entries = []
        for l in lines:
            try: e = json.loads(l)
            except ValueError: e = {"index": None, "type": "unreadable", "hash": "", "body": {}}
            entries.append({"index": e.get("index"), "type": e.get("type"), "ts": e.get("ts"), "hash": str(e.get("hash", ""))[:16], "prev": str(e.get("prev_hash", ""))[:16], "body": e.get("body", {})})
        import hashlib
        return {"ok": r.ok, "summary": r.summary(), "first_bad_index": r.first_bad_index, "reason": r.reason, "entries": entries,
                "file_sha256": hashlib.sha256((p / "ledger.jsonl").read_bytes()).hexdigest(), "witness_used": w.exists()}

    @app.get("/api/runs/{run_id}/thermal")
    def thermal(run_id: str):
        """The model rack's temperature curve kept with a run (P07a H1); 404 if the run has none."""
        f = runs_dir / safe(run_id) / "thermal.json"
        if not f.exists(): raise HTTPException(404)
        return json.loads(f.read_text())

    @app.get("/api/runs/{run_id}/power")
    def power(run_id: str):
        """The model rack's power curve kept with a run (P08 F6); 404 if the run has none."""
        f = runs_dir / safe(run_id) / "power.json"
        if not f.exists(): raise HTTPException(404)
        return json.loads(f.read_text())

    @app.get("/api/runs/{run_id}/ledger")
    def ledger(run_id: str): return _ledger_view(run_id)

    @app.post("/api/runs/{run_id}/ledger/verify")
    def ledger_verify(run_id: str):
        """Re-runs the independent verifier on the stored ledger right now (the Verify button)."""
        out = _ledger_view(run_id)
        out["checked_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        return out

    @app.get("/api/runs/{run_id}/raw/{name}")
    def raw(run_id: str, name: str, ref: str):
        """Source drawer: the raw probe record a hop came from."""
        f = runs_dir / safe(run_id) / safe(name)
        if not f.exists(): raise HTTPException(404)
        for line in f.read_text().splitlines():
            rec = json.loads(line)
            if rec.get("ref") == ref: return rec
        raise HTTPException(404, "ref not found")

    @app.post("/api/run")
    async def start(req: RunRequest):
        if state["busy"]: raise HTTPException(409, "a run is already in progress")
        from .runner import run_story
        from .bench import LocalBench
        run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + safe(req.story).replace(".yaml", "")
        lr = live[run_id] = LiveRun(run_id); state["busy"] = True

        async def go():
            try:
                bench = bench_factory() if bench_factory else LocalBench()
                await run_story(stories_dir / req.story, bench, overrides=req.vars, runs_dir=runs_dir, run_id=run_id, on_event=lr.push,
                                step_hook=lr.step_hook if req.step else None)
                lr.finish()
            except Exception as e:
                lr.finish(f"{type(e).__name__}: {e}")
            finally:
                state["busy"] = False
        asyncio.create_task(go())
        return {"run_id": run_id, "mode": "live", "step": req.step}

    @app.post("/api/run/{run_id}/next")
    def next_step(run_id: str):
        lr = live.get(safe(run_id))
        if lr is None or lr.waiting is None:
            raise HTTPException(409, "run is not waiting for the next step")
        lr.gate.set()
        return {"ok": True}

    @app.websocket("/ws/run/{run_id}")
    async def ws_live(ws: WebSocket, run_id: str):
        await ws.accept()
        lr = live.get(run_id)
        if lr is None:
            await ws.send_json({"type": "error", "message": "unknown live run"}); await ws.close(); return
        q: asyncio.Queue = asyncio.Queue()
        for m in list(lr.messages): q.put_nowait(m)
        if lr.done: q.put_nowait(None)
        else: lr.queues.append(q)
        try:
            await ws.send_json({"type": "hello", "mode": "live", "run_id": run_id})
            while (m := await q.get()) is not None:
                await ws.send_json(m)
            await ws.send_json({"type": "done", "error": lr.error})
        except WebSocketDisconnect:
            pass

    @app.websocket("/ws/replay/{run_id}")
    async def ws_replay(ws: WebSocket, run_id: str, delay: float = 0.05):
        await ws.accept()
        p = runs_dir / safe(run_id)
        if not (p / "trace.jsonl").exists():
            await ws.send_json({"type": "error", "message": "unknown run"}); await ws.close(); return
        try:
            await ws.send_json({"type": "hello", "mode": "replay", "run_id": run_id})
            for ev in load_events(p):
                await ws.send_json({"type": "event", "event": ev}); await asyncio.sleep(delay)
            await ws.send_json({"type": "done", "error": None})
        except WebSocketDisconnect:
            pass

    dist = ROOT / "console" / "dist"
    if dist.exists():
        app.mount("/", StaticFiles(directory=dist, html=True), name="console")
    return app


def create_demo_app():
    """The same app behind a login (SENTINEL_DEMO_USERS names the users file); used by `sentinel serve` for the hosted demo."""
    from .demo_auth import DemoAuth, load_users
    users_file = os.environ.get("SENTINEL_DEMO_USERS")
    inner = create_app()
    if not users_file: return inner
    return DemoAuth(inner, load_users(Path(users_file)))


app = create_app()
