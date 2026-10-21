"""probes.py — read what the REAL emulated BMC does. The only source of live data.
Plain English: small watchers on the serial console, the journal, the D-Bus message bus,
QEMU's control channel and the Redfish web service. Each watcher produces raw records
{probe, ref, text, raw}; nothing here invents data.
See docs/DEMO_SYSTEM.md section 5."""
from __future__ import annotations
import asyncio, json, re
from pathlib import Path
from typing import Callable

Sink = Callable[[dict], None]
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


class Probe:
    name = "probe"
    async def start(self, sink: Sink) -> None: ...
    async def stop(self) -> None: ...


class SerialProbe(Probe):
    """Tails QEMU's serial console log (probe name 'emulator')."""
    name = "emulator"
    def __init__(self, path: Path): self.path, self._task = path, None
    async def start(self, sink):
        self._task = asyncio.create_task(self._run(sink))
    async def _run(self, sink):
        pos, n, buf = 0, 0, ""
        while True:
            if self.path.exists():
                with self.path.open("rb") as f:
                    f.seek(pos); chunk = f.read(); pos = f.tell()
                buf += chunk.decode("utf-8", "replace")
                while "\n" in buf or (buf.rstrip().endswith("login:")):
                    if "\n" in buf: line, buf = buf.split("\n", 1)
                    else: line, buf = buf, ""
                    n += 1
                    text = ANSI.sub("", line).strip("\r ")
                    if text: sink({"probe": "emulator", "ref": f"serial.log:{n}", "text": text, "raw": line})
            await asyncio.sleep(0.2)
    async def stop(self):
        if self._task: self._task.cancel()


class SshStreamProbe(Probe):
    """Runs a streaming command on the BMC over SSH and turns each line into a record."""
    def __init__(self, conn, name: str, command: str, parse: Callable[[str, int], dict | None]):
        self.conn, self.name, self.command, self.parse = conn, name, command, parse
        self._proc = None; self._task = None
    async def start(self, sink):
        self._proc = await self.conn.create_process(self.command, encoding="utf-8", errors="replace")
        self._task = asyncio.create_task(self._read(sink))
    async def _read(self, sink):
        n = 0
        async for line in self._proc.stdout:
            n += 1
            rec = self.parse(line.strip(), n)
            if rec: sink(rec)
    async def stop(self):
        if self._task: self._task.cancel()
        if self._proc: self._proc.close()


def journal_probe(conn) -> SshStreamProbe:
    def parse(line, n):
        try: j = json.loads(line)
        except json.JSONDecodeError: return None
        ident = j.get("SYSLOG_IDENTIFIER", "?")
        return {"probe": "journal", "ref": f"journal:{j.get('__CURSOR', n)}", "text": f"{ident}[{j.get('_PID', '')}]: {j.get('MESSAGE', '')}", "raw": j}
    return SshStreamProbe(conn, "journal", "journalctl -f -n 0 -o json --no-pager", parse)


DBUS_SERVICES = "xyz.openbmc_project.State.BMC xyz.openbmc_project.State.Chassis0 xyz.openbmc_project.State.Host0"

def dbus_probe(conn) -> SshStreamProbe:
    def parse(line, n):
        try: j = json.loads(line)
        except json.JSONDecodeError: return None
        pl = j.get("payload", {}) or {}
        text = f"{j.get('type', '?')} {j.get('member', '')} {j.get('path', '')} {json.dumps(pl.get('data', ''))[:160]}".strip()
        return {"probe": "dbus", "ref": f"dbus:serial={j.get('serial', n)}", "text": text, "raw": j}
    return SshStreamProbe(conn, "dbus", f"busctl --json=short monitor {DBUS_SERVICES}", parse)


