"""signal/cper-in-redfish — verify the decoded AMD fields and raw bytes in Redfish. Plain English: check the filing cabinet."""
import asyncio, hashlib, time
from sentinel.sdk import Assertion, Block

MAP = {"FirmwareId": "firmware_id", "AcaStatus": "aca_status", "StatusValid": "status.valid", "StatusUncorrected": "status.uncorrected",
       "Address": "address", "Ipid": "ipid", "Syndrome": "syndrome", "SectionType": "type"}


class Impl(Block):
    async def run(self, ctx, p):
        from accelerator import cper
        b = ctx.bench
        seq = p["record_id"] or max(b.sent_records)
        name, rec = b.sent_records[seq]
        py = {f.name: f.value for f in cper.decode_record(rec)}
        t0 = time.monotonic(); entry = None
        while time.monotonic() - t0 < p["wait_s"] and entry is None:
            r = await b.redfish.get("/redfish/v1/Systems/system/LogServices/EventLog/Entries")
            for m in r["body"].get("Members", []):
                oem = (m.get("CPER") or {}).get("Oem") or {}
                if (oem.get("OpenBMC", {}).get("header", {}).get("recordID")) == seq:
                    entry = m; break
            if entry is None: await asyncio.sleep(1)
        out = {"entry_found": entry is not None, "severity_match": False, "header_record_id_match": False, "header_match": False, "fields_compared": 0, "fields_match": False, "raw_identical": False,
               "severity": None, "redfish_uri": None, "raw_uri": None}
        if entry is None:
            return out
        out["redfish_uri"] = entry["@odata.id"]; out["severity"] = entry.get("Severity")
        SEV = {"fatal": "Critical", "recoverable": "Warning", "corrected": "Warning", "informational": "OK"}
        out["severity_match"] = SEV.get(py.get("severity")) == out["severity"]
        out["header_record_id_match"] = entry["CPER"]["Oem"]["OpenBMC"]["header"]["recordID"] == py.get("record_id")
        hd = entry["CPER"]["Oem"]["OpenBMC"]["header"]
        out["header_match"] = hd.get("notificationType", {}).get("type") == py.get("notification_type") and hd.get("recordLength") == py.get("record_length")
        out["entry_json"] = entry
        sections = (entry["CPER"]["Oem"].get("SentinelAmd") or {}).get("Sections") or []
        bad = []
        if sections:
            s = sections[0]
            for ck, pk in MAP.items():
                out["fields_compared"] += 1
                if s.get(ck) != py.get(f"section[0].{pk}"): bad.append((ck, s.get(ck), py.get(f"section[0].{pk}")))
        out["fields_match"] = bool(sections) and not bad and out["severity_match"] and out["header_record_id_match"] and out["header_match"]
        out["fields_compared"] += 4
        rel = ((entry.get("Links") or {}).get("RelatedLogEntries") or [{}])[0].get("@odata.id")
        out["raw_uri"] = rel
        if rel:
            resp = await b.redfish.client.get(rel + "/attachment")
            out["raw_identical"] = resp.status_code == 200 and hashlib.sha256(resp.content).hexdigest() == hashlib.sha256(rec).hexdigest()
            out["raw_sha256"] = hashlib.sha256(resp.content).hexdigest()
        b.ssh_event(f"redfish-entry:{seq}", "Redfish shows the decoded report", f"{out['fields_compared']} AMD fields compared, {'all equal' if out['fields_match'] else 'MISMATCH ' + str(bad)}; original bytes {'identical' if out['raw_identical'] else 'NOT identical'}",
                    plain="The BMC's standard web interface lists the error as a log entry with the decoded fields, and keeps the original report bytes, unchanged.",
                    eng=f"GET {out['redfish_uri']} (CPER.Oem.SentinelAmd) vs Python decoder; GET {rel}/attachment sha256 vs sent record",
                    status="ok" if out["fields_match"] and out["raw_identical"] else "fail", frm="bmcweb", to="operator", plane="signal",
                    block="signal/cper-in-redfish", probe="redfish", corr={"cper_record_id": seq, "log_entry": out["redfish_uri"]}, raw=out)
        return out

    async def verify(self, ctx, p):
        o = ctx.outputs
        return [Assertion("a Redfish log entry exists for the record", o["entry_found"]),
                Assertion("every decoded field equals the source", o["fields_match"], "decoded fields differ from the sent record"),
                Assertion("original bytes are identical", o["raw_identical"], "raw attachment differs from the sent record")]
