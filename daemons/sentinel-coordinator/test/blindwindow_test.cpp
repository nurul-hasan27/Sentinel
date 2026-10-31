// blindwindow_test.cpp — unit tests for the blind-window preparation and catch-up (P07a, H1). Fake HTTP, no network.
#include <gtest/gtest.h>
#include "ledger_helper.hpp"

#include <filesystem>
#include <fstream>

#include "blindwindow.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

struct BwFixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-bw-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    BlindWindowConfig cfg;
    FacilityConfig fac;
    std::vector<std::string> calls;      // "METHOD host path"
    std::string cursorFile = (fs::temp_directory_path() / "sentinel-bw-cursor").string();
    HttpResponse cduReply, prepReply, disarmReply, eventsReply;
    std::vector<std::string> acts;

    void SetUp() override
    {
        fs::remove(file); fs::remove(cursorFile);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-21T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [] { return int64_t(1000); });
        c->setActuator([this](const std::string& s, const json&) { acts.push_back(s); return ActuationResult{true, s + " done"}; });
        cfg.cursorPath = cursorFile; cfg.thermalAddress = "thermal:1"; fac.cduAddress = "cdu:1";
        cduReply = {200, R"({"events":[],"last_seq":7})", ""};
        prepReply = {200, R"({"host":{"armed":true},"plant":{}})", ""};
        disarmReply = {200, R"({"host":{"armed":false}})", ""};
        eventsReply = {200, R"({"events":[],"last_seq":7})", ""};
    }
    HttpFn http()
    {
        return [this](const std::string& hp, const std::string& m, const std::string& path, const std::string& body, int) {
            calls.push_back(m + " " + hp + " " + path);
            (void)body;
            if (hp == "cdu:1") return path.find("since=7") != std::string::npos ? eventsReply : cduReply;
            if (path == "/prepare") return prepReply;
            if (path == "/disarm") return disarmReply;
            return HttpResponse{404, "", ""};
        };
    }
    bool hasType(const std::string& t) { for (auto& e : allEntries(*ledger)) if (e.type == t) return true; return false; }
    std::string readCursorFile() { std::ifstream f(cursorFile); std::string s; std::getline(f, s); return s; }
};

TEST_F(BwFixture, PrepareAllowedStoresCursorArmsTheRackAndWritesTheLedger)
{
    auto r = prepareBlindWindow(*c, *ledger, cfg, fac, "bmc-update", http());
    EXPECT_EQ(r.verdict, "allow");
    EXPECT_EQ(r.cursor, 7);
    EXPECT_TRUE(r.cursorSaved);
    EXPECT_TRUE(r.thermalArmed);
    EXPECT_EQ(readCursorFile(), "7");
    EXPECT_TRUE(hasType("blind_window_prepared"));
    ASSERT_GE(calls.size(), 2u);
    EXPECT_NE(calls[0].find("GET cdu:1"), std::string::npos) << "the cursor is noted before the rack is armed";
    EXPECT_EQ(calls[1], "POST thermal:1 /prepare");
}

TEST_F(BwFixture, CriticalLeakHoldDefersTheRestartAndNothingIsArmedOrStored)
{
    c->onFacility({{"kind", "leak"}, {"name", "tray"}, {"level", "critical"}, {"state", "asserted"}});
    auto r = prepareBlindWindow(*c, *ledger, cfg, fac, "bmc-update", http());
    EXPECT_EQ(r.verdict, "defer");
    EXPECT_EQ(r.ruleId, "leak-blocks-bmc-restart");
    EXPECT_FALSE(r.thermalArmed);
    EXPECT_TRUE(calls.empty());
    EXPECT_FALSE(fs::exists(cursorFile));
    EXPECT_TRUE(hasType("blind_window_prepared"));
}

TEST_F(BwFixture, UnreachableRackIsReportedNotHidden)
{
    prepReply = {0, "", "connection refused"};
    auto r = prepareBlindWindow(*c, *ledger, cfg, fac, "bmc-update", http());
    EXPECT_EQ(r.verdict, "allow");
    EXPECT_FALSE(r.thermalArmed);
    EXPECT_NE(r.detail.find("did not confirm"), std::string::npos);
}

TEST_F(BwFixture, RackThatAnswersButIsNotArmedCountsAsNotArmed)
{
    prepReply = {200, R"({"host":{"armed":false}})", ""};
    EXPECT_FALSE(prepareBlindWindow(*c, *ledger, cfg, fac, "x", http()).thermalArmed);
}

