"""Tests for demo_auth.py: login, the read-only viewer role and the lockout. Plain English: a viewer can look but not run."""
import base64
import pytest
from fastapi.testclient import TestClient
from sentinel.demo_auth import DemoAuth, hash_password, check_password, load_users
from sentinel.server import create_app


def hdr(n, p): return {"Authorization": "Basic " + base64.b64encode(f"{n}:{p}".encode()).decode()}


@pytest.fixture
def client(tmp_path):
    f = tmp_path / "users"
    f.write_text(f"# comment\nv:viewer:{hash_password('vv')}\no:operator:{hash_password('oo')}\n")
    runs = tmp_path / "runs"; runs.mkdir(); (tmp_path / "stories").mkdir()
    return TestClient(DemoAuth(create_app(runs_dir=runs, stories_dir=tmp_path / "stories"), load_users(f), max_fail=3), raise_server_exceptions=False, client=("127.0.0.1", 5000))


def test_hash_roundtrip():
    h = hash_password("x"); assert check_password("x", h) and not check_password("y", h) and not check_password("x", "junk")


def test_login_and_roles(client):
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/stories").status_code == 401
    assert client.get("/api/stories", headers=hdr("v", "vv")).status_code == 200
    assert client.post("/api/run", json={"story": "x.yaml"}, headers=hdr("v", "vv")).status_code == 403
    assert client.post("/api/stories", json={"name": "x", "yaml_text": "x"}, headers=hdr("v", "vv")).status_code == 403
    assert client.get("/api/runs/r/raw/serial.jsonl?ref=1", headers=hdr("v", "vv")).status_code == 403
    assert client.post("/api/run", json={"story": "x.yaml"}, headers=hdr("o", "oo")).status_code != 403


def test_lockout_after_wrong_passwords(client):
    for _ in range(3): assert client.get("/api/stories", headers=hdr("v", "bad")).status_code == 401
    assert client.get("/api/stories", headers=hdr("v", "vv")).status_code == 429


def test_lockout_is_per_user_and_per_forwarded_address(client):
    for _ in range(3): client.get("/api/stories", headers=hdr("v", "bad"))
    assert client.get("/api/stories", headers=hdr("o", "oo")).status_code == 200            # other user, same address: not locked
    assert client.get("/api/stories", headers={**hdr("v", "vv"), "X-Forwarded-For": "9.9.9.9"}).status_code == 200  # same user, other real address

def test_websocket_roles(client):
    for who, path, ok in (("v", "/ws/run/x", False), ("v", "/ws/replay/x", True), ("o", "/ws/run/x", True)):
        h = hdr(who, who * 2)
        try:
            with client.websocket_connect(path, headers=h) as ws: ws.receive_json(); opened = True
        except Exception: opened = False
        assert opened == ok, (who, path)
