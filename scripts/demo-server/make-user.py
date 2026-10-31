#!/usr/bin/env python3
"""make-user.py — adds a login to the demo users file (hashed; the password is never stored).
Plain English: makes a username and a random password for the hosted demo and prints the password once.
Usage: make-user.py <users-file> <name> viewer|operator   (viewer = look and replay only)
Links: docs/DEMO-LIVE-SERVER.md, orchestrator/sentinel/demo_auth.py"""
import os, secrets, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "orchestrator"))
from sentinel.demo_auth import hash_password  # noqa: E402

if len(sys.argv) != 4 or sys.argv[3] not in ("viewer", "operator"):
    sys.exit(__doc__)
f, name, role = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
if not name.replace("-", "").replace("_", "").isalnum(): sys.exit("name: letters, digits, - and _ only")
lines = [l for l in (f.read_text().splitlines() if f.exists() else []) if l.split(":", 1)[0] != name]
pw = secrets.token_urlsafe(12)
lines.append(f"{name}:{role}:{hash_password(pw)}")
f.parent.mkdir(parents=True, exist_ok=True)
f.write_text("\n".join(lines) + "\n"); os.chmod(f, 0o600)
print(f"user {name} ({role}) written to {f}\npassword (shown once, give it to the person): {pw}")
