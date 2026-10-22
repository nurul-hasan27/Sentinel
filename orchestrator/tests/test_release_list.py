"""test_release_list.py — P07a task 2: the Python signer and the C++ checker agree on every refusal form (the seven forms of story E30).
Plain English: signs lists in Python and asks the real BMC-side checker program whether it would install each package; proves both languages
produce and read the same canonical JSON and that each wrong package is refused with its own reason. Test keys only.
Docs: docs/phases/P07a-closure-and-bmc-update/PLAN.md section 7."""
import hashlib, json
from pathlib import Path
import pytest
from sentinel.lifecycle import release as R

pytestmark = pytest.mark.skipif(not R.CHECKER.exists(), reason="build the checker first: make cpp-build")
NOW = 2_000_000_000


@pytest.fixture
def env(tmp_path):
    seed, pub = R.make_keys(tmp_path / "good")
    oseed, opub = R.make_keys(tmp_path / "other")
    files = {n: (tmp_path / f"{n}.pldm") for n in ("v100", "v110", "v090", "evil")}
    for n, f in files.items():
        f.write_bytes(f"package {n}".encode() * 100)
    h = {n: R.sha256_file(f) for n, f in files.items()}
    rel = [{"version": "1.0.0", "sha256": h["v100"]}, {"version": "1.1.0", "sha256": h["v110"]}, {"version": "0.9.0", "sha256": h["v090"], "rollback_of": "1.0.0"}]
    return dict(tmp=tmp_path, seed=seed, pub=pub, oseed=oseed, files=files, h=h, rel=rel)


def mk(env, name="list.json", **kw):
    args = dict(device_class="accel", min_version="1.0.0", issued=NOW - 100, valid_s=1000)
    args.update(kw)
    seed = args.pop("seed", env["seed"]); rel = args.pop("releases", env["rel"])
    return R.write(R.build(seed, releases=rel, **args), env["tmp"] / name)


def ask(env, lst, pkg="v110", version="1.1.0", running="1.0.0", now=NOW, pub=None):
    return R.check(lst, pub or env["pub"], "accel", env["files"][pkg], version, running, now)


def test_good_package_is_allowed_and_python_and_cpp_agree_on_the_signature(env):
    r = ask(env, mk(env))
    assert r["allowed"] and r["reason"] == "ok" and r["sha256"] == env["h"]["v110"]


def test_the_seven_refusal_forms(env):
    # 1 unsigned
    r = ask(env, R.write(R.build(env["seed"], "accel", env["rel"], min_version="1.0.0", issued=NOW - 100, valid_s=1000, sign=False), env["tmp"] / "u.json"))
    assert not r["allowed"] and r["reason"] == "unsigned"
    # 2 signed by someone else
    r = ask(env, mk(env, "w.json", seed=env["oseed"]))
    assert not r["allowed"] and r["reason"] == "bad-signature"
    # 3 expired
    r = ask(env, mk(env, "e.json"), now=NOW + 5000)
    assert not r["allowed"] and r["reason"] == "expired"
    # 4 revoked
    r = ask(env, mk(env, "r.json", revoked=[env["h"]["v110"]]))
    assert not r["allowed"] and r["reason"] == "revoked"
    # 5 modified package (a file that is not on the list)
    r = ask(env, mk(env), pkg="evil")
    assert not r["allowed"] and r["reason"] == "unlisted"
    # 6 below the signed minimum, and not the signed way back from what is running
    r = ask(env, mk(env, "m.json", min_version="1.0.0"), pkg="v090", version="0.9.0", running="1.1.0")
    assert not r["allowed"] and r["reason"] == "below-minimum"
    # 7 the list itself changed after signing (attacker lowers the minimum)
    p = mk(env, "t.json", min_version="1.0.0")
    doc = json.loads(p.read_text()); doc["min_version"] = "0.1.0"; p.write_text(json.dumps(doc))
    r = ask(env, p, pkg="v090", version="0.9.0", running="1.1.0")
    assert not r["allowed"] and r["reason"] == "bad-signature"


def test_signed_rollback_path_passes_even_below_the_minimum(env):
    r = ask(env, mk(env, "rb.json", min_version="1.0.0"), pkg="v090", version="0.9.0", running="1.0.0")
    assert r["allowed"] and r["reason"] == "ok-rollback"


def test_wrong_public_key_on_the_bmc_refuses_everything(env):
    r = ask(env, mk(env), pub=R.pub_hex(env["oseed"]))
    assert not r["allowed"] and r["reason"] == "bad-signature"


def test_release_key_is_not_the_provisioning_key():
    prov = R.TRUST / "provisioning.pub"
    if not prov.exists():
        pytest.skip("no provisioning key on this machine")
    seed, pub = R.make_keys()
    assert pub != prov.read_text().strip()


def test_garbage_and_missing_files_are_refused_not_crashed(env):
    g = env["tmp"] / "g.json"; g.write_text("{{{ nope")
    r = ask(env, g)
    assert not r["allowed"] and r["reason"] == "bad-list"
    r = ask(env, env["tmp"] / "missing.json")
    assert not r["allowed"]
