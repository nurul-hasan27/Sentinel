"""witness.py — the off-box ledger witness (an emulator of an independent machine that keeps its own copy of the BMC's evidence ledger).
Plain English: every few seconds the BMC sends the new ledger lines and a signed statement "N lines, this fingerprint". The witness keeps its own copy and checks
that each statement continues the previous one. If the BMC's ledger is later deleted, shortened, rewound or rewritten, or signed by another key, the witness still
holds the old copy and raises an alarm that stays until a person acknowledges it. If the BMC just goes quiet (a reboot, a stopped Coordinator) it says "silent"
for as long as that lasts, which clears by itself when the BMC is back and its ledger still continues the old one.
Checks per submission: signature of the note by the pinned ledger key; the lines continue the copy (index, previous hash, own hash); the signed fingerprint equals the
fingerprint of the copy plus the new lines; a shorter or different history than the copy already holds is a tamper alarm, not an update.
It also adds its own signature (a "cosignature") to every accepted note, with the witness's own key.
Emulator on the Mac (a Python process); a real witness is a separate trusted machine with its own key custody. Docs: docs/adr/0037-ledger-witness-and-checkpoints.md."""
from __future__ import annotations
import base64, json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from cryptography.hazmat.primitives.asymmetric import ed25519
from sentinel import ledger_verify as LV


class Witness:
    MAX_ALARMS = 100          # distinct complaints kept; more are only counted

    def __init__(self, ledger_pub_hex: str, origin: str = "sentinel-ledger", silence_limit_s: float = 30.0, clock=time.time, key: ed25519.Ed25519PrivateKey | None = None,
                 name: str = "sentinel-witness", listener=None, hard_silence_s: float = 300.0):
        self.pub, self.pub_hex, self.origin = bytes.fromhex(ledger_pub_hex), ledger_pub_hex, origin
        self.silence_limit_s, self.clock, self.name, self.listener = silence_limit_s, clock, name, listener
        self.hard_silence_s = hard_silence_s   # silence this long is not a restart any more: it becomes a lasting alarm (heartbeat lost), e.g. someone emptied the BMC's witness address
        self.overflow = 0
        self.key = key or ed25519.Ed25519PrivateKey.generate()
        self.entries: list[dict] = []
        self.leaves: list[bytes] = []
        self.alarms: list[dict] = []
        self.last_seen: float | None = None
        self.last_note = ""
        self.lock = threading.Lock()

    # ---- helpers
    def _emit(self, kind: str, detail: str, **kw):
        if self.listener:
            try: self.listener({"kind": kind, "detail": detail, "witness_size": len(self.entries), **kw})
            except Exception: pass

    def _alarm(self, kind: str, detail: str) -> tuple[int, dict]:
        if self.alarms and self.alarms[-1]["kind"] == kind and self.alarms[-1]["detail"] == detail:
            self.alarms[-1]["count"] += 1; self.alarms[-1]["last_at"] = self.clock()          # the same complaint again: count it, do not list it again
        elif len(self.alarms) >= self.MAX_ALARMS:
            self.overflow += 1                                                                  # a flood of different complaints cannot grow the list without limit
        else:
            self.alarms.append({"kind": kind, "detail": detail, "at": self.clock(), "last_at": self.clock(), "count": 1, "witness_size": len(self.entries)})
            self._emit("alarm", f"{kind}: {detail}", alarm=kind)
        return 422, {"status": "tamper", "reason": f"{kind}: {detail}"}

    def head(self) -> str:
        return self.entries[-1]["hash"] if self.entries else LV.ZERO

    def cosign(self, note_text_with_sigs: str) -> str:
        text = note_text_with_sigs.partition("\n\n")[0] + "\n"
        sig = self.key.sign(text.encode())
        pub = self.key.public_key().public_bytes_raw()
        return f"— {self.name} " + base64.b64encode(LV.note_key_id(self.name, pub) + sig).decode()

    # ---- the protocol
    def _check_silence(self, now: float):
        """Silence beyond hard_silence_s is a lasting alarm: the ledger's owner may have switched the reporting off. Called whenever the state is read or a submission arrives."""
        if self.last_seen is not None and now - self.last_seen > self.hard_silence_s and not any(a["kind"] == "heartbeat-lost" and a["since"] == self.last_seen for a in self.alarms):
            if len(self.alarms) < self.MAX_ALARMS:
                self.alarms.append({"kind": "heartbeat-lost", "detail": f"no message from the BMC for {now - self.last_seen:.0f} s (more than {self.hard_silence_s:.0f} s): reporting may have been switched off",
                                    "at": now, "last_at": now, "count": 1, "since": self.last_seen, "witness_size": len(self.entries)})
                self._emit("alarm", "heartbeat-lost: the BMC has been silent for longer than a restart can explain", alarm="heartbeat-lost")

    def state(self) -> dict:
        with self.lock:
            now = self.clock()
            self._check_silence(now)
            silent_for = None if self.last_seen is None else now - self.last_seen
            return {"size": len(self.entries), "head": self.head(), "last_seen": self.last_seen, "silent_for_s": silent_for,
                    "silent": silent_for is not None and silent_for > self.silence_limit_s,
                    "alarms": list(self.alarms), "alarm_overflow": self.overflow, "tamper": bool(self.alarms), "last_note": self.last_note,
                    "witness_key": self.key.public_key().public_bytes_raw().hex()}

    def ack(self) -> dict:
        with self.lock:
            n = len(self.alarms); self.alarms.clear()
        self._emit("ack", f"{n} alarm(s) acknowledged by a person")
        return {"acknowledged": n}

    def submit(self, req: dict) -> tuple[int, dict]:
        with self.lock:
            try:
                return self._submit(req)
            except (KeyError, TypeError, ValueError, AttributeError) as e:
                return self._alarm("bad-form", f"the submission could not be read ({e!r})")

    def _submit(self, req: dict) -> tuple[int, dict]:
        self._check_silence(self.clock())
        if req.get("origin") != self.origin:
            return self._alarm("bad-origin", f"origin {req.get('origin')!r} is not {self.origin!r}")
        note = req["note"]
        ok, why, size, root = LV.check_signed_note(note, self.pub)
        if not ok:
            return self._alarm("bad-signature", f"the checkpoint is not signed by the pinned ledger key ({why})")
        have = len(self.entries)
        if size < have:
            same_prefix = LV.merkle_root(self.leaves[:size]).hex() == root
            return self._alarm("rollback" if same_prefix else "history-rewritten",
                               f"the ledger now claims {size} entries but the witness holds {have}" + (" (the end was cut off)" if same_prefix else " and the shorter history differs"))
        from_size = int(req["from_size"])
        if from_size != have:
            return 409, {"status": "need", "need_from": have}
        new = req["entries"]
        if not isinstance(new, list) or len(new) > 5000:
            return self._alarm("bad-form", "entries must be a list of at most 5000 lines")
        prev, add_entries, add_leaves = self.head(), [], []
        for k, e in enumerate(new):
            if not isinstance(e, dict) or e.get("index") != have + k:
                return self._alarm("chain-break", f"line {have + k}: index is {e.get('index') if isinstance(e, dict) else e!r}")
            if e.get("prev_hash") != prev:
                return self._alarm("chain-break", f"line {have + k}: does not continue the witness's copy (previous fingerprint differs)")
            if LV.entry_hash(e) != e.get("hash"):
                return self._alarm("chain-break", f"line {have + k}: content does not match its own fingerprint")
            prev = e["hash"]; add_entries.append(e); add_leaves.append(bytes.fromhex(e["hash"]))
        total = have + len(add_entries)
        if total < size:
            return 409, {"status": "need", "need_from": have}
        if total > size:
            return self._alarm("chain-break", f"{total} lines were sent but the signed checkpoint covers {size}")
        if LV.merkle_root(self.leaves + add_leaves).hex() != root:
            return self._alarm("root-mismatch" if add_entries or not have else "history-rewritten",
                               "the signed fingerprint is not the fingerprint of the witness's copy plus the new lines (the history differs)")
        self.entries += add_entries; self.leaves += add_leaves
        self.last_seen = self.clock(); self.last_note = note
        self._emit("accepted", f"ledger of {total} entries confirmed" + (f" (+{len(add_entries)})" if add_entries else " (heartbeat)"), added=len(add_entries))
        return 200, {"status": "ok", "size": total, "cosignature": self.cosign(note)}


