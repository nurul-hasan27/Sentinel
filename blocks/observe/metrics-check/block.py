"""observe/metrics-check — read the BMC's /metrics page like Prometheus does and check it (P08, F5). EMULATED BMC.
Plain English: copy the dials the way the standard form wants, and check the form against the dials. README: blocks/observe/metrics-check/README.md"""
import re
from sentinel.sdk import Assertion, Block

COORD = "xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator xyz.openbmc_project.Sentinel.Coordinator1"
LEDGER = "/var/lib/sentinel/ledger.jsonl"


def parse_openmetrics(text: str):
    """The reference parser. Returns {family: [(sample name, labels, value)]}; raises ValueError on anything it does not accept."""
    try:
        from prometheus_client.openmetrics.parser import text_string_to_metric_families
    except ImportError as e:
        raise RuntimeError("the bench needs `pip install prometheus-client` for this check (the OpenMetrics reference parser)") from e
    out = {}
    for fam in text_string_to_metric_families(text):
        out[fam.name] = [(s.name, dict(s.labels), s.value) for s in fam.samples]
    return out


def listen_scope(proc_net_tcp: str) -> str:
    """'loopback' if every listening socket on port 9101 is bound to 127.0.0.1 (or ::1), 'any' if one is bound wider, 'none' if nothing listens."""
    scopes = []
    for line in proc_net_tcp.splitlines():
        f = line.split()
        for i, tok in enumerate(f):
            if tok.upper().endswith(":238D") and i + 2 < len(f):       # local address:port, then remote address:port, then the state
                if f[i + 2] == "0A":                                      # 0A = LISTEN
                    scopes.append("loopback" if tok.split(":")[0].upper() in ("0100007F", "00000000000000000000000001000000") else "any")
                break
    return "none" if not scopes else ("loopback" if all(x == "loopback" for x in scopes) else "any")


class Impl(Block):
    async def run(self, ctx, p):
        b = ctx.bench
        # the image has no wget or curl: bash can open the TCP connection itself
        code, raw = await b.ssh("bash -c 'exec 3<>/dev/tcp/127.0.0.1/9101; printf \"GET /metrics HTTP/1.1\\r\\nHost: bmc\\r\\nConnection: close\\r\\n\\r\\n\" >&3; cat <&3' 2>&1")
        raw = raw.replace("\r", "")
        if "# EOF" not in raw:
            code2, st = await b.ssh("systemctl is-active sentinel-exporter; journalctl -u sentinel-exporter --no-pager | tail -5")
            raise RuntimeError(f"no metrics page from the exporter (exit {code}): {raw.strip()[:200]} | {st.strip()[:200]}")
        head, _, body = raw.partition("\n\n") if "\n\n" in raw else ("", "", raw)
        m = re.search(r"Content-Type:\s*(.+)", raw, re.I)
        content_type = m.group(1).strip() if m else ""
        body = raw[raw.index("# TYPE"):] if "# TYPE" in raw else body
        fams = parse_openmetrics(body)
        samples = {s[0] + ("{" + ",".join(f'{k}="{v}"' for k, v in sorted(s[1].items())) + "}" if s[1] else ""): s[2] for f in fams.values() for s in f}
        code, ns = await b.ssh("grep -i ':238D ' /proc/net/tcp /proc/net/tcp6; true")       # 9101 = 0x238D; the image has no netstat or ss
        bind = listen_scope(ns)
        holds_metric = int(samples.get("sentinel_holds_open", -1))
        code, h = await b.ssh(f"busctl call {COORD} Holds 2>&1")
        holds_bmc = int(h.split()[1]) if h.strip().startswith("as") and len(h.split()) > 1 else -1
        code, n = await b.ssh(f"wc -l < {LEDGER}")
        ledger_file = int(n.strip() or 0)
        # independent page checkers on the bench (P09 dev. 14): prometheus_client always; promtool and the OpenMetrics validator when the story asks
        from sentinel.metrics_validate import validate_page
        checks = [{"checker": v.checker, "ran": v.ran, "ok": v.ok, "detail": v.detail} for v in validate_page(body)]
        b.last_metrics = {"energy_joules": samples.get("sentinel_power_energy_joules_total"), "power_watts": samples.get("sentinel_power_watts")}   # for observe/carbon-report
        ctx.emit(title_plain=f"The metrics page was read and parsed: {len(fams)} families, {len(samples)} numbers", result=f"bind {bind}; open holds {holds_metric}; ledger {int(samples.get('sentinel_ledger_entries', -1))} lines",
                 frm="exporter", to="operator", kind="result", ref="metrics:read", plain="A monitoring tool could read this page: the official reader accepts it. Numbers come from the BMC's own ledger and from the cooling unit and power model.")
        return {"families": sorted(fams), "samples": samples, "content_type": content_type, "has_eof": body.rstrip().endswith("# EOF"), "bind": bind, "holds_metric": holds_metric, "holds_bmc": holds_bmc,
                "checks": checks, "ledger_metric": int(samples.get("sentinel_ledger_entries", -1)), "ledger_file": ledger_file, "energy_joules": samples.get("sentinel_power_energy_joules_total"), "power_watts": samples.get("sentinel_power_watts")}

    async def verify(self, ctx, p):
        o = ctx.outputs
        a = [Assertion("the reference OpenMetrics parser accepts the page and it ends with # EOF", o["has_eof"] and bool(o["families"]), f"{len(o['families'])} families"),
             Assertion("content type is OpenMetrics text", o["content_type"].startswith("application/openmetrics-text"), o["content_type"] or "no header seen"),
             Assertion("all expected families are present", all(f in o["families"] for f in p["expect_families"]), f"missing {[f for f in p['expect_families'] if f not in o['families']]}"),
             Assertion(f"the page is reachable on {'the BMC itself only' if p['expect_bind'] == 'loopback' else 'the network'}", o["bind"] == ("loopback" if p["expect_bind"] == "loopback" else "any"), f"listening: {o['bind']}"),
             Assertion("the ledger size on the page matches the ledger file (within 20 lines)", 0 <= o["ledger_file"] - o["ledger_metric"] <= 20 or abs(o["ledger_file"] - o["ledger_metric"]) <= 20, f"page {o['ledger_metric']}, file {o['ledger_file']}")]
        names = {"promtool": "promtool check metrics", "openmetrics": "OpenMetrics validator", "prometheus_client": "prometheus_client OpenMetrics parser"}
        for v in p.get("validators", ["prometheus_client", "promtool"]):
            c = next((c for c in o.get("checks", []) if c["checker"] == names[v]), None)
            a.append(Assertion(f"{names[v]} accepts the page", bool(c and c["ran"] and c["ok"]), (c["detail"] if c else "not run")[:200] if c and c["ran"] else "checker not installed on the bench: not run, so not passed"))
        if p["compare_holds"]: a.append(Assertion("open holds on the page equal the Coordinator's own list", o["holds_metric"] == o["holds_bmc"] >= 0, f"page {o['holds_metric']}, Coordinator {o['holds_bmc']}"))
        return a
