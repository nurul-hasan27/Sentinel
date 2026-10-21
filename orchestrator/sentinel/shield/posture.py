"""posture.py — a short hardening checklist scored from facts read off the BMC and its image.
Plain English: ten yes/no questions about how locked-down the BMC is, each with a weight and a public source. The answer is a score and,
for every question, the evidence line. It is OUR checklist mapped to public guidance, not a certification and not a standard.
Docs: docs/adr/0023 (variants), blocks/shield/posture/README.md"""
from __future__ import annotations

# source kinds: "public" = a recommendation category named in a public document (item numbers of those documents are not claimed);
#               "ours" = a Sentinel rule (stated as such)
ITEMS = [
    {"id": "ipmi-lan-off", "weight": 15, "kind": "public", "source": "CISA/NSA 'Harden Baseboard Management Controllers' info sheet (2023-06-14): turn off unneeded services; OpenBMC docs security/network-security-considerations.md",
     "question": "IPMI over the network is off (service not listening)"},
    {"id": "default-password-forced", "weight": 15, "kind": "public", "source": "CISA/NSA 'Harden BMCs' info sheet: change default credentials; OpenBMC docs designs/expired-password.md",
     "question": "the factory password must be changed at first login"},
    {"id": "signature-check-on", "weight": 15, "kind": "public", "source": "NIST SP 800-193 (platform firmware resiliency): authenticate firmware before it is used; CISA/NSA 'Harden BMCs' info sheet",
     "question": "firmware packages are signature-checked (a signing key is installed in the image)"},
    {"id": "signing-key-not-public", "weight": 10, "kind": "ours", "source": "Sentinel rule; the upstream 'insecure' signing key warns in its own file that it must never be used in production",
     "question": "the image does not trust the publicly known upstream signing key"},
    {"id": "no-undocumented-ports", "weight": 10, "kind": "public", "source": "OpenBMC docs security/network-security-considerations.md (the documented port list)",
     "question": "no open network door beyond the documented list"},
    {"id": "anonymous-closed", "weight": 10, "kind": "public", "source": "DMTF Redfish security model / OpenBMC bmcweb allowlist (include/authentication.hpp): only the service root and login may answer a stranger",
     "question": "five sample management pages refuse a stranger (HTTP 401)"},
    {"id": "no-baked-host-keys", "weight": 10, "kind": "ours", "source": "Sentinel rule (secrets scan): an SSH host key inside the image is shared by every unit built from it",
     "question": "no SSH host key or private key is stored in the image"},
    {"id": "account-lockout", "weight": 5, "kind": "public", "source": "CISA/NSA 'Harden BMCs' info sheet: limit failed logins; Redfish AccountService.AccountLockoutThreshold",
     "question": "repeated wrong passwords lock an account (threshold above 0)"},
    {"id": "min-password-length", "weight": 5, "kind": "public", "source": "CISA/NSA 'Harden BMCs' info sheet: strong credentials; Redfish AccountService.MinPasswordLength",
     "question": "passwords must be at least 8 characters"},
    {"id": "https-only", "weight": 5, "kind": "public", "source": "CISA/NSA 'Harden BMCs' info sheet: protect management traffic; no plain-HTTP management port",
     "question": "no plain-HTTP management port (80) is open"},
]
assert sum(i["weight"] for i in ITEMS) == 100


def evaluate(f: dict) -> list[dict]:
    """f: facts. Returns the items with 'ok' and 'evidence'. A missing fact fails the item (unknown is not safe)."""
    def item(i):
        return next(x for x in ITEMS if x["id"] == i)
    out = []
    def add(i, ok, ev):
        out.append({**item(i), "ok": bool(ok), "evidence": ev})
    add("ipmi-lan-off", f.get("ipmi_port_open") is False and f.get("ipmi_enabled") is not True,
        f"UDP 623 listening: {f.get('ipmi_port_open')}; Redfish IPMI.ProtocolEnabled: {f.get('ipmi_enabled')}")
    add("default-password-forced", f.get("password_change_required") is True, f"root PasswordChangeRequired: {f.get('password_change_required')}")
    add("signature-check-on", f.get("signing_key_installed") is True, f"image signing key installed: {f.get('signing_key_installed')}")
    add("signing-key-not-public", f.get("signing_key_installed") is True and f.get("signing_key_public") is False,
        f"signing key installed: {f.get('signing_key_installed')}; it is the public upstream key: {f.get('signing_key_public')}")
    und = f.get("undocumented_ports")
    add("no-undocumented-ports", und == [], f"open but not documented: {und}")
    codes = f.get("anonymous_codes") or {}
    add("anonymous-closed", bool(codes) and all(c == 401 for c in codes.values()), f"stranger got: {codes}")
    add("no-baked-host-keys", f.get("baked_keys") is False, f"keys stored in the image: {f.get('baked_keys')}")
    lt = f.get("lockout_threshold")
    add("account-lockout", isinstance(lt, int) and lt > 0, f"AccountLockoutThreshold: {lt}")
    ml = f.get("min_password_length")
    add("min-password-length", isinstance(ml, int) and ml >= 8, f"MinPasswordLength: {ml}")
    add("https-only", f.get("http_port_open") is False, f"TCP 80 listening: {f.get('http_port_open')}")
    return out


def score(items: list[dict]) -> int:
    return sum(i["weight"] for i in items if i["ok"])


def format_items(items: list[dict]) -> str:
    return "\n".join(f"  [{'PASS' if i['ok'] else 'FAIL'}] {i['weight']:>2} {i['question']} - {i['evidence']}  (source: {i['source']})" for i in items)
