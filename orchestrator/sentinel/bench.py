"""bench.py — the local emulated bench (QEMU on this Mac) as seen by blocks.
Plain English: starts/stops the emulated BMC, opens the watchers (probes) and gives blocks
a way to ask the BMC questions. Every probe record is saved raw in the run bundle and,
when a mapping rule matches, also becomes a trace event.
See docs/phases/P01-demo-spine/PLAN.md section 4."""
from __future__ import annotations
import asyncio, hashlib, json, subprocess
from pathlib import Path
import asyncssh, yaml
from .blocks import ROOT
from .normalizer import Normalizer
from .probes import QmpProbe, RedfishProbe, RedfishSseProbe, SerialProbe, dbus_probe, journal_probe

RUN = Path("/tmp/sentinel")
RAW_FILES = {"emulator": "serial.jsonl", "journal": "journal.jsonl", "dbus": "dbus.jsonl",
             "redfish": "redfish.jsonl", "qmp": "qmp.jsonl"}


class LocalBench:
    def __init__(self, creds: dict | None = None):
        self.c = creds or yaml.safe_load((ROOT / "bench/dev-credentials.yaml").read_text())
        self.norm = Normalizer()
        self.em = None; self.run_dir: Path | None = None
        self.conn = None; self.probes = []; self.redfish: RedfishProbe | None = None
        self._raw = {}; self._ids = {}

    # --- lifecycle -------------------------------------------------------
    async def attach(self, em, run_dir: Path):
        self.em, self.run_dir = em, run_dir

    async def detach(self):
        for p in self.probes:
            try: await p.stop()
            except Exception: pass
        self.probes = []
        if self.redfish: await self.redfish.close(); self.redfish = None
        if self.conn: self.conn.close(); self.conn = None
        for f in self._raw.values(): f.close()
        self._raw = {}

    def sink(self, rec: dict):
        """Every raw record is kept; mapped ones also become trace events."""
        name = RAW_FILES[rec["probe"]]
        if name not in self._raw: self._raw[name] = (self.run_dir / name).open("w")
        self._raw[name].write(json.dumps(rec, default=str) + "\n"); self._raw[name].flush()
        ev = self.norm.to_event(rec)
        if ev: self.em.emit(**ev)

    def _sh(self, *args: str) -> str:
        return subprocess.run([str(ROOT / "bench/qemu-local.sh"), *args], capture_output=True, text=True).stdout.strip()

    # --- bench control -----------------------------------------------------
    async def start_qemu(self, xip: str = "off") -> None:
        for p in (SerialProbe(RUN / "serial.log"),):
            self.probes.append(p)
        # the serial log is recreated by qemu-local.sh up; watcher polls until it exists
        await self.probes[-1].start(self.sink)
        self._sh_env(xip)
        deadline = asyncio.get_running_loop().time() + 20
        while not (RUN / "qmp.sock").exists() and asyncio.get_running_loop().time() < deadline:
            await asyncio.sleep(0.2)
        q = QmpProbe(str(RUN / "qmp.sock")); await q.start(self.sink); self.probes.append(q)

    def _sh_env(self, xip: str):
        import os
        r = subprocess.run([str(ROOT / "bench/qemu-local.sh"), "up"], capture_output=True, text=True, env={**os.environ, "XIP": xip})
        if r.returncode != 0: raise RuntimeError(f"qemu-local.sh up failed: {r.stderr or r.stdout}")

    async def wait_redfish(self, timeout_s: int = 300) -> int:
        base = f"https://127.0.0.1:{self.c['https_port']}"
        self.redfish = RedfishProbe(base, self.c["bmc_user"], self.c["bmc_password"])
        deadline = asyncio.get_running_loop().time() + timeout_s
        t0 = asyncio.get_running_loop().time()
        while asyncio.get_running_loop().time() < deadline:
            try:
                r = await self.redfish.client.get("/redfish/v1")
                if r.status_code == 200:
                    self.redfish.sink = self.sink
                    sse = RedfishSseProbe(base, self.c["bmc_user"], self.c["bmc_password"]); await sse.start(self.sink); self.probes.append(sse)
                    return int(asyncio.get_running_loop().time() - t0)
            except Exception:
                pass
            await asyncio.sleep(2)
        raise TimeoutError(f"Redfish not up after {timeout_s}s")

    async def open_ssh_probes(self):
        deadline = asyncio.get_running_loop().time() + 120
        while True:
            try:
                self.conn = await asyncssh.connect("127.0.0.1", self.c["ssh_port"], username=self.c["bmc_user"],
                                                   password=self.c["bmc_password"], known_hosts=None)
                break
            except Exception:
                if asyncio.get_running_loop().time() > deadline: raise
                await asyncio.sleep(3)
        import time
        t0 = time.time(); code, out = await self.ssh("date +%s"); t1 = time.time()
        if code == 0 and out.strip().isdigit(): self.clock_offset_s = int(out.strip()) - round((t0 + t1) / 2)
        for p in (journal_probe(self.conn), dbus_probe(self.conn)):
            await p.start(self.sink); self.probes.append(p)

    async def ssh(self, cmd: str) -> tuple[int, str]:
        r = await self.conn.run(cmd, check=False)
        return r.exit_status, (r.stdout or r.stderr or "")

    async def read_metric(self, metric: str) -> float:
        path = f"/xyz/openbmc_project/metric/bmc/{metric}"
        code, out = await self.ssh(f"busctl --json=short get-property xyz.openbmc_project.HealthMon {path} xyz.openbmc_project.Metric.Value Value")
        if code != 0: raise RuntimeError(f"busctl failed: {out.strip()}")
        val = json.loads(out)["data"]
        self._dbus_n = getattr(self, "_dbus_n", 0) + 1
        self.sink({"probe": "dbus", "ref": f"dbus:get:{self._dbus_n}", "text": f"GET Metric {metric} = {val}", "raw": {"path": path, "value": val}})
        return val

    async def reboot(self, mode: str, timeout_s: int = 300):
        loop = asyncio.get_running_loop()
        for p in [p for p in self.probes if p.name in ("journal", "dbus")]:
            await p.stop(); self.probes.remove(p)
        if self.conn is not None and mode == "graceful":
            try: await self.conn.run("systemctl reboot", check=False, timeout=5)
            except Exception: pass
        elif mode == "hard":
            q = next(p for p in self.probes if p.name == "qmp")
            await q.client.execute("system_reset")
        if self.conn: self.conn.close(); self.conn = None
        deadline = loop.time() + timeout_s
        went_down = False
        while loop.time() < deadline:
            try:
                r = await self.redfish.client.get("/redfish/v1", timeout=3)
                up = r.status_code == 200
            except Exception:
                up = False
            if not up: went_down = True
            elif went_down: break
            await asyncio.sleep(2)
        else:
            raise TimeoutError("BMC did not come back")
        await self.open_ssh_probes()

    async def submit_test_event(self) -> dict:
        """POST the standard Redfish SubmitTestEvent (a clearly labelled TEST event, not a fault)."""
        r = await self.redfish.client.post("/redfish/v1/EventService/Actions/EventService.SubmitTestEvent",
                                           json={"MessageId": "Base.1.19.Success", "Message": "sentinel TEST event (not a fault)", "MessageArgs": [], "Severity": "OK"})
        self.sink({"probe": "redfish", "ref": f"redfish.jsonl:post:{self.redfish.n}", "text": f"POST SubmitTestEvent -> {r.status_code}",
                   "raw": {"status": r.status_code, "body": r.text[:300]}})
        return {"status": r.status_code}

    async def stop_qemu(self):
        self._sh("down")

    # --- facts for env.json --------------------------------------------------
    def env(self) -> dict:
        img = ROOT / "bench/.cache/evb-ast2600.static.mtd"
        try: qv = subprocess.run(["qemu-system-arm", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
        except Exception: qv = "unknown"
        return {"image": img.name, "image_sha256": hashlib.sha256(img.read_bytes()).hexdigest() if img.exists() else None,
                "qemu": qv, "bench": "local (QEMU -M ast2600-evb, TCG)", "clock_offset_s": getattr(self, "clock_offset_s", None)}