TEST_F(BwFixture, UnreadableEventLogMeansNoCursor)
{
    cduReply = {0, "", "timeout"};
    auto r = prepareBlindWindow(*c, *ledger, cfg, fac, "bmc-update", http());
    EXPECT_EQ(r.cursor, -1);
    EXPECT_FALSE(r.cursorSaved);
    EXPECT_FALSE(fs::exists(cursorFile));
    EXPECT_NE(r.detail.find("could not be read"), std::string::npos);
}

TEST_F(BwFixture, CatchUpRespondsToALeakFromTheGapAndRemovesTheCursor)
{
    std::ofstream(cursorFile) << "7\n";
    eventsReply = {200, R"({"events":[{"seq":8,"kind":"valve","setpoint":50},{"seq":9,"kind":"leak","detector":"Moisture","state":"Critical"}],"last_seq":9})", ""};
    auto r = catchUpAfterRestart(*c, *ledger, cfg, fac, http());
    EXPECT_TRUE(r.attempted);
    EXPECT_TRUE(r.ok);
    EXPECT_EQ(r.events, 2u);
    ASSERT_EQ(r.responses.size(), 1u);
    EXPECT_EQ(r.responses[0].ruleId, "leak-critical");
    EXPECT_EQ(acts, (std::vector<std::string>{"close_valve", "request_power_off"}));
    EXPECT_EQ(c->holds().size(), 1u);
    EXPECT_FALSE(fs::exists(cursorFile));
    EXPECT_TRUE(hasType("blind_window_caught_up"));
    EXPECT_EQ(calls.back(), "POST thermal:1 /disarm");
}

TEST_F(BwFixture, CatchUpWithoutCursorDoesNothing)
{
    auto r = catchUpAfterRestart(*c, *ledger, cfg, fac, http());
    EXPECT_FALSE(r.attempted);
    EXPECT_TRUE(calls.empty());
    EXPECT_FALSE(hasType("blind_window_caught_up"));
}

TEST_F(BwFixture, CatchUpKeepsTheCursorWhenTheUnitCannotBeRead)
{
    std::ofstream(cursorFile) << "7\n";
    eventsReply = {0, "", "connection refused"};
    auto r = catchUpAfterRestart(*c, *ledger, cfg, fac, http());
    EXPECT_TRUE(r.attempted);
    EXPECT_FALSE(r.ok);
    EXPECT_TRUE(fs::exists(cursorFile)) << "the next start tries again";
    EXPECT_TRUE(hasType("blind_window_caught_up"));
}

TEST_F(BwFixture, CatchUpIgnoresAGarbageCursorFile)
{
    std::ofstream(cursorFile) << "not a number\n";
    EXPECT_FALSE(catchUpAfterRestart(*c, *ledger, cfg, fac, http()).attempted);
}

TEST(BwEventMapping, LeakAndPumpEventsBecomeFacilityReportsAndOthersDoNot)
{
    auto leak = cduEventToReport({{"kind", "leak"}, {"detector", "Moisture"}, {"state", "Warning"}});
    EXPECT_EQ(leak["level"], "warning");
    EXPECT_EQ(leak["state"], "asserted");
    EXPECT_EQ(cduEventToReport({{"kind", "leak"}, {"detector", "Moisture"}, {"state", "OK"}})["state"], "deasserted");
    auto pump = cduEventToReport({{"kind", "pump"}, {"pump", "2"}, {"state", "failed"}});
    EXPECT_EQ(pump["kind"], "pump");
    EXPECT_EQ(pump["level"], "critical");
    EXPECT_TRUE(cduEventToReport({{"kind", "valve"}, {"setpoint", 0}}).is_null());
    EXPECT_TRUE(cduEventToReport({{"kind", "leak"}, {"detector", "x"}, {"state", 5}}).is_null());
    EXPECT_TRUE(cduEventToReport(json::array()).is_null());
}

TEST(BwConfig, DefaultsMissingFileAndRejectsBadValues)
{
    EXPECT_EQ(BlindWindowConfig::load("/nonexistent/x.conf").watchdogS, 30);
    auto p = fs::temp_directory_path() / "sentinel-bw-cfg.json";
    std::ofstream(p) << R"({"watchdog_s": 5000})";
    EXPECT_THROW(BlindWindowConfig::load(p.string()), std::invalid_argument);
    std::ofstream(p) << R"({"safe_duty": 80, "watchdog_s": 20, "thermal_address": "1.2.3.4:5"})";
    auto c = BlindWindowConfig::load(p.string());
    EXPECT_EQ(c.safeDuty, 80);
    EXPECT_EQ(c.thermalAddress, "1.2.3.4:5");
}
