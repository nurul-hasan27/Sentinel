#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>

#include "http_client.hpp"
#include "http_server.hpp"
#include "ledger.hpp"
#include "peer.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

static Heartbeat hb(const std::string& id, Role r, uint64_t epoch = 1, uint64_t size = 0) { return Heartbeat{id, r, epoch, size}; }

TEST(PeerMachine, PassiveStaysPassiveWhileTheActiveAnswers)
{
    PeerMachine m("b", Role::Passive, 1, {}, 0);
    for (int64_t t = 1000; t <= 60000; t += 1000)
    {
        m.onHeartbeat(t, hb("a", Role::Active));
        EXPECT_FALSE(m.tick(t).tookOver);
    }
    EXPECT_EQ(m.role(), Role::Passive);
    EXPECT_FALSE(m.failoverImminent());
}

TEST(PeerMachine, TakesOverFifteenSecondsAfterTheLastHeartbeatAndWarnsFirst)
{
    PeerMachine m("b", Role::Passive, 1, {}, 0);
    m.onHeartbeat(1000, hb("a", Role::Active));
    int64_t tookAt = -1, imminentAt = -1;
    for (int64_t t = 1500; t <= 30000; t += 500)
    {
        auto o = m.tick(t);
        if (m.failoverImminent() && imminentAt < 0) imminentAt = t;
        if (o.tookOver) { tookAt = t; break; }
    }
    EXPECT_EQ(imminentAt, 6000); // 5 s of silence
    EXPECT_EQ(tookAt, 16000);    // 10 s of warning
    EXPECT_EQ(m.role(), Role::Active);
    EXPECT_EQ(m.epoch(), 2u);
}

TEST(PeerMachine, ALateHeartbeatDuringTheWarningCancelsTheTakeover)
{
    PeerMachine m("b", Role::Passive, 1, {}, 0);
    m.onHeartbeat(1000, hb("a", Role::Active));
    for (int64_t t = 1500; t <= 10000; t += 500) m.tick(t);
    EXPECT_TRUE(m.failoverImminent());
    m.onHeartbeat(10500, hb("a", Role::Active));
    EXPECT_FALSE(m.failoverImminent());
    for (int64_t t = 11000; t <= 20000; t += 500) { m.onHeartbeat(t, hb("a", Role::Active)); EXPECT_FALSE(m.tick(t).tookOver); }
    EXPECT_EQ(m.role(), Role::Passive);
}

TEST(PeerMachine, AWaitingPassiveThatNeverHeardTheActiveWaitsTheStartupTime)
{
    PeerMachine m("b", Role::Passive, 1, {}, 0);
    for (int64_t t = 500; t < 300000; t += 500) EXPECT_FALSE(m.tick(t).tookOver);
    int64_t tookAt = -1;
    for (int64_t t = 300000; t < 320000; t += 500) if (m.tick(t).tookOver) { tookAt = t; break; }
    EXPECT_EQ(tookAt, 310000);
}

TEST(PeerMachine, APlannedHandOverMakesAPassiveActiveAtOnceAndTheOldOneStepsDown)
{
    PeerMachine p("b", Role::Passive, 1, {}, 0);
    PeerMachine old("a", Role::Active, 1, {}, 0);
    EXPECT_TRUE(p.forceTakeover());
    EXPECT_FALSE(p.forceTakeover());
    EXPECT_EQ(p.epoch(), 2u);
    EXPECT_TRUE(old.onHeartbeat(1000, hb("b", Role::Active, 2)).demoted);
}

TEST(PeerMachine, ARevivedOldActiveStepsDownWhenThePartnerHasTheHigherEpoch)
{
    PeerMachine old("a", Role::Active, 1, {}, 0);
    auto o = old.onHeartbeat(100000, hb("b", Role::Active, 2));
    EXPECT_TRUE(o.demoted);
    EXPECT_EQ(old.role(), Role::Passive);
    EXPECT_EQ(old.epoch(), 2u);
}

TEST(PeerMachine, AnActiveWithTheHigherEpochDoesNotStepDown)
{
    PeerMachine m("b", Role::Active, 2, {}, 0);
    EXPECT_FALSE(m.onHeartbeat(1000, hb("a", Role::Active, 1)).demoted);
    EXPECT_EQ(m.role(), Role::Active);
}

TEST(PeerMachine, EqualEpochsAreDecidedByTheSmallerId)
{
    PeerMachine a("a", Role::Active, 1, {}, 0), b("b", Role::Active, 1, {}, 0);
    EXPECT_FALSE(a.onHeartbeat(1000, hb("b", Role::Active, 1)).demoted);
    EXPECT_TRUE(b.onHeartbeat(1000, hb("a", Role::Active, 1)).demoted);
}

TEST(PeerMachine, TwoPassivesDoNotBothTakeOver)
{
    int64_t aAt = -1, bAt = -1;
    PeerTimes t{};
    t.startupWaitMs = 5000;
    PeerMachine a2("a", Role::Passive, 1, t, 0), b2("b", Role::Passive, 1, t, 0);
    for (int64_t now = 500; now < 40000; now += 500)
    {
        a2.onHeartbeat(now, hb("b", Role::Passive));
        b2.onHeartbeat(now, hb("a", Role::Passive));
        if (a2.tick(now).tookOver && aAt < 0) aAt = now;
        if (b2.tick(now).tookOver && bAt < 0) bAt = now;
    }
    EXPECT_GE(aAt, 0);
    EXPECT_EQ(bAt, -1);
}

