// main.cpp — the Sentinel Coordinator daemon (BMC only; built with -Ddaemon=enabled).
// Plain English: starts the decision-maker on the BMC's message bus. It watches for new CPER log entries, lets the
// Coordinator judge each one, and answers "may I do this?" questions from other services. Everything it does is
// recorded in the evidence ledger. Not run on the Mac: its logic is unit-tested there; this file is the thin glue.
#include <boost/asio/io_context.hpp>
#include <boost/asio/steady_timer.hpp>
#include <sdbusplus/asio/connection.hpp>
#include <sdbusplus/asio/object_server.hpp>
#include <sdbusplus/bus/match.hpp>

#include <chrono>
#include <ctime>
#include <iostream>
#include <string>
#include <variant>

#include "coordinator.hpp"
#include "cper_summary.hpp"

using namespace sentinel;
using nlohmann::json;

namespace
{
std::string nowIso()
{
    char buf[32];
    std::time_t t = std::time(nullptr);
    std::strftime(buf, sizeof buf, "%Y-%m-%dT%H:%M:%SZ", std::gmtime(&t));
    return buf;
}

using Variant = std::variant<bool, uint8_t, int32_t, uint32_t, int64_t, uint64_t, double, std::string, std::vector<uint8_t>, std::vector<std::string>,
                             std::map<std::string, std::string>, sdbusplus::message::object_path>;
using Props = std::map<std::string, Variant>;
using Interfaces = std::map<std::string, Props>;

constexpr const char* kRaw = "xyz.openbmc_project.Logging.Extension.CPER.Raw";
constexpr const char* kService = "xyz.openbmc_project.Sentinel.Coordinator";
constexpr const char* kPath = "/xyz/openbmc_project/sentinel/coordinator";
constexpr const char* kIface = "xyz.openbmc_project.Sentinel.Coordinator1";
} // namespace

int main(int argc, char** argv)
{
    std::string rulesPath = "/etc/sentinel/rules.json", ledgerPath = "/var/lib/sentinel/ledger.jsonl", keyPath = "/var/lib/sentinel/ledger.key";
    bool debugSubmit = false;
    for (int i = 1; i < argc; ++i)
    {
        std::string a = argv[i];
        if (a == "--rules" && i + 1 < argc) rulesPath = argv[++i];
        else if (a == "--ledger" && i + 1 < argc) ledgerPath = argv[++i];
        else if (a == "--key" && i + 1 < argc) keyPath = argv[++i];
        else if (a == "--debug-submit") debugSubmit = true; // test/demo only: lets a developer inject an event
        else
        {
            std::cerr << "unknown argument " << a << "\n";
            return 2;
        }
    }
    try
    {
        auto key = Ed25519Key::loadOrCreate(keyPath);
        Ledger ledger(ledgerPath, &key, "sentinel-ledger", nowIso);
        Coordinator coord(RuleSet::load(rulesPath), ledger, [] { return static_cast<int64_t>(std::time(nullptr)); });
        ledger.append("daemon_started", {{"rules", rulesPath}, {"entries_on_start", ledger.size()}, {"key", toHex(key.publicKey())}});

        boost::asio::io_context io;
        auto conn = std::make_shared<sdbusplus::asio::connection>(io);
        conn->request_name(kService);
        auto server = sdbusplus::asio::object_server(conn);
        auto iface = server.add_interface(kPath, kIface);

        iface->register_method("Decide", [&](const std::string& action, const std::string& context) {
            json ctx = json::object();
            try { ctx = json::parse(context); } catch (...) { ctx = {{"raw", context}}; }
            auto d = coord.decide(action, ctx);
            return std::make_tuple(d.verdict, d.ruleId, d.text, d.ledgerIndex);
        });
        iface->register_method("Holds", [&] {
            std::vector<std::string> names;
            for (auto& h : coord.holds()) names.push_back(h.name);
            return names;
        });
        iface->register_method("Release", [&](const std::string& hold, const std::string& who) { return coord.release(hold, who); });
        iface->register_method("Checkpoint", [&] { return ledger.checkpoint(); });
        iface->register_method("PublicKey", [&] { return toHex(key.publicKey()); });
        iface->register_method("LedgerPath", [&] { return ledgerPath; });
        if (debugSubmit)
        {
            iface->register_method("SubmitEvent", [&](const std::string& eventJson) {
                auto r = coord.onCperEvent(json::parse(eventJson));
                return std::make_tuple(r.recommendation, r.ruleId, r.text, r.holdName, r.ledgerVerdict);
            });
        }
        iface->initialize();

        // New CPER log entries: the logging service announces them with InterfacesAdded; the Raw extension carries the bytes.
        auto match = std::make_unique<sdbusplus::bus::match_t>(
            static_cast<sdbusplus::bus_t&>(*conn), sdbusplus::bus::match::rules::interfacesAdded("/xyz/openbmc_project/logging"),
            [&](sdbusplus::message_t& m) {
                try
                {
                    sdbusplus::message::object_path path;
                    Interfaces ifs;
                    m.read(path, ifs);
                    auto it = ifs.find(kRaw);
                    if (it == ifs.end()) return;
                    auto d = it->second.find("Data");
                    if (d == it->second.end()) return;
                    const auto& bytes = std::get<std::vector<uint8_t>>(d->second);
                    json ev = summariseCper(bytes);
                    ev["log_entry"] = path.str;
                    coord.onCperEvent(ev);
                }
                catch (const std::exception& e)
                {
                    // A malformed or unexpected record must never take the Coordinator down; record the refusal.
                    ledger.append("cper_rejected", {{"reason", e.what()}});
                }
            });

        io.run();
    }
    catch (const std::exception& e)
    {
        std::cerr << "sentinel-coordinator: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
