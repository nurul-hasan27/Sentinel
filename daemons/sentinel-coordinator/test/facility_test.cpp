#include <gtest/gtest.h>
#include "ledger_helper.hpp"

#include <arpa/inet.h>
#include <netinet/in.h>
#include <poll.h>
#include <sys/socket.h>
#include <unistd.h>

#include <atomic>
#include <filesystem>
#include <fstream>
#include <thread>

#include "actuators.hpp"
#include "approver_helper.hpp"
#include "coordinator.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

static sentinel::testkit::TestApprovers& people() { static sentinel::testkit::TestApprovers p; return p; }
static bool releaseAs(sentinel::Coordinator& c, const std::string& hold) { people().arm(c); return people().releaseAll(c, hold).released; }

struct FacFixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-fac-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    std::vector<std::string> done;
    bool valveWorks = true;
    void SetUp() override
    {
        fs::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-21T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [] { return int64_t(1000); });
        c->setActuator([this](const std::string& step, const json&) {
            done.push_back(step);
            if (step == "close_valve" && !valveWorks) return ActuationResult{false, "cooling unit unreachable"};
            return ActuationResult{true, step + " done"};
        });
    }
    json leak(const std::string& name, const std::string& level, const std::string& state) { return {{"kind", "leak"}, {"name", name}, {"level", level}, {"state", state}}; }
    std::vector<std::string> types() { std::vector<std::string> t; for (auto& e : allEntries(*ledger)) t.push_back(e.type); return t; }
};

TEST_F(FacFixture, CriticalLeakClosesValveThenHoldsThenRequestsPowerOffInThatOrder)
{
    auto r = c->onFacility(leak("tray", "critical", "asserted"));
    EXPECT_EQ(r.grade, 2);
    EXPECT_EQ(r.ruleId, "leak-critical");
    EXPECT_EQ(done, (std::vector<std::string>{"close_valve", "request_power_off"}));
    EXPECT_EQ(r.holdName, "leak-critical");
    EXPECT_FALSE(r.escalated);
    EXPECT_EQ(types(), (std::vector<std::string>{"facility_received", "verdict", "actuation", "hold_set", "actuation"}));
    EXPECT_NE(r.text.find("tray"), std::string::npos) << "the detector name is filled into the text";
}

TEST_F(FacFixture, WarningLeakOnlyRecommendsInspectionAndTouchesNothing)
{
    auto r = c->onFacility(leak("drip_pan", "warning", "asserted"));
    EXPECT_EQ(r.grade, 1);
    EXPECT_EQ(r.recommendation, "inspect");
    EXPECT_TRUE(done.empty());
    EXPECT_TRUE(r.holdName.empty());
    EXPECT_TRUE(c->holds().empty());
}

TEST_F(FacFixture, HoldDefersFirmwareActivationAndPowerCycleUntilANamedPersonReleasesIt)
{
    c->onFacility(leak("tray", "critical", "asserted"));
    EXPECT_EQ(c->decide("firmware.activate").verdict, "defer");
    EXPECT_EQ(c->decide("host.power_cycle").verdict, "defer");
    EXPECT_EQ(c->decide("sensor.read").verdict, "allow");
    c->onFacility(leak("tray", "critical", "deasserted"));              // dry again: still held
    EXPECT_EQ(c->decide("firmware.activate").verdict, "defer");
    people().arm(*c);
    EXPECT_FALSE(c->releaseHold("leak-critical", nlohmann::json::array()).released);
    EXPECT_TRUE(releaseAs(*c, "leak-critical"));
    EXPECT_EQ(c->decide("firmware.activate").verdict, "allow");
}

TEST_F(FacFixture, FailedValveIsRecordedEscalatedAndTheRestStillRuns)
{
    valveWorks = false;
    auto r = c->onFacility(leak("manifold", "critical", "asserted"));
    EXPECT_TRUE(r.escalated);
    ASSERT_EQ(r.steps.size(), 2u);
    EXPECT_FALSE(r.steps[0].ok);
    EXPECT_TRUE(r.steps[1].ok) << "power-off is still requested";
    EXPECT_EQ(r.holdName, "leak-critical");
    auto t = types();
    EXPECT_NE(std::find(t.begin(), t.end(), "escalation"), t.end());
}

TEST_F(FacFixture, WithoutAnActuatorEveryStepFailsClosedAndEscalates)
{
    c->setActuator(nullptr);
    auto r = c->onFacility(leak("tray", "critical", "asserted"));
    EXPECT_TRUE(r.escalated);
    EXPECT_EQ(r.holdName, "leak-critical") << "the hold is a decision, it does not need an actuator";
}