struct CopyFixture : ::testing::Test
{
    fs::path src = fs::temp_directory_path() / "sentinel-peer-src.jsonl", copy = fs::temp_directory_path() / "sentinel-peer-copy.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    void SetUp() override
    {
        fs::remove(src); fs::remove(copy); fs::remove(copy.string() + ".bad");
        ledger = std::make_unique<Ledger>(src, &key, "o", [] { return std::string("2026-10-27T10:00:00Z"); });
        ledger->append("hold_set", {{"hold", "leak-a"}, {"text", "leak detected"}});
        ledger->append("decision", {{"action", "x"}});
        ledger->append("hold_set", {{"hold", "leak-b"}, {"text", "second"}});
        ledger->append("hold_released", {{"hold", "leak-a"}});
    }
};

TEST_F(CopyFixture, CopiesAChainAndFindsTheOpenHolds)
{
    PeerLedgerCopy c(copy);
    auto got = readLedgerLines(src, 0, 100);
    EXPECT_EQ(c.append(got["entries"]), 4u);
    EXPECT_EQ(c.size(), 4u);
    auto h = c.openHolds();
    ASSERT_EQ(h.size(), 1u);
    EXPECT_EQ(h[0].hold, "leak-b");
    EXPECT_EQ(h[0].peerIndex, 2u);
}

TEST_F(CopyFixture, ContinuesInPartsAndSurvivesARestartOfTheCopy)
{
    {
        PeerLedgerCopy c(copy);
        c.append(readLedgerLines(src, 0, 2)["entries"]);
        EXPECT_EQ(c.size(), 2u);
    }
    PeerLedgerCopy again(copy);
    EXPECT_EQ(again.size(), 2u);
    again.append(readLedgerLines(src, 2, 100)["entries"]);
    EXPECT_EQ(again.size(), 4u);
}

TEST_F(CopyFixture, RefusesATamperedLineAndLeavesTheCopyUnchanged)
{
    PeerLedgerCopy c(copy);
    c.append(readLedgerLines(src, 0, 2)["entries"]);
    json rest = readLedgerLines(src, 2, 100)["entries"];
    rest[0]["body"]["hold"] = "leak-evil";
    EXPECT_THROW(c.append(rest), std::runtime_error);
    EXPECT_EQ(c.size(), 2u);
}

TEST_F(CopyFixture, RefusesAGapAndARewrittenHistory)
{
    PeerLedgerCopy c(copy);
    c.append(readLedgerLines(src, 0, 2)["entries"]);
    EXPECT_THROW(c.append(readLedgerLines(src, 3, 100)["entries"]), std::runtime_error);   // index 3 where 2 is expected
    EXPECT_THROW(c.append(readLedgerLines(src, 0, 1)["entries"]), std::runtime_error);     // a repeat
    EXPECT_EQ(c.size(), 2u);
}

TEST_F(CopyFixture, ABrokenCopyFileIsMovedAsideAndStartsEmpty)
{
    { std::ofstream(copy) << "{\"not\":\"a ledger line\"}\n"; }
    PeerLedgerCopy c(copy);
    EXPECT_EQ(c.size(), 0u);
    EXPECT_TRUE(fs::exists(copy.string() + ".bad"));
}

TEST(Heartbeat, RoundTripsAndRejectsMalformed)
{
    auto h = Heartbeat::fromJson(hb("a", Role::Active, 3, 7).toJson());
    EXPECT_EQ(h.id, "a"); EXPECT_EQ(h.role, Role::Active); EXPECT_EQ(h.epoch, 3u); EXPECT_EQ(h.ledgerSize, 7u);
    EXPECT_THROW(Heartbeat::fromJson(json{{"id", "a"}}), std::exception);
    EXPECT_THROW(Heartbeat::fromJson(json{{"id", "a"}, {"role", "boss"}, {"epoch", 1}, {"ledger_size", 0}}), std::exception);
}

TEST(HttpServer, AnswersAGetThroughTheCoordinatorsOwnClientAndRefusesOtherMethods)
{
    HttpServer s;
    s.start("127.0.0.1", 0, [](const std::string& t) { return t == "/peer/heartbeat" ? std::make_pair(200, std::string("{\"ok\":true}")) : std::make_pair(404, std::string("{}")); });
    std::string hp = "127.0.0.1:" + std::to_string(s.port());
    auto r = httpRequest(hp, "GET", "/peer/heartbeat", "", 2000);
    EXPECT_EQ(r.status, 200);
    EXPECT_EQ(json::parse(r.body)["ok"], true);
    EXPECT_EQ(httpRequest(hp, "GET", "/nope", "", 2000).status, 404);
    EXPECT_EQ(httpRequest(hp, "POST", "/peer/heartbeat", "{}", 2000).status, 400);
    s.stop();
    EXPECT_EQ(httpRequest(hp, "GET", "/peer/heartbeat", "", 500).status, 0);
}
