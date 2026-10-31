// witness.cpp — see witness.hpp. Docs: docs/adr/0037-ledger-witness-and-checkpoints.md.
#include "witness.hpp"

#include <algorithm>
#include <fstream>

namespace sentinel
{

using nlohmann::json;

WitnessConfig loadWitnessConfig(const std::string& path)
{
    WitnessConfig c;
    std::ifstream in(path);
    std::string line;
    while (std::getline(in, line))
    {
        auto eq = line.find('=');
        if (eq == std::string::npos || line.empty() || line[0] == '#') continue;
        std::string k = line.substr(0, eq), v = line.substr(eq + 1);
        while (!v.empty() && (v.back() == '\r' || v.back() == ' ')) v.pop_back();
        try
        {
            if (k == "witness") c.hostPort = v;
            else if (k == "interval_s") c.intervalSeconds = std::clamp(std::stoi(v), 1, 3600);
        }
        catch (...) {}
    }
    return c;
}

WitnessClient::WitnessClient(WitnessConfig cfg, WitnessTransport transport) : cfg_(std::move(cfg)), transport_(std::move(transport))
{
    if (!transport_)
    {
        transport_ = [this](const std::string& method, const std::string& path, const std::string& body) { return httpRequest(cfg_.hostPort, method, path, body, cfg_.timeoutMs); };
    }
}

WitnessResult WitnessClient::tick(const Ledger& ledger)
{
    WitnessResult r;
    if (cfg_.hostPort.empty()) return r;
    try
    {
        if (known_ < 0)
        {
            auto st = transport_("GET", "/state", "");
            if (st.status != 200) { r.status = WitnessStatus::Unreachable; r.detail = st.error.empty() ? "witness answered " + std::to_string(st.status) : st.error; return r; }
            known_ = static_cast<long long>(json::parse(st.body).at("size").get<size_t>());
        }
        size_t have = static_cast<size_t>(known_), local = ledger.size();
        size_t to = std::min(local, have + 500);
        if (have > local) to = local; // the BMC's ledger is SHORTER than what the witness holds: say so (the witness raises the alarm), send no lines
        json lines = json::array();
        if (to > have)
            for (size_t i = have; i < to; ++i) lines.push_back(ledger.entries()[i].toJson());
        json req = {{"origin", "sentinel-ledger"}, {"note", ledger.signedNoteFor(to)}, {"from_size", have}, {"entries", lines}};
        auto resp = transport_("POST", "/submit", req.dump());
        if (resp.status == 0) { r.status = WitnessStatus::Unreachable; r.detail = resp.error; known_ = -1; return r; }
        json body = json::parse(resp.body.empty() ? "{}" : resp.body);
        if (resp.status == 200)
        {
            known_ = static_cast<long long>(body.at("size").get<size_t>());
            r.status = WitnessStatus::Ok; r.witnessSize = static_cast<size_t>(known_);
            return r;
        }
        if (resp.status == 409) { known_ = -1; r.status = WitnessStatus::Need; r.detail = "the witness asked for lines from another position"; return r; }
        if (resp.status == 422) { r.status = WitnessStatus::Tamper; r.detail = body.value("reason", "the witness refused the ledger"); r.witnessSize = static_cast<size_t>(std::max<long long>(known_, 0)); return r; }
        r.status = WitnessStatus::Error; r.detail = "witness answered " + std::to_string(resp.status);
    }
    catch (const std::exception& e)
    {
        r.status = WitnessStatus::Error; r.detail = e.what(); known_ = -1;
    }
    return r;
}

} // namespace sentinel