TEST_F(FacFixture, ActuatorThatThrowsDoesNotTakeTheCoordinatorDown)
{
    c->setActuator([](const std::string&, const json&) -> ActuationResult { throw std::runtime_error("boom"); });
    auto r = c->onFacility(leak("tray", "critical", "asserted"));
    EXPECT_TRUE(r.escalated);
    EXPECT_NE(r.steps[0].detail.find("boom"), std::string::npos);
}

TEST_F(FacFixture, PumpFailureSetsCoolingDegradedAndRestoreReleasesItByRule)
{
    auto f = c->onFacility({{"kind", "pump"}, {"name", "2"}, {"level", "critical"}, {"state", "asserted"}});
    EXPECT_EQ(f.recommendation, "reduce-load");
    EXPECT_EQ(f.holdName, "cooling-degraded");
    EXPECT_EQ(c->decide("firmware.activate").verdict, "defer");
    EXPECT_EQ(c->decide("host.power_cycle").verdict, "allow") << "a pump failure alone does not block a reboot";
    auto r = c->onFacility({{"kind", "pump"}, {"name", "2"}, {"level", "normal"}, {"state", "deasserted"}});
    EXPECT_EQ(r.releasedHold, "cooling-degraded");
    EXPECT_TRUE(c->holds().empty());
    EXPECT_EQ(c->decide("firmware.activate").verdict, "allow");
}

TEST_F(FacFixture, RepeatedCriticalReportSetsTheHoldOnlyOnce)
{
    c->onFacility(leak("tray", "critical", "asserted"));
    auto r = c->onFacility(leak("manifold", "critical", "asserted"));
    EXPECT_TRUE(r.holdName.empty());
    EXPECT_EQ(c->holds().size(), 1u);
}

TEST_F(FacFixture, HoldsSurviveARestart)
{
    c->onFacility(leak("tray", "critical", "asserted"));
    Coordinator again(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [] { return int64_t(1000); });
    EXPECT_EQ(again.decide("firmware.activate").verdict, "defer");
}

TEST_F(FacFixture, MissingFieldsAreRefusedNotGuessed)
{
    EXPECT_THROW(c->onFacility({{"kind", "leak"}, {"name", "tray"}}), std::exception);
}

TEST(FacilityRules, BadRulesAreRejectedWithTheRuleName)
{
    auto bad = [](json then, json when = {{"kind", "leak"}}) {
        return json{{"version", 1}, {"rules", json::array({{{"id", "r1"}, {"kind", "facility"}, {"when", when}, {"then", then}}})}};
    };
    EXPECT_THROW(RuleSet::parse(bad({{"grade", 3}, {"recommendation", "x"}, {"text", "t"}})), std::invalid_argument);
    EXPECT_THROW(RuleSet::parse(bad({{"grade", 1}, {"recommendation", "x"}, {"text", "t"}, {"steps", {"explode"}}})), std::invalid_argument);
    EXPECT_THROW(RuleSet::parse(bad({{"grade", 1}, {"recommendation", "x"}, {"text", "t"}, {"steps", {"hold"}}})), std::invalid_argument);   // hold step without hold object
    EXPECT_THROW(RuleSet::parse(bad({{"grade", 1}, {"recommendation", "x"}, {"text", "t"}}, {{"kind", "fire"}})), std::invalid_argument);
    try { RuleSet::parse(bad({{"grade", 3}, {"recommendation", "x"}, {"text", "t"}})); } catch (const std::invalid_argument& e) { EXPECT_NE(std::string(e.what()).find("r1"), std::string::npos); }
}

