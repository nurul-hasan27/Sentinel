// main.cpp — sentinel-peer, the two-BMC failover prototype (BMC only; built with -Ddaemon=enabled).
// Plain English: starts the "pair" service on a BMC. Each BMC tells its partner every second whether it is in charge, and the one that is not in charge
// keeps a checked copy of the other's ledger. If the one in charge goes silent it takes over and keeps the safety holds that were open.
// Needs /etc/sentinel/peer.conf (role, id, partner address); without it the service says so and exits cleanly (disabled).
// Prototype, not IBM RBMC; emulated, not real hardware. Docs: docs/adr/0041-peer-failover-prototype.md, blocks/scale/failover-check/README.md.
#include <boost/asio/io_context.hpp>
#include <boost/asio/steady_timer.hpp>
#include <sdbusplus/asio/connection.hpp>
#include <sdbusplus/asio/object_server.hpp>

#include <chrono>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <mutex>
#include <sstream>

#include "http_client.hpp"
#include "http_server.hpp"
#include "peer.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

namespace
{
constexpr const char* kService = "xyz.openbmc_project.Sentinel.Peer";
constexpr const char* kPath = "/xyz/openbmc_project/state/bmc/redundancy";
constexpr const char* kRedundancy = "xyz.openbmc_project.State.BMC.Redundancy";
constexpr const char* kFailover = "xyz.openbmc_project.Control.Failover";
constexpr const char* kRoleActive = "xyz.openbmc_project.State.BMC.Role.Active";
constexpr const char* kRolePassive = "xyz.openbmc_project.State.BMC.Role.Passive";

struct Config
{
    std::string id, peer, bind = "0.0.0.0";
    Role role = Role::Passive;
    int port = 8090;
    PeerTimes times;
    std::string ledger = "/var/lib/sentinel/ledger.jsonl", copy = "/var/lib/sentinel/peer-ledger.jsonl", state = "/var/lib/sentinel/peer-state.json";
};

bool loadConfig(const std::string& path, Config& c)
{
    std::ifstream in(path);
    if (!in) return false;
    std::string line;
    while (std::getline(in, line))
    {
        auto eq = line.find('=');
        if (eq == std::string::npos || line[0] == '#') continue;
        std::string k = line.substr(0, eq), v = line.substr(eq + 1);
        if (k == "id") c.id = v;
        else if (k == "role") c.role = parseRole(v);
        else if (k == "peer") c.peer = v;
        else if (k == "bind") c.bind = v;
        else if (k == "port") c.port = std::stoi(v);
        else if (k == "missed_ms") c.times.missedMs = std::stoll(v);
        else if (k == "imminent_ms") c.times.imminentMs = std::stoll(v);
        else if (k == "startup_wait_ms") c.times.startupWaitMs = std::stoll(v);
        else if (k == "ledger") c.ledger = v;
        else if (k == "copy") c.copy = v;
        else if (k == "state") c.state = v;
    }
    return !c.id.empty() && !c.peer.empty();
}

int64_t nowMs() { return std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count(); }

void say(const std::string& line) { std::cerr << "peer: " << line << std::endl; } // stderr goes to the journal

// Tells the Coordinator which holds to keep. A separate bus connection: the blocking call must not re-enter this daemon's own message handling.
size_t inheritHolds(const json& meta, const json& holds)
{
    auto bus = sdbusplus::bus::new_default();
    auto m = bus.new_method_call("xyz.openbmc_project.Sentinel.Coordinator", "/xyz/openbmc_project/sentinel/coordinator", "xyz.openbmc_project.Sentinel.Coordinator1", "InheritHolds");
    m.append(meta.dump(), holds.dump());
    auto reply = bus.call(m, 10'000'000);
    uint64_t n = 0;
    reply.read(n);
    return static_cast<size_t>(n);
}
} // namespace

