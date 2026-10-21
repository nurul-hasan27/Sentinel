#include "actuators.hpp"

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
