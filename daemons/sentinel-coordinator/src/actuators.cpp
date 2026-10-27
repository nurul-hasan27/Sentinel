#include "actuators.hpp"

#include <cmath>
#include <fstream>
#include <stdexcept>

#include "http_client.hpp"

namespace sentinel
{

using nlohmann::json;

FacilityConfig FacilityConfig::load(const std::string& path)
{
    FacilityConfig c;
    std::ifstream in(path);
    if (!in) return c;
    json j;
    try { j = json::parse(in); }
    catch (const json::parse_error& e) { throw std::invalid_argument(std::string("facility config is not valid JSON: ") + e.what()); }
    c.cduAddress = j.value("cdu_address", c.cduAddress);
    c.valvePath = j.value("valve_path", c.valvePath);
    c.timeoutMs = j.value("timeout_ms", c.timeoutMs);
    c.pumpsPath = j.value("pumps_path", c.pumpsPath);
    c.pollTimeoutMs = j.value("poll_timeout_ms", c.pollTimeoutMs);
    c.powerAddress = j.value("power_address", c.powerAddress);
    c.powerPath = j.value("power_path", c.powerPath);
    c.powerCapPct = j.value("power_cap_pct", c.powerCapPct);
    c.powerReleasePct = j.value("power_release_pct", c.powerReleasePct);
    c.powerReleaseHoldS = j.value("power_release_hold_s", c.powerReleaseHoldS);
    if (c.powerCapPct < 10 || c.powerCapPct > 100) throw std::invalid_argument("facility config: power_cap_pct must be 10..100");
    if (c.powerReleasePct < 10 || c.powerReleasePct >= c.powerCapPct) throw std::invalid_argument("facility config: power_release_pct must be 10 and below power_cap_pct");
    return c;
}

std::map<std::string, std::string> readPumps(const FacilityConfig& cfg, std::string& error)
{
    std::map<std::string, std::string> out;
    error.clear();
    auto col = httpRequest(cfg.cduAddress, "GET", cfg.pumpsPath, "", cfg.pollTimeoutMs);
    if (col.status != 200) { error = col.error.empty() ? "pump list: HTTP " + std::to_string(col.status) : col.error; return {}; }
    try
    {
        for (const auto& m : json::parse(col.body).at("Members"))
        {
            std::string uri = m.at("@odata.id").get<std::string>();
            auto r = httpRequest(cfg.cduAddress, "GET", uri, "", cfg.pollTimeoutMs);
            if (r.status != 200) { error = "pump " + uri + ": " + (r.error.empty() ? "HTTP " + std::to_string(r.status) : r.error); return {}; }
            out[uri.substr(uri.find_last_of('/') + 1)] = json::parse(r.body).at("Status").at("Health").get<std::string>();
        }
    }
    catch (const json::exception& e) { error = std::string("pump data not understood: ") + e.what(); return {}; }
    return out;
}

PowerReading readPower(const FacilityConfig& cfg, std::string& error)
{
    error.clear();
    auto r = httpRequest(cfg.powerAddress, "GET", cfg.powerPath, "", cfg.pollTimeoutMs);
    if (r.status != 200) { error = r.error.empty() ? "power model: HTTP " + std::to_string(r.status) : r.error; return {}; }
    try
    {
        const json pc = json::parse(r.body).at("PowerControl").at(0);
        PowerReading p;
        p.powerW = pc.at("PowerConsumedWatts").get<double>();
        p.budgetW = pc.at("PowerAllocatedWatts").get<double>();
        const json& lim = pc.at("PowerLimit").at("LimitInWatts");
        p.capW = lim.is_number() ? lim.get<double>() : -1;
        const json& o = pc.at("Oem").at("Sentinel");
        p.demandW = o.at("DemandWatts").get<double>();
        p.energyJ = o.at("EnergyJoules").get<double>();
        if (p.budgetW <= 0) { error = "power model reports no budget"; return {}; }
        return p;
    }
    catch (const json::exception& e) { error = std::string("power data not understood: ") + e.what(); return {}; }
}

ActuationResult setPowerCap(const FacilityConfig& cfg, double watts)
{
    json body = {{"PowerControl", json::array({{{"PowerLimit", {{"LimitInWatts", watts > 0 ? json(watts) : json(nullptr)}}}}})}};
    auto p = httpRequest(cfg.powerAddress, "PATCH", cfg.powerPath, body.dump(), cfg.timeoutMs);
    if (p.status == 0) return {false, "power model unreachable at " + cfg.powerAddress + ": " + p.error};
    if (p.status / 100 != 2) return {false, "power model refused the request (HTTP " + std::to_string(p.status) + ")"};
    std::string err;
    auto back = readPower(cfg, err);
    if (!err.empty()) return {false, "cap was accepted but the read-back failed (" + err + ")"};
    if (watts > 0)
    {
        if (back.capW > 0 && std::abs(back.capW - watts) < 0.5) return {true, "cap confirmed by read-back: " + std::to_string(static_cast<int>(back.capW)) + " W"};
        return {false, "cap read-back does not show the new limit (wanted " + std::to_string(static_cast<int>(watts)) + " W, model says " + (back.capW > 0 ? std::to_string(static_cast<int>(back.capW)) + " W" : std::string("no cap")) + ")"};
    }
    if (back.capW < 0) return {true, "cap removal confirmed by read-back"};
    return {false, "cap read-back still shows a limit of " + std::to_string(static_cast<int>(back.capW)) + " W"};
}

ActuationResult closeValve(const FacilityConfig& cfg)
{
    auto p = httpRequest(cfg.cduAddress, "PATCH", cfg.valvePath, R"({"SetPoint":0})", cfg.timeoutMs);
    if (p.status == 0) return {false, "cooling unit unreachable at " + cfg.cduAddress + ": " + p.error};
    if (p.status / 100 != 2) return {false, "cooling unit refused the request (HTTP " + std::to_string(p.status) + ")"};
    auto g = httpRequest(cfg.cduAddress, "GET", cfg.valvePath, "", cfg.timeoutMs);
    if (g.status != 200) return {false, "valve close was accepted but the read-back failed (" + (g.error.empty() ? "HTTP " + std::to_string(g.status) : g.error) + ")"};
    try
    {
        auto v = json::parse(g.body);
        if (v.contains("SetPoint") && v["SetPoint"].is_number() && v["SetPoint"].get<double>() == 0.0) return {true, "valve confirmed closed by read-back (SetPoint 0)"};
        return {false, "valve read-back says it is not closed: " + v.value("SetPoint", json()).dump()};
    }
    catch (const json::exception& e) { return {false, std::string("valve read-back was not understood: ") + e.what()}; }
}

} // namespace sentinel
