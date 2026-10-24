// blindwindow.cpp — see blindwindow.hpp. Plain English: prepare before the BMC restarts, catch up afterwards.
// Docs: docs/adr/0039 (P07a, H1). Emulated rack; the cursor file survives the restart because it lives in /var/lib/sentinel.
#include "blindwindow.hpp"

#include <cstdio>
#include <fstream>
#include <sstream>
#include <stdexcept>

namespace sentinel
{
using nlohmann::json;

BlindWindowConfig BlindWindowConfig::load(const std::string& path)
{
    BlindWindowConfig c;
    std::ifstream f(path);
    if (!f) return c;
    json j;
    try { f >> j; } catch (const std::exception& e) { throw std::invalid_argument("blind-window config is not JSON: " + std::string(e.what())); }
    if (!j.is_object()) throw std::invalid_argument("blind-window config must be an object");
    auto num = [&](const char* k, int lo, int hi, int& out) {
        if (!j.contains(k)) return;
        if (!j[k].is_number_integer() || j[k].get<int>() < lo || j[k].get<int>() > hi)
            throw std::invalid_argument(std::string("blind-window config: ") + k + " must be an integer " + std::to_string(lo) + ".." + std::to_string(hi));
        out = j[k].get<int>();
    };
    if (j.contains("thermal_address")) { if (!j["thermal_address"].is_string()) throw std::invalid_argument("thermal_address must be a string"); c.thermalAddress = j["thermal_address"]; }
    if (j.contains("cursor_path")) { if (!j["cursor_path"].is_string()) throw std::invalid_argument("cursor_path must be a string"); c.cursorPath = j["cursor_path"]; }
    num("safe_duty", 0, 100, c.safeDuty);
    num("watchdog_s", 5, 600, c.watchdogS);
    num("timeout_ms", 100, 30000, c.timeoutMs);
    return c;
}

static bool parseBody(const HttpResponse& r, json& out)
{
    if (r.status != 200) return false;
    try { out = json::parse(r.body); return true; } catch (...) { return false; }
}

json cduEventToReport(const json& ev)
{
    if (!ev.is_object() || !ev.contains("kind") || !ev["kind"].is_string()) return nullptr;
    const std::string kind = ev["kind"];
    if (kind == "leak" && ev.value("detector", "").size() && ev.contains("state") && ev["state"].is_string())
    {
        const std::string s = ev["state"];
        if (s == "OK") return {{"kind", "leak"}, {"name", ev["detector"]}, {"level", "normal"}, {"state", "deasserted"}};
        if (s == "Warning") return {{"kind", "leak"}, {"name", ev["detector"]}, {"level", "warning"}, {"state", "asserted"}};
        if (s == "Critical") return {{"kind", "leak"}, {"name", ev["detector"]}, {"level", "critical"}, {"state", "asserted"}};
    }
    if (kind == "pump" && ev.contains("pump") && ev["pump"].is_string() && ev.contains("state") && ev["state"].is_string())
    {
        const std::string s = ev["state"];
        if (s == "failed") return {{"kind", "pump"}, {"name", ev["pump"]}, {"level", "critical"}, {"state", "asserted"}};
        if (s == "restored") return {{"kind", "pump"}, {"name", ev["pump"]}, {"level", "normal"}, {"state", "deasserted"}};
    }
    return nullptr;
}

static bool writeCursor(const std::string& path, int64_t v)
{
    std::string tmp = path + ".tmp";
    {
        std::ofstream f(tmp, std::ios::trunc);
        if (!f) return false;
        f << v << "\n";
        f.flush();
        if (!f) return false;
    }
    return std::rename(tmp.c_str(), path.c_str()) == 0;
}

static bool readCursor(const std::string& path, int64_t& v)
{
    std::ifstream f(path);
    if (!f) return false;
    std::string s;
    std::getline(f, s);
    try { size_t n = 0; v = std::stoll(s, &n); return n == s.size() && v >= 0; } catch (...) { return false; }
}

PrepareResult prepareBlindWindow(Coordinator& c, Ledger& ledger, const BlindWindowConfig& cfg, const FacilityConfig& fac, const std::string& reason, const HttpFn& http)
{
    PrepareResult r;
    auto d = c.decide("bmc.restart", {{"reason", reason}});
    r.verdict = d.verdict; r.ruleId = d.ruleId; r.text = d.text;
    if (d.verdict != "allow")
    {
        r.detail = "restart not allowed now: " + d.text;
        r.ledgerIndex = ledger.append("blind_window_prepared", {{"allowed", false}, {"reason", reason}, {"rule", d.ruleId}, {"decision", d.ledgerIndex}}).index;
        return r;
    }
    // Order matters: note the cursor first, so nothing that happens after the rack is armed can fall before it.
    json body;
    if (parseBody(http(fac.cduAddress, "GET", "/sim/events?since=" + std::to_string(INT64_C(1) << 60), "", cfg.timeoutMs), body) && body.contains("last_seq") && body["last_seq"].is_number_integer())
        r.cursor = body["last_seq"].get<int64_t>();
    else
        r.detail += "cooling-unit event log could not be read (the catch-up after restart will have no starting point). ";
    if (r.cursor >= 0) r.cursorSaved = writeCursor(cfg.cursorPath, r.cursor);
    if (r.cursor >= 0 && !r.cursorSaved) r.detail += "cursor could not be stored. ";
    json prep = {{"duty", cfg.safeDuty}, {"watchdog_s", cfg.watchdogS}};
    auto pr = http(cfg.thermalAddress, "POST", "/prepare", prep.dump(), cfg.timeoutMs);
    json pj;
    r.thermalArmed = parseBody(pr, pj) && pj.contains("host") && pj["host"].value("armed", false);
    if (!r.thermalArmed) r.detail += "rack did not confirm the safe state and watchdog (" + (pr.error.empty() ? "status " + std::to_string(pr.status) : pr.error) + "). ";
    r.ledgerIndex = ledger.append("blind_window_prepared", {{"allowed", true}, {"reason", reason}, {"rule", d.ruleId}, {"decision", d.ledgerIndex}, {"cursor", r.cursor},
                                                             {"cursor_saved", r.cursorSaved}, {"thermal_armed", r.thermalArmed}, {"duty", cfg.safeDuty}, {"watchdog_s", cfg.watchdogS},
                                                             {"detail", r.detail}}).index;
    return r;
}

CatchUpResult catchUpAfterRestart(Coordinator& c, Ledger& ledger, const BlindWindowConfig& cfg, const FacilityConfig& fac, const HttpFn& http)
{
    CatchUpResult r;
    try
    {
        int64_t from = 0;
        if (!readCursor(cfg.cursorPath, from)) return r; // no cursor: this was not a prepared restart
        r.attempted = true; r.from = from;
        json body;
        auto resp = http(fac.cduAddress, "GET", "/sim/events?since=" + std::to_string(from), "", cfg.timeoutMs);
        if (!parseBody(resp, body) || !body.contains("events") || !body["events"].is_array() || !body.contains("last_seq"))
        {
            r.detail = "cooling-unit event log could not be read (" + (resp.error.empty() ? "status " + std::to_string(resp.status) : resp.error) + "); cursor kept for the next start";
            r.ledgerIndex = ledger.append("blind_window_caught_up", {{"ok", false}, {"from", from}, {"detail", r.detail}}).index;
            return r;
        }
        r.to = body["last_seq"].get<int64_t>();
        bool allOk = true;
        for (const auto& ev : body["events"])
        {
            ++r.events;
            json rep = cduEventToReport(ev);
            if (rep.is_null()) { ++r.handled; continue; } // not a leak/pump change: nothing to respond to
            try { r.responses.push_back(c.onFacility(rep)); ++r.handled; }
            catch (const std::exception& e) { allOk = false; ledger.append("facility_rejected", {{"reason", e.what()}, {"report", rep}}); }
        }
        // The host watchdog is told the BMC is back; failure to say so is recorded, not hidden.
        auto dr = http(cfg.thermalAddress, "POST", "/disarm", "{}", cfg.timeoutMs);
        bool disarmed = dr.status == 200;
        r.ok = allOk;
        r.detail = std::to_string(r.events) + " event(s) from " + std::to_string(from) + " to " + std::to_string(r.to) + (disarmed ? "" : "; host watchdog could not be disarmed");
        r.ledgerIndex = ledger.append("blind_window_caught_up", {{"ok", r.ok}, {"from", from}, {"to", r.to}, {"events", r.events}, {"handled", r.handled}, {"watchdog_disarmed", disarmed}}).index;
        if (r.ok) std::remove(cfg.cursorPath.c_str());
    }
    catch (const std::exception& e) { r.detail = std::string("catch-up failed: ") + e.what(); r.ok = false; }
    return r;
}

} // namespace sentinel