class QmpProbe(Probe):
    """QEMU control channel: records VM events (probe 'qmp')."""
    name = "qmp"
    def __init__(self, sock: str): self.sock, self.client, self._task = sock, None, None
    async def start(self, sink):
        from qemu.qmp import QMPClient
        self.client = QMPClient("sentinel")
        await self.client.connect(self.sock)
        st = await self.client.execute("query-status")
        sink({"probe": "qmp", "ref": "qmp:query-status", "text": f"query-status {st}", "raw": st})
        self._task = asyncio.create_task(self._events(sink))
    async def _events(self, sink):
        n = 0
        async with self.client.listen() as events:
            async for ev in events:
                n += 1
                sink({"probe": "qmp", "ref": f"qmp:event{n}", "text": f"event {ev['event']}", "raw": ev})
    async def stop(self):
        if self._task: self._task.cancel()
        if self.client:
            try: await self.client.disconnect()
            except Exception: pass


class RedfishSseProbe(Probe):
    """Redfish EventService SSE stream (probe 'redfish'). bmcweb serves SSE only to a GET with
    `Accept: text/event-stream` and a privileged user (a plain GET returns 404; found by reading bmcweb)."""
    name = "redfish"
    def __init__(self, base: str, user: str, password: str):
        self.base, self.auth, self._task, self.n = base, (user, password), None, 0
    async def start(self, sink):
        self._task = asyncio.create_task(self._run(sink))
    async def _run(self, sink):
        """Subscribe and read events. If the stream cannot be opened (found in P06: 2 of 10 restarts, the request never connected) or breaks, try again
        every 3 s until stopped; the 'SSE subscribe -> 200' record is written once per successful (re)connection, with the attempt number."""
        import httpx
        attempt = 0
        while True:
            attempt += 1
            try:
                async with httpx.AsyncClient(base_url=self.base, auth=self.auth, verify=False, timeout=httpx.Timeout(None, connect=20)) as c:
                    async with c.stream("GET", "/redfish/v1/EventService/SSE", headers={"Accept": "text/event-stream"}) as r:
                        if r.status_code != 200:
                            sink({"probe": "redfish", "ref": f"sse:status:{r.status_code}", "text": f"SSE subscribe -> {r.status_code}", "raw": {"status": r.status_code, "attempt": attempt}})
                            await asyncio.sleep(3); continue
                        sink({"probe": "redfish", "ref": "sse:open" if attempt == 1 else f"sse:open:{attempt}", "text": "SSE subscribe -> 200", "raw": {"status": 200, "attempt": attempt}})
                        ev_id, data = None, []
                        async for line in r.aiter_lines():
                            if line.startswith("id:"): ev_id = line[3:].strip()
                            elif line.startswith("data:"): data.append(line[5:].strip())
                            elif line == "" and data:
                                self.n += 1
                                sink({"probe": "redfish", "ref": f"sse:{ev_id or self.n}", "text": "SSE event " + " ".join(data)[:900], "raw": {"id": ev_id, "data": data}})
                                ev_id, data = None, []
            except asyncio.CancelledError:
                raise
            except Exception as e:
                sink({"probe": "redfish", "ref": f"sse:retry:{attempt}", "text": f"SSE stream not available ({type(e).__name__}); retrying", "raw": {"attempt": attempt, "error": str(e)[:120]}})
            await asyncio.sleep(3)
    async def stop(self):
        if self._task: self._task.cancel()


class RedfishProbe:
    """Redfish client that records every real HTTP exchange (probe 'redfish')."""
    def __init__(self, base: str, user: str, password: str):
        import httpx
        self.n = 0; self.sink: Sink | None = None
        self.client = httpx.AsyncClient(base_url=base, auth=(user, password), verify=False, timeout=15)
    async def get(self, uri: str) -> dict:
        import time
        t0 = time.monotonic(); r = await self.client.get(uri); ms = int((time.monotonic() - t0) * 1000)
        self.n += 1
        body = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        if self.sink:
            self.sink({"probe": "redfish", "ref": f"redfish.jsonl:{self.n}", "text": f"GET {uri} -> {r.status_code}",
                       "raw": {"uri": uri, "status": r.status_code, "latency_ms": ms, "bytes": len(r.content), "body": body}})
        return {"status": r.status_code, "latency_ms": ms, "body": body}
    async def close(self): await self.client.aclose()
