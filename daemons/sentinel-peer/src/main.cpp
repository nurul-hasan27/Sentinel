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
            if (target == "/peer/heartbeat")
            {
                std::lock_guard<std::mutex> lock(mu);
                json j = snapshot();
                return {200, json{{"id", j["id"]}, {"role", j["role"]}, {"epoch", j["epoch"]}, {"ledger_size", j["ledger_size"]}}.dump()};
            }
            if (target == "/peer/state")
            {
                std::lock_guard<std::mutex> lock(mu);
                return {200, snapshot().dump()};
            }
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
                return {200, readLedgerLines(cfg.ledger, from, max).dump()}; // reads the Coordinator's file only: no shared state, no lock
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
            json meta;
            uint64_t epochNow;
            size_t copySize;
            {
                std::lock_guard<std::mutex> lock(mu);
                for (auto& h : copy.openHolds()) holds.push_back({{"hold", h.hold}, {"text", h.text}, {"peer_index", h.peerIndex}});
                epochNow = machine.epoch();
                copySize = copy.size();
                meta = {{"reason", reason}, {"id", cfg.id}, {"epoch", epochNow}, {"peer_ledger_size", copySize}, {"peer_ledger_head", copy.headHash()}};
            }
            size_t n = 0;
            try { n = inheritHolds(meta, holds); } // bus call, no lock held
            catch (const std::exception& e)
            {
                std::lock_guard<std::mutex> lock(mu);
                lastError = std::string("InheritHolds failed: ") + e.what();
                say(lastError);
            }
            say("TOOK OVER epoch=" + std::to_string(epochNow) + " reason=" + reason + " holds_inherited=" + std::to_string(n) + " of " + std::to_string(holds.size()) + " copy_size=" + std::to_string(copySize));
        };

        // StartFailover(force): a Passive takes over now (planned hand-over); the old Active steps down when it hears the higher epoch.
        auto fo = objects.add_interface(kPath, kFailover);
        fo->register_method("StartFailover", [&](bool) {
            bool forced;
            {
                std::lock_guard<std::mutex> lock(mu);
                forced = machine.forceTakeover();
                if (forced) save();
            }
            if (forced)
            {
                takeOver("start-failover");
                std::lock_guard<std::mutex> lock(mu);
                publish();
            }
            else
                say("StartFailover ignored: this BMC is already Active");
        });
        fo->initialize();

        // The lock `mu` protects the machine, the ledger copy and the status for the HTTP thread. It is never held across a network or bus call: two BMCs that each
        // waited for the other while holding their lock would stall each other's answers until the time-outs (found in the first E25 runs: takeover took 3 s too long).
        int64_t lastBeat = 0;
        auto timer = std::make_shared<boost::asio::steady_timer>(io);
        std::function<void()> step = [&] {
            int64_t t = nowMs();
            PeerOutput out;
            bool wasImminent, imminentNow;
            Role before;
            {
                std::lock_guard<std::mutex> lock(mu);
                before = machine.role();
                wasImminent = machine.failoverImminent();
            }
            if (t - lastBeat >= 1000)
            {
                lastBeat = t;
                auto r = httpRequest(cfg.peer, "GET", "/peer/heartbeat", "", 700); // no lock held
                if (r.status == 200)
                {
                    try
                    {
                        Heartbeat hb = Heartbeat::fromJson(json::parse(r.body));
                        size_t have;
                        {
                            std::lock_guard<std::mutex> lock(mu);
                            out = machine.onHeartbeat(nowMs(), hb);
                            have = copy.size();
                            status.erase("last_heartbeat_error");
                        }
                        if (hb.role == Role::Active && before == Role::Passive && !out.demoted)
                        {
                            auto l = httpRequest(cfg.peer, "GET", "/peer/ledger?from=" + std::to_string(have) + "&max=200", "", 1500); // no lock held
                            if (l.status == 200)
                            {
                                try
                                {
                                    json entries = json::parse(l.body).at("entries");
                                    std::lock_guard<std::mutex> lock(mu);
                                    copy.append(entries);
                                    lastError.clear();
                                }
                                catch (const std::exception& e)
                                {
                                    std::lock_guard<std::mutex> lock(mu);
                                    lastError = std::string("ledger copy refused: ") + e.what();
                                    say(lastError);
                                }
                            }
                        }
                    }
                    catch (const std::exception& e)
                    {
                        std::lock_guard<std::mutex> lock(mu);
                        lastError = std::string("bad heartbeat: ") + e.what();
                        say(lastError);
                    }
                }
                else
                {
                    std::lock_guard<std::mutex> lock(mu);
                    status["last_heartbeat_error"] = r.error.empty() ? ("http " + std::to_string(r.status)) : r.error;
                }
            }
            PeerOutput o2;
            {
                std::lock_guard<std::mutex> lock(mu);
                o2 = machine.tick(nowMs());
                imminentNow = machine.failoverImminent();
                if (o2.tookOver || out.demoted) save();
            }
            if (o2.tookOver) takeOver("partner-silent"); // bus call, no lock held
            if (out.demoted)
            {
                std::lock_guard<std::mutex> lock(mu);
                say("DEMOTED: the partner is Active with epoch " + std::to_string(machine.epoch()) + "; this BMC is Passive now");
            }
            if (!wasImminent && imminentNow) say("FAILOVER IMMINENT: partner silent for " + std::to_string(cfg.times.missedMs) + " ms");
            if (wasImminent && !imminentNow && !o2.tookOver) say("failover cancelled: the partner answered again");
            {
                std::lock_guard<std::mutex> lock(mu);
                publish();
            }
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
