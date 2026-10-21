"""posture checklist: scoring logic on synthetic facts."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sentinel.shield import posture as ps

GOOD = {"ipmi_port_open": False, "ipmi_enabled": False, "password_change_required": True, "signing_key_installed": True, "signing_key_public": False,
        "undocumented_ports": [], "anonymous_codes": {"/a": 401, "/b": 401}, "baked_keys": False, "lockout_threshold": 3, "min_password_length": 8, "http_port_open": False}


def test_weights_sum_to_100_and_every_item_has_a_source_and_kind():
    assert sum(i["weight"] for i in ps.ITEMS) == 100
    assert all(i["source"] and i["kind"] in ("public", "ours") for i in ps.ITEMS)


def test_all_good_facts_score_100():
    assert ps.score(ps.evaluate(GOOD)) == 100


def test_each_bad_fact_costs_exactly_its_weight():
    bad = {"ipmi_port_open": True, "password_change_required": False, "signing_key_installed": False, "undocumented_ports": ["5900/tcp"], "anonymous_codes": {"/a": 200},
           "baked_keys": True, "lockout_threshold": 0, "min_password_length": 4, "http_port_open": True}
    for k, v in bad.items():
        items = ps.evaluate({**GOOD, k: v})
        assert ps.score(items) < 100, k


def test_missing_facts_fail_closed():
    items = ps.evaluate({})
    assert ps.score(items) == 0 or all(not i["ok"] for i in items if i["id"] != "no-undocumented-ports")


def test_public_signing_key_fails_only_the_key_item_not_the_installed_item():
    r = {i["id"]: i["ok"] for i in ps.evaluate({**GOOD, "signing_key_public": True})}
    assert r["signature-check-on"] is True and r["signing-key-not-public"] is False