class WitnessServer:
    """The HTTP front: GET /state, POST /submit. Listens on all interfaces so the emulated BMC (QEMU user network, 10.0.2.2) can reach it."""
    def __init__(self, witness: Witness, port: int = 8071, host: str = "0.0.0.0"):
        w = witness
        class H(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def _send(self, code, obj):
                b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def do_GET(self):
                if self.path == "/state": self._send(200, w.state())
                else: self._send(404, {"error": "not found"})
            def do_POST(self):
                try: n = int(self.headers.get("Content-Length", "0") or 0)
                except ValueError: n = -1
                if n < 0: self._send(400, {"error": "bad Content-Length"}); return
                body = self.rfile.read(min(n, 8 * 1024 * 1024)) if n else b""
                # There is deliberately NO network endpoint to acknowledge alarms: the BMC can reach this server, and the party the alarm is about must not be able to clear it.
                # Acknowledging is a call of Witness.ack() by a person at the machine that runs the witness.
                if self.path != "/submit": self._send(404, {"error": "not found"}); return
                try: req = json.loads(body)
                except ValueError: self._send(422, w._alarm("bad-form", "the submission is not JSON")[1]); return
                code, obj = w.submit(req); self._send(code, obj)
        self.witness, self.httpd = witness, ThreadingHTTPServer((host, port), H)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def start(self): self.thread.start(); return self
    def stop(self): self.httpd.shutdown(); self.httpd.server_close()
