"""satellite.py — a second (third, ...) emulated BMC next to the main one (P08).
Plain English: the bench so far ran exactly one emulated BMC. A Satellite is one more, with its own ports, run folder and image, that stories can start, ask things, pause, kill and
stop. It is a lighter thing than the main bench (no accelerator, no probes of its own): it reaches the BMC over Redfish and SSH and tells the main bench's trace what happened.
Instance numbers: 0 is the main BMC (ports 2222 and 2443); instance n uses ports 2222+10n and 2443+10n and the folder /tmp/sentinel-<n>. Emulated, not real hardware.
Docs: docs/phases/P08-scale-and-power/PLAN.md, blocks/scale/satellite/README.md."""
from __future__ import annotations
import asyncio, json, os, subprocess, time
from pathlib import Path

import asyncssh, httpx

ROOT = Path(__file__).resolve().parents[2]


def ports_for(n: int) -> dict:
    """The host ports and run folder of instance n (instance 0 is what every older story uses)."""
    if n < 0 or n > 9: raise ValueError("instance must be 0..9")
    return {"ssh": 2222 + 10 * n, "https": 2443 + 10 * n, "peer": 8100 + n, "run": Path("/tmp/sentinel") if n == 0 else Path(f"/tmp/sentinel-{n}")}


class Satellite:
    def __init__(self, n: int, creds: dict, bench=None, image: str = "current"):
        if n == 0: raise ValueError("instance 0 is the main bench; a Satellite is instance 1 or more")
        self.n, self.c, self.bench, self.image = n, creds, bench, image
        self.p = ports_for(n)
        self.conn = None
        self.client: httpx.AsyncClient | None = None
        self.started_at: float | None = None
        self.state = "stopped"                    # stopped | running | paused | killed
        self.stopped_at: float | None = None      # monotonic time of the last pause or kill (the failover check measures from it)

    # --- trace ---------------------------------------------------------------------------------------------------------
    def emit(self, title: str, result: str, *, plain: str = "", status: str = "ok", kind: str = "process", block: str = "scale/satellite", to: str = "operator", eng: str = ""):
        if self.bench is None: return
        self.bench.ssh_event(f"satellite{self.n}:{title[:30]}", title, result, plain=plain, eng=eng, status=status, kind=kind, frm=f"bmc{self.n}", to=to, plane="scale", block=block, probe="ssh")

    # --- control -------------------------------------------------------------------------------------------------------
    def _env(self, extra: dict | None = None) -> dict:
        from .bench import image_file
        img = image_file(self.image)
        return {**os.environ, "INSTANCE": str(self.n), "XIP": "off", "LANES": "0", **({"IMG": str(ROOT / "bench/.cache" / img)} if img else {}), **(extra or {})}

    def start(self):
        r = subprocess.run([str(ROOT / "bench/qemu-local.sh"), "up"], capture_output=True, text=True, env=self._env())
        if r.returncode != 0: raise RuntimeError(f"BMC {self.n}: qemu-local.sh up failed: {r.stderr or r.stdout}")
        self.started_at = time.monotonic(); self.state = "running"
        self.emit(f"Emulated BMC {self.n} switched on", f"ports ssh {self.p['ssh']}, https {self.p['https']}", plain="Another emulated BMC was started next to the first one, on its own ports.")

    async def wait_redfish(self, timeout_s: int = 420) -> int:
        self.client = self.client or httpx.AsyncClient(base_url=f"https://127.0.0.1:{self.p['https']}", auth=(self.c["bmc_user"], self.c["bmc_password"]), verify=False, timeout=20)   # generous: several emulated BMCs share the CPU
        t0 = time.monotonic()
        while time.monotonic() - t0 < timeout_s:
            try:
                r = await self.client.get("/redfish/v1")
                if r.status_code == 200:
                    s = int(time.monotonic() - t0)
                    self.emit(f"BMC {self.n} answers on Redfish", f"{s} s after the wait began", plain="The second BMC's web interface is up.")
                    return s
            except Exception:
                pass
            await asyncio.sleep(2)
        raise TimeoutError(f"BMC {self.n}: Redfish not up after {timeout_s}s")

    async def open_ssh(self, timeout_s: int = 180):
        deadline = time.monotonic() + timeout_s
        while True:
            try:
                self.conn = await asyncssh.connect("127.0.0.1", self.p["ssh"], username=self.c["bmc_user"], password=self.c["bmc_password"], known_hosts=None)
                break
            except Exception:
                if time.monotonic() > deadline: raise
                await asyncio.sleep(3)
        # same reason as the main bench: the emulated BMC has no real-time clock, so it is set from this machine's
        await self.ssh(f"date -u -s @{int(time.time())} >/dev/null 2>&1")

    async def ssh(self, cmd: str) -> tuple[int, str]:
        r = await self.conn.run(cmd, check=False)
        return r.exit_status, (r.stdout or r.stderr or "")

    async def get(self, path: str) -> httpx.Response:
        return await self.client.get(path)

    async def _qmp(self, command: str) -> dict:
        reader, writer = await asyncio.open_unix_connection(str(self.p["run"] / "qmp.sock"))
        await reader.readline()                                                    # greeting
        writer.write(b'{"execute":"qmp_capabilities"}\n'); await writer.drain(); await reader.readline()
        writer.write(json.dumps({"execute": command}).encode() + b"\n"); await writer.drain()
        out = await reader.readline(); writer.close()
        return json.loads(out)

    async def pause(self):
        """The BMC stops running (QEMU `stop`): it answers nothing, but its state is kept and `resume` continues it."""
        await self._qmp("stop"); self.state = "paused"; self.stopped_at = time.monotonic()
        self.emit(f"BMC {self.n} paused", "answers nothing", plain="The emulated BMC is frozen, as if it had hung.", status="fail", block="fault/kill-bmc")

    async def resume(self):
        await self._qmp("cont"); self.state = "running"
        self.emit(f"BMC {self.n} continues", "running again", plain="The frozen BMC runs again, with everything it knew before.", block="fault/kill-bmc")

    def kill(self):
        """The BMC's process is ended: everything it held in memory is gone (this emulator keeps no flash state between runs)."""
        pidf = self.p["run"] / "qemu.pid"
        if pidf.exists():
            try:
                pid = int(pidf.read_text()); os.kill(pid, 9)
                for _ in range(100):                      # wait until the process is really gone: "qemu-local.sh up" refuses to start while the old pid still answers
                    try: os.kill(pid, 0)
                    except ProcessLookupError: break
                    time.sleep(0.1)
                pidf.unlink(missing_ok=True)
            except Exception: pass
        self.state = "killed"; self.stopped_at = time.monotonic()
        self.emit(f"BMC {self.n} killed", "process ended", plain="The emulated BMC's process was ended: it is gone.", status="fail", block="fault/kill-bmc")

    async def close_connections(self):
        if self.conn:
            try: self.conn.close()
            except Exception: pass
            self.conn = None
        if self.client:
            try: await self.client.aclose()
            except Exception: pass
            self.client = None

    async def stop(self):
        await self.close_connections()
        subprocess.run([str(ROOT / "bench/qemu-local.sh"), "down"], capture_output=True, text=True, env={**os.environ, "INSTANCE": str(self.n)})
        self.state = "stopped"