// --- the valve actuator against a tiny loopback server -----------------------------------------------------
namespace
{
struct FakeCdu
{
    int lsock = -1;
    int port = 0;
    std::atomic<bool> stop{false};
    std::thread t;
    std::string patchStatus = "200 OK", getBody = R"({"SetPoint":0})";
    std::string lastPatch;
    FakeCdu()
    {
        lsock = ::socket(AF_INET, SOCK_STREAM, 0);
        int one = 1;
        ::setsockopt(lsock, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
        sockaddr_in a{};
        a.sin_family = AF_INET;
        a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        ::bind(lsock, reinterpret_cast<sockaddr*>(&a), sizeof a);
        socklen_t l = sizeof a;
        ::getsockname(lsock, reinterpret_cast<sockaddr*>(&a), &l);
        port = ntohs(a.sin_port);
        ::listen(lsock, 4);
        t = std::thread([this] {
            while (!stop)
            {
                pollfd pf{lsock, POLLIN, 0};
                if (::poll(&pf, 1, 100) <= 0) continue;
                int c = ::accept(lsock, nullptr, nullptr);
                if (c < 0) continue;
                char buf[4096];
                ssize_t n = ::recv(c, buf, sizeof buf, 0);
                std::string req(buf, n > 0 ? n : 0);
                std::string resp;
                if (req.rfind("PATCH", 0) == 0) { lastPatch = req; resp = "HTTP/1.1 " + patchStatus + "\r\nContent-Length: 2\r\nConnection: close\r\n\r\n{}"; }
                else resp = "HTTP/1.1 200 OK\r\nContent-Length: " + std::to_string(getBody.size()) + "\r\nConnection: close\r\n\r\n" + getBody;
                ::send(c, resp.data(), resp.size(), 0);
                ::close(c);
            }
        });
    }
    ~FakeCdu() { stop = true; t.join(); ::close(lsock); }
    FacilityConfig cfg() { FacilityConfig c; c.cduAddress = "127.0.0.1:" + std::to_string(port); c.timeoutMs = 1000; return c; }
};
} // namespace

TEST(Valve, ClosedIsOnlyReportedAfterReadBack)
{
    FakeCdu cdu;
    auto r = closeValve(cdu.cfg());
    EXPECT_TRUE(r.ok) << r.detail;
    EXPECT_NE(cdu.lastPatch.find(R"({"SetPoint":0})"), std::string::npos);
}

TEST(Valve, AcceptedButStillOpenIsAFailure)
{
    FakeCdu cdu;
    cdu.getBody = R"({"SetPoint":100})";
    auto r = closeValve(cdu.cfg());
    EXPECT_FALSE(r.ok);
    EXPECT_NE(r.detail.find("not closed"), std::string::npos);
}

TEST(Valve, RefusedRequestAndUnreachableUnitAreFailuresWithAReason)
{
    {
        FakeCdu cdu;
        cdu.patchStatus = "400 Bad Request";
        auto r = closeValve(cdu.cfg());
        EXPECT_FALSE(r.ok);
        EXPECT_NE(r.detail.find("400"), std::string::npos);
    }
    FacilityConfig dead;
    dead.cduAddress = "127.0.0.1:1";
    dead.timeoutMs = 500;
    auto r = closeValve(dead);
    EXPECT_FALSE(r.ok);
    EXPECT_NE(r.detail.find("unreachable"), std::string::npos);
}

TEST(Valve, GarbageAnswerIsAFailureNotACrash)
{
    FakeCdu cdu;
    cdu.getBody = "<html>nope</html>";
    EXPECT_FALSE(closeValve(cdu.cfg()).ok);
}

TEST(FacilityConfigLoad, MissingFileMeansDefaultsAndBadJsonIsRejected)
{
    EXPECT_EQ(FacilityConfig::load("/nonexistent/facility.json").cduAddress, "10.0.2.2:8070");
    auto p = fs::temp_directory_path() / "sentinel-fac-bad.json";
    std::ofstream(p) << "{not json";
    EXPECT_THROW(FacilityConfig::load(p.string()), std::invalid_argument);
}

TEST_F(FacFixture, InheritedHoldsAreOpenWrittenToTheLedgerAndSurviveARestart)
{
    json holds = json::array({{{"hold", "leak-rack-a"}, {"text", "leak on rack A"}, {"peer_index", 5}}});
    EXPECT_EQ(c->inheritHolds(holds, {{"reason", "peer-silent"}, {"peer_ledger_size", 9}}), 1u);
    EXPECT_EQ(c->holds().size(), 1u);
    EXPECT_EQ(c->inheritHolds(holds, {}), 0u); // a second takeover note does not open it twice
    bool sawTakeover = false, sawInherited = false;
    for (auto& e : allEntries(*ledger))
    {
        if (e.type == "peer_takeover") sawTakeover = true;
        if (e.type == "hold_inherited") { sawInherited = true; EXPECT_EQ(e.body.at("peer_index"), 5); }
    }
    EXPECT_TRUE(sawTakeover);
    EXPECT_TRUE(sawInherited);
    Ledger again(file, &key, "sentinel-test", [] { return std::string("2026-10-21T10:00:00Z"); });
    Coordinator restarted(RuleSet::load(SENTINEL_RULES_JSON), again, [] { return int64_t(1000); });
    ASSERT_EQ(restarted.holds().size(), 1u);
    EXPECT_EQ(restarted.holds()[0].name, "leak-rack-a");
}

// --- P08 rack power (F6) ---------------------------------------------------------------------------------
namespace
{
std::string powerBody(double used, double budget, const std::string& limit, double demand)
{
    return R"({"PowerControl":[{"PowerConsumedWatts":)" + std::to_string(used) + R"(,"PowerAllocatedWatts":)" + std::to_string(budget) + R"(,"PowerLimit":{"LimitInWatts":)" + limit +
           R"(},"Oem":{"Sentinel":{"DemandWatts":)" + std::to_string(demand) + R"(,"EnergyJoules":1234.5}}}]})";
}
FacilityConfig powerCfg(const FakeCdu& f)
{
    FacilityConfig c;
    c.powerAddress = "127.0.0.1:" + std::to_string(f.port);
    c.timeoutMs = 1000;
    c.pollTimeoutMs = 1000;
    return c;
}
} // namespace

TEST(Power, ReadsTheModelAndUnderstandsNoCap)
{
    FakeCdu f;
    f.getBody = powerBody(900, 1000, "null", 1300);
    std::string err;
    auto r = readPower(powerCfg(f), err);
    ASSERT_TRUE(err.empty()) << err;
    EXPECT_DOUBLE_EQ(r.powerW, 900); EXPECT_DOUBLE_EQ(r.budgetW, 1000); EXPECT_DOUBLE_EQ(r.demandW, 1300); EXPECT_LT(r.capW, 0);
    f.getBody = powerBody(900, 1000, "950", 1300);
    EXPECT_DOUBLE_EQ(readPower(powerCfg(f), err).capW, 950);
}

TEST(Power, ACapIsOnlyReportedAfterReadBack)
{
    FakeCdu f;
    f.getBody = powerBody(950, 1000, "950", 1300);
    auto r = setPowerCap(powerCfg(f), 950);
    EXPECT_TRUE(r.ok) << r.detail;
    EXPECT_NE(f.lastPatch.find("\"LimitInWatts\":950"), std::string::npos);
    f.getBody = powerBody(1300, 1000, "null", 1300); // accepted but ignored (the cap_fail case)
    r = setPowerCap(powerCfg(f), 950);
    EXPECT_FALSE(r.ok);
    EXPECT_NE(r.detail.find("no cap"), std::string::npos);
}

TEST(Power, RemovingTheCapNeedsTheReadBackToShowNone)
{
    FakeCdu f;
    f.getBody = powerBody(700, 1000, "null", 700);
    EXPECT_TRUE(setPowerCap(powerCfg(f), 0).ok);
    EXPECT_NE(f.lastPatch.find("null"), std::string::npos);
    f.getBody = powerBody(950, 1000, "950", 700);
    EXPECT_FALSE(setPowerCap(powerCfg(f), 0).ok);
}

TEST(Power, UnreachableOrGarbageIsAFailureWithAReason)
{
    FacilityConfig dead;
    dead.powerAddress = "127.0.0.1:1";
    dead.timeoutMs = 500; dead.pollTimeoutMs = 500;
    std::string err;
    readPower(dead, err);
    EXPECT_FALSE(err.empty());
    EXPECT_FALSE(setPowerCap(dead, 900).ok);
    FakeCdu f;
    f.getBody = "<html>";
    readPower(powerCfg(f), err);
    EXPECT_NE(err.find("not understood"), std::string::npos);
}

TEST_F(FacFixture, AnOverBudgetReportSetsTheCapAndTheReleaseRemovesItWithoutAnyHold)
{
    auto r = c->onFacility({{"kind", "power"}, {"name", "rack"}, {"level", "critical"}, {"state", "asserted"}});
    EXPECT_EQ(r.ruleId, "power-over-budget");
    ASSERT_EQ(done.size(), 1u);
    EXPECT_EQ(done[0], "set_power_cap");
    EXPECT_TRUE(c->holds().empty());
    done.clear();
    r = c->onFacility({{"kind", "power"}, {"name", "rack"}, {"level", "normal"}, {"state", "deasserted"}});
    EXPECT_EQ(r.ruleId, "power-normal");
    ASSERT_EQ(done.size(), 1u);
    EXPECT_EQ(done[0], "release_power_cap");
}

TEST_F(FacFixture, AFailedCapIsRecordedAndEscalated)
{
    c->setActuator([](const std::string&, const json&) { return ActuationResult{false, "power model unreachable"}; });
    auto r = c->onFacility({{"kind", "power"}, {"name", "rack"}, {"level", "critical"}, {"state", "asserted"}});
    EXPECT_TRUE(r.escalated);
    bool sawEscalation = false;
    for (auto& e : allEntries(*ledger)) if (e.type == "escalation") sawEscalation = true;
    EXPECT_TRUE(sawEscalation);
}

TEST(FacilityConfigLoad, PowerKeysAreReadAndBadSharesAreRejected)
{
    auto p = fs::temp_directory_path() / "sentinel-fac-power.json";
    std::ofstream(p) << R"({"power_address":"1.2.3.4:9","power_cap_pct":90,"power_release_pct":80,"power_release_hold_s":5})";
    auto c = FacilityConfig::load(p.string());
    EXPECT_EQ(c.powerAddress, "1.2.3.4:9"); EXPECT_EQ(c.powerCapPct, 90); EXPECT_EQ(c.powerReleaseHoldS, 5);
    std::ofstream(p) << R"({"power_cap_pct":80,"power_release_pct":90})";
    EXPECT_THROW(FacilityConfig::load(p.string()), std::invalid_argument);
}
