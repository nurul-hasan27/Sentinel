#include <gtest/gtest.h>
#include "ledger_helper.hpp"

#include <filesystem>

#include "approver_helper.hpp"
#include "coordinator.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

static sentinel::testkit::TestApprovers& people() { static sentinel::testkit::TestApprovers p; return p; }
static bool releaseAs(sentinel::Coordinator& c, const std::string& hold) { people().arm(c); return people().releaseAll(c, hold).released; }

struct Fixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-coord-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    int64_t now = 1000;
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    void SetUp() override
    {
        fs::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-20T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return now; });
    }
    static json fatalGpu() { return {{"severity", "fatal"}, {"section_type", "AMD GPU non-standard error"}, {"record_id", 1}}; }
    static json corrected() { return {{"severity", "corrected"}, {"section_type", "AMD GPU non-standard error"}}; }
};

TEST_F(Fixture, FatalGpuErrorGivesOneDrainRecommendationOneHoldAndThreeLedgerEntries)
{
    auto r = c->onCperEvent(fatalGpu());
    EXPECT_EQ(r.recommendation, "drain");
    EXPECT_EQ(r.ruleId, "fatal-gpu-memory");
    EXPECT_EQ(r.holdName, "drain-recommended");
    ASSERT_EQ(ledger->size(), 3u);
    EXPECT_EQ(allEntries(*ledger)[0].type, "cper_received");
    EXPECT_EQ(allEntries(*ledger)[1].type, "verdict");
    EXPECT_EQ(allEntries(*ledger)[2].type, "hold_set");
    EXPECT_EQ(allEntries(*ledger)[1].body["about"], 0);
    // a second fatal error does not create a second hold
    auto r2 = c->onCperEvent(fatalGpu());
    EXPECT_EQ(r2.holdName, "");
    EXPECT_EQ(c->holds().size(), 1u);
}

TEST_F(Fixture, CorrectedErrorIsLogOnlyAndSetsNoHold)
{
    auto r = c->onCperEvent(corrected());
    EXPECT_EQ(r.recommendation, "log-only");
    EXPECT_TRUE(c->holds().empty());
    EXPECT_EQ(ledger->size(), 2u);
}

TEST_F(Fixture, RepeatedCorrectedErrorsEscalateToWatchOnlyInsideTheWindow)
{
    for (int i = 0; i < 4; ++i)
    {
        now += 10;
        EXPECT_EQ(c->onCperEvent(corrected()).recommendation, "log-only");
    }
    now += 10;
    EXPECT_EQ(c->onCperEvent(corrected()).recommendation, "watch"); // 5th within 300 s
    now += 1000;                                                    // far outside the window
    EXPECT_EQ(c->onCperEvent(corrected()).recommendation, "log-only");
}

TEST_F(Fixture, HoldDefersFirmwareActivationAndPowerCycleUntilAcknowledged)
{
    EXPECT_EQ(c->decide("firmware.activate").verdict, "allow");
    c->onCperEvent(fatalGpu());
    auto d = c->decide("firmware.activate", {{"requester", "test"}});
    EXPECT_EQ(d.verdict, "defer");
    EXPECT_EQ(d.ruleId, "hold-blocks-firmware");
    EXPECT_EQ(c->decide("host.power_cycle").verdict, "defer");
    EXPECT_EQ(c->decide("sensor.read").verdict, "allow");
    people().arm(*c);
    EXPECT_FALSE(c->releaseHold("drain-recommended", nlohmann::json::array()).released);
    EXPECT_EQ(c->releaseHold("no-such-hold", nlohmann::json::array()).reason, "no-such-hold");
    EXPECT_TRUE(releaseAs(*c, "drain-recommended"));
    EXPECT_EQ(c->decide("firmware.activate").verdict, "allow");
    EXPECT_EQ(allEntries(*ledger).back().type, "decision");
}

TEST_F(Fixture, LedgerCanNeverBeCleared)
{
    EXPECT_EQ(c->decide("ledger.clear").verdict, "deny");
}

TEST_F(Fixture, NoRuleFailsClosed)
{
    json d = {{"version", 1}, {"rules", json::array()}};
    Coordinator empty(RuleSet::parse(d), *ledger, [] { return int64_t{0}; });
    auto x = empty.decide("anything");
    EXPECT_EQ(x.verdict, "deny");
    EXPECT_EQ(x.ruleId, "builtin-fail-closed");
}

TEST_F(Fixture, EveryDecisionAndStepIsInTheLedgerChain)
{
    c->onCperEvent(fatalGpu());
    c->decide("firmware.activate");
    releaseAs(*c, "drain-recommended");
    std::vector<std::string> types;
    for (auto& e : allEntries(*ledger)) types.push_back(e.type);
    EXPECT_EQ(types, (std::vector<std::string>{"cper_received", "verdict", "hold_set", "decision", "hold_released"}));
}

TEST_F(Fixture, OpenHoldsAndRecentEventsSurviveARestart)
{
    c->onCperEvent(fatalGpu());
    for (int i = 0; i < 4; ++i) c->onCperEvent(corrected());
    EXPECT_EQ(c->decide("firmware.activate").verdict, "defer");
    // "restart": a new Ledger object reads the same file, a new Coordinator is built on it
    c.reset();
    ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-20T10:00:00Z"); });
    c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return now; });
    EXPECT_EQ(c->holds().size(), 1u);
    EXPECT_EQ(c->decide("firmware.activate").verdict, "defer");
    EXPECT_TRUE(releaseAs(*c, "drain-recommended"));
    // after a release and another restart the hold stays gone
    c.reset();
    ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-20T10:00:00Z"); });
    c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return now; });
    EXPECT_TRUE(c->holds().empty());
}

TEST(KeyFile, IsCreatedWithMode0600)
{
    auto f = fs::temp_directory_path() / "sentinel-key-mode-test";
    fs::remove(f);
    Ed25519Key::loadOrCreate(f);
    EXPECT_EQ(fs::status(f).permissions() & (fs::perms::group_all | fs::perms::others_all), fs::perms::none);
    EXPECT_NO_THROW(Ed25519Key::loadOrCreate(f)); // second call loads
    fs::remove(f);
}
