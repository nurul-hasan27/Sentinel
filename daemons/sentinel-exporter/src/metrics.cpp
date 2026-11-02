#include "metrics.hpp"

#include <algorithm>
#include <fstream>
#include <sstream>

#include "http_client.hpp"

namespace sentinel
{

using nlohmann::json;

std::string escapeLabel(const std::string& v)
{
    std::string o;
    for (char c : v)
    {
        if (c == '\\') o += "\\\\";
        else if (c == '"') o += "\\\"";
        else if (c == '\n') o += "\\n";
        else o += c;
    }
    return o;
}

LedgerFacts scanLedger(const std::filesystem::path& file)
{
    LedgerFacts f;
    std::ifstream in(file);
    std::string line;
    std::vector<std::string> open;
    while (std::getline(in, line))
    {
        if (line.empty()) continue;
        json j = json::parse(line, nullptr, false);
        if (!j.is_object() || !j.contains("type") || !j["type"].is_string() || !j.contains("body") || !j["body"].is_object())
        {
            ++f.unreadable;
            continue;
        }
        ++f.entries;
        const std::string type = j["type"];
        const json& b = j["body"];
        if (j.contains("index") && j["index"].is_number_unsigned()) f.lastIndex = j["index"];
        ++f.byType[type];
        if (type == "decision") ++f.decisions[b.value("verdict", "unknown")];
        else if (type == "facility_received") ++f.facilityReports[b.value("kind", "?") + "|" + b.value("level", "?") + "|" + b.value("state", "?")];
        else if (type == "actuation") ++f.actuations[b.value("step", "?") + "|" + (b.value("ok", false) ? "true" : "false")];
        else if (type == "escalation") ++f.escalations;
        else if (type == "peer_takeover") ++f.takeovers;
        else if (type == "hold_inherited" || type == "hold_set")
        {
            if (type == "hold_inherited") ++f.inherited;
            std::string h = b.value("hold", "");
            if (!h.empty() && std::find(open.begin(), open.end(), h) == open.end()) open.push_back(h);
        }
        else if (type == "hold_released") open.erase(std::remove(open.begin(), open.end(), b.value("hold", "")), open.end());
        else if (type == "witness_reachable") f.witnessState = "ok";
        else if (type == "witness_unreachable") f.witnessState = "unreachable";
        else if (type == "witness_alarm") f.witnessState = "alarm";
    }
    f.openHolds = open;
    return f;
}

FacilityReadings readFacility(const FacilityConfig& cfg)
{
    FacilityReadings f;
    std::string err;
    auto pumps = readPumps(cfg, err);
    f.cduReachable = err.empty();
    for (auto& [id, health] : pumps) f.pumpsOk[id] = health == "OK";
    if (f.cduReachable)
    {
        auto g = httpRequest(cfg.cduAddress, "GET", cfg.valvePath, "", cfg.pollTimeoutMs);
        if (g.status == 200)
        {
            json v = json::parse(g.body, nullptr, false);
            if (v.is_object() && v.contains("SetPoint") && v["SetPoint"].is_number()) f.valveSetpoint = v["SetPoint"].get<double>();
        }
    }
    f.power = readPower(cfg, err);
    f.powerReachable = err.empty();
    return f;
}

namespace
{
void family(std::ostringstream& o, const std::string& name, const std::string& type, const std::string& help, const std::string& unit = "")
{
    o << "# TYPE " << name << " " << type << "\n";
    if (!unit.empty()) o << "# UNIT " << name << " " << unit << "\n";
    o << "# HELP " << name << " " << help << "\n";
}
std::string num(double v)
{
    std::ostringstream s;
    s << v;
    return s.str();
}
std::string split(const std::string& s, size_t idx)
{
    size_t from = 0;
    for (size_t i = 0; i < idx; ++i) from = s.find('|', from) + 1;
    size_t to = s.find('|', from);
    return s.substr(from, to == std::string::npos ? std::string::npos : to - from);
}
} // namespace

std::string renderMetrics(const LedgerFacts& l, const FacilityReadings& f, double scrapeSeconds)
{
    std::ostringstream o;
    family(o, "sentinel_ledger_entries", "gauge", "Lines in the Coordinator's evidence ledger (read as written, not verified here).");
    o << "sentinel_ledger_entries " << l.entries << "\n";
    family(o, "sentinel_ledger_unreadable_lines", "gauge", "Ledger lines that could not be read as JSON.");
    o << "sentinel_ledger_unreadable_lines " << l.unreadable << "\n";
    // A label-indexed family is written only when it has samples: OpenMetrics 1.0 allows an empty family, but the prometheus/OpenMetrics
    // validator refuses one that is followed by another family (P09 DEVIATIONS 14, found 2026-11-02). sentinel_decisions always lists the
    // three verdicts so the family metrics-check expects is never empty.
    if (!l.byType.empty()) family(o, "sentinel_ledger_entry", "counter", "Ledger lines by entry type.");
    for (auto& [t, n] : l.byType) o << "sentinel_ledger_entry_total{type=\"" << escapeLabel(t) << "\"} " << n << "\n";
    family(o, "sentinel_decisions", "counter", "Coordinator decisions by verdict.");
    std::map<std::string, size_t> verdicts{{"allow", 0}, {"defer", 0}, {"deny", 0}};
    for (auto& [v, n] : l.decisions) verdicts[v] = n;
    for (auto& [v, n] : verdicts) o << "sentinel_decisions_total{verdict=\"" << escapeLabel(v) << "\"} " << n << "\n";
    family(o, "sentinel_holds_open", "gauge", "Safety holds that are open now.");
    o << "sentinel_holds_open " << l.openHolds.size() << "\n";
    if (!l.openHolds.empty()) family(o, "sentinel_hold_open", "gauge", "1 for each open safety hold, labelled by name.");
    for (auto& h : l.openHolds) o << "sentinel_hold_open{hold=\"" << escapeLabel(h) << "\"} 1\n";
    if (!l.facilityReports.empty()) family(o, "sentinel_facility_reports", "counter", "Facility reports (leak, pump, power) by kind, level and state.");
    for (auto& [k, n] : l.facilityReports)
        o << "sentinel_facility_reports_total{kind=\"" << escapeLabel(split(k, 0)) << "\",level=\"" << escapeLabel(split(k, 1)) << "\",state=\"" << escapeLabel(split(k, 2)) << "\"} " << n << "\n";
    if (!l.actuations.empty()) family(o, "sentinel_actuations", "counter", "Safety steps taken (close valve, set power cap, ...) by step and whether the read-back confirmed them.");
    for (auto& [k, n] : l.actuations) o << "sentinel_actuations_total{step=\"" << escapeLabel(split(k, 0)) << "\",ok=\"" << escapeLabel(split(k, 1)) << "\"} " << n << "\n";
    family(o, "sentinel_escalations", "counter", "Failed safety steps that asked a person to act.");
    o << "sentinel_escalations_total " << l.escalations << "\n";
    family(o, "sentinel_peer_takeovers", "counter", "Times this BMC took over from its partner (pair prototype).");
    o << "sentinel_peer_takeovers_total " << l.takeovers << "\n";
    family(o, "sentinel_witness_state", "gauge", "State of the off-box ledger witness from the last witness entry: 1 for the current state.");
    for (const char* s : {"none", "ok", "unreachable", "alarm"}) o << "sentinel_witness_state{state=\"" << s << "\"} " << (l.witnessState == s ? 1 : 0) << "\n";

    family(o, "sentinel_cdu_reachable", "gauge", "1 if the cooling unit answered this scrape.");
    o << "sentinel_cdu_reachable " << (f.cduReachable ? 1 : 0) << "\n";
    if (f.cduReachable)
    {
        if (!f.pumpsOk.empty()) family(o, "sentinel_pump_ok", "gauge", "1 if the pump's health is OK.");
        for (auto& [id, ok] : f.pumpsOk) o << "sentinel_pump_ok{pump=\"" << escapeLabel(id) << "\"} " << (ok ? 1 : 0) << "\n";
        if (f.valveSetpoint)
        {
            family(o, "sentinel_valve_setpoint_percent", "gauge", "Primary coolant valve set point (100 = open, 0 = closed).");
            o << "sentinel_valve_setpoint_percent " << num(*f.valveSetpoint) << "\n";
        }
    }
    family(o, "sentinel_power_model_reachable", "gauge", "1 if the rack power model answered this scrape.");
    o << "sentinel_power_model_reachable " << (f.powerReachable ? 1 : 0) << "\n";
    if (f.powerReachable)
    {
        family(o, "sentinel_power_watts", "gauge", "Rack power draw (emulated model).", "watts");
        o << "sentinel_power_watts " << num(f.power.powerW) << "\n";
        family(o, "sentinel_power_demand_watts", "gauge", "Power the rack's workload wants to draw (emulated model).", "watts");
        o << "sentinel_power_demand_watts " << num(f.power.demandW) << "\n";
        family(o, "sentinel_power_budget_watts", "gauge", "Rack power budget (emulated model).", "watts");
        o << "sentinel_power_budget_watts " << num(f.power.budgetW) << "\n";
        if (f.power.capW > 0)
        {
            family(o, "sentinel_power_cap_watts", "gauge", "Power cap in force; absent when there is none.", "watts");
            o << "sentinel_power_cap_watts " << num(f.power.capW) << "\n";
        }
        family(o, "sentinel_power_energy_joules", "counter", "Energy used by the rack since the model started (emulated model).", "joules");
        o << "sentinel_power_energy_joules_total " << num(f.power.energyJ) << "\n";
    }
    family(o, "sentinel_exporter_scrape_duration_seconds", "gauge", "Time this exporter needed to read everything for this page.", "seconds");
    o << "sentinel_exporter_scrape_duration_seconds " << num(scrapeSeconds) << "\n";
    o << "# EOF\n";
    return o.str();
}

} // namespace sentinel