int main(int argc, char** argv)
{
    std::string confPath = "/etc/sentinel/peer.conf";
    for (int i = 1; i + 1 < argc; i += 2)
        if (std::string(argv[i]) == "--config") confPath = argv[i + 1];
    Config cfg;
    try
    {
        if (!loadConfig(confPath, cfg))
        {
            say("no usable " + confPath + " (needs id= and peer=): pair service disabled");
            return 0;
        }
        uint64_t epoch = 1;
        Role role = cfg.role;
        std::error_code ec;
        if (fs::exists(cfg.state, ec)) // a restart after a takeover or a demotion keeps what it was
        {
            std::ifstream s(cfg.state);
            json j = json::parse(s, nullptr, false);
            if (j.is_object() && j.contains("role") && j.contains("epoch")) { role = parseRole(j["role"]); epoch = j["epoch"]; }
        }
        PeerMachine machine(cfg.id, role, epoch, cfg.times, nowMs());
        PeerLedgerCopy copy(cfg.copy);
        std::mutex mu;
        json status = json::object();
        std::string lastError;
        auto snapshot = [&] {
            json j = Heartbeat{cfg.id, machine.role(), machine.epoch(), 0}.toJson();
            j["ledger_size"] = readLedgerLines(cfg.ledger, 0, 0)["size"];
            j["imminent"] = machine.failoverImminent();
            j["copy_size"] = copy.size();
            j["last_error"] = lastError;
            j["status"] = status;
            return j;
        };
        HttpServer server;
        server.start(cfg.bind, cfg.port, [&](const std::string& target) -> std::pair<int, std::string> {
            std::lock_guard<std::mutex> lock(mu);
            if (target == "/peer/heartbeat") { json j = snapshot(); return {200, json{{"id", j["id"]}, {"role", j["role"]}, {"epoch", j["epoch"]}, {"ledger_size", j["ledger_size"]}}.dump()}; }
            if (target == "/peer/state") return {200, snapshot().dump()};
            if (target.rfind("/peer/ledger", 0) == 0)
            {
                size_t from = 0, max = 200;
                auto q = target.find('?');
                if (q != std::string::npos)
                {
                    std::stringstream ss(target.substr(q + 1));
                    std::string kv;
                    while (std::getline(ss, kv, '&'))
                    {
                        if (kv.rfind("from=", 0) == 0) from = std::stoul(kv.substr(5));
                        if (kv.rfind("max=", 0) == 0) max = std::min<size_t>(500, std::stoul(kv.substr(4)));
                    }
                }
                return {200, readLedgerLines(cfg.ledger, from, max).dump()};
            }
            return {404, "{}"};
        });
        say("started id=" + cfg.id + " role=" + roleName(role) + " epoch=" + std::to_string(epoch) + " listening " + cfg.bind + ":" + std::to_string(server.port()) + " partner " + cfg.peer);

        boost::asio::io_context io;
        auto conn = std::make_shared<sdbusplus::asio::connection>(io);
        conn->request_name(kService);
        auto objects = sdbusplus::asio::object_server(conn);
        auto red = objects.add_interface(kPath, kRedundancy);
        red->register_property("Role", std::string(role == Role::Active ? kRoleActive : kRolePassive));
        red->register_property("RedundancyEnabled", true);
        red->register_property("FailoverImminent", false);
        red->register_property("FailoverInProgress", false);
        red->initialize();

        auto save = [&] {
            std::ofstream s(cfg.state);
            s << json{{"role", roleName(machine.role())}, {"epoch", machine.epoch()}}.dump();
        };
        auto publish = [&] {
            red->set_property("Role", std::string(machine.role() == Role::Active ? kRoleActive : kRolePassive));
            red->set_property("FailoverImminent", machine.failoverImminent());
        };
        auto takeOver = [&](const std::string& reason) {
            auto holds = json::array();
            for (auto& h : copy.openHolds()) holds.push_back({{"hold", h.hold}, {"text", h.text}, {"peer_index", h.peerIndex}});
            json meta = {{"reason", reason}, {"id", cfg.id}, {"epoch", machine.epoch()}, {"peer_ledger_size", copy.size()}, {"peer_ledger_head", copy.headHash()}};
            size_t n = 0;
            try { n = inheritHolds(meta, holds); }
            catch (const std::exception& e) { lastError = std::string("InheritHolds failed: ") + e.what(); say(lastError); }
            say("TOOK OVER epoch=" + std::to_string(machine.epoch()) + " reason=" + reason + " holds_inherited=" + std::to_string(n) + " of " + std::to_string(holds.size()) + " copy_size=" + std::to_string(copy.size()));
        };

        // StartFailover(force): a Passive takes over now (planned hand-over); the old Active steps down when it hears the higher epoch.
        auto fo = objects.add_interface(kPath, kFailover);
        fo->register_method("StartFailover", [&](bool) {
            std::lock_guard<std::mutex> lock(mu);
            if (machine.forceTakeover())
            {
                save();
                takeOver("start-failover");
                publish();
            }
            else
                say("StartFailover ignored: this BMC is already Active");
        });
        fo->initialize();

        int64_t lastBeat = 0;
        auto timer = std::make_shared<boost::asio::steady_timer>(io);
        std::function<void()> step = [&] {
            std::lock_guard<std::mutex> lock(mu);
            int64_t t = nowMs();
            Role before = machine.role();
            bool wasImminent = machine.failoverImminent();
            PeerOutput out;
            if (t - lastBeat >= 1000)
            {
                lastBeat = t;
                auto r = httpRequest(cfg.peer, "GET", "/peer/heartbeat", "", 700);
                if (r.status == 200)
                {
                    try
                    {
                        Heartbeat hb = Heartbeat::fromJson(json::parse(r.body));
                        out = machine.onHeartbeat(nowMs(), hb);
                        if (machine.role() == Role::Passive && hb.role == Role::Active)
                        {
                            auto l = httpRequest(cfg.peer, "GET", "/peer/ledger?from=" + std::to_string(copy.size()) + "&max=200", "", 1500);
                            if (l.status == 200)
                            {
                                try { copy.append(json::parse(l.body).at("entries")); lastError.clear(); }
                                catch (const std::exception& e) { lastError = std::string("ledger copy refused: ") + e.what(); say(lastError); }
                            }
                        }
                    }
                    catch (const std::exception& e) { lastError = std::string("bad heartbeat: ") + e.what(); say(lastError); }
                }
                else
                    status["last_heartbeat_error"] = r.error.empty() ? ("http " + std::to_string(r.status)) : r.error;
            }
            PeerOutput o2 = machine.tick(nowMs());
            if (o2.tookOver) { save(); takeOver("partner-silent"); }
            if (out.demoted) { save(); say("DEMOTED: the partner is Active with epoch " + std::to_string(machine.epoch()) + "; this BMC is Passive now"); }
            if (!wasImminent && machine.failoverImminent()) say("FAILOVER IMMINENT: partner silent for " + std::to_string(cfg.times.missedMs) + " ms");
            if (wasImminent && !machine.failoverImminent() && machine.role() == before) say("failover cancelled: the partner answered again");
            publish();
            timer->expires_after(std::chrono::milliseconds(500));
            timer->async_wait([&](const boost::system::error_code& ec) { if (!ec) step(); });
        };
        step();
        io.run();
    }
    catch (const std::exception& e)
    {
        std::cerr << "peer: fatal: " << e.what() << std::endl;
        return 1;
    }
    return 0;
}
