// approvals_test.cpp — P07a task 5: releasing a hold needs signed approvals from different people in the right roles. Plain English: a typed name, the same
// person twice, the wrong role, an approval for another hold or an older setting of the same hold, an expired or reused approval, and a damaged roster are all
// refused with their own reason; the right approvals release the hold and the ledger names the approvers by key id. Test keys only.
#include <gtest/gtest.h>
#include "ledger_helper.hpp"

#include <filesystem>

#include "approver_helper.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

struct ApprovalFixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-approvals-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    testkit::TestApprovers people;
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    int64_t t = 1700000000;
    void start()
    {
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-22T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });
        people.arm(*c);
    }
    void SetUp() override
    {
        fs::remove(file);
        start();
        c->onFacility({{"kind", "leak"}, {"name", "tray"}, {"level", "critical"}, {"state", "asserted"}}); // opens the leak-critical hold
        ASSERT_NE(c->holdSetAt("leak-critical"), 0u);
    }
    json ap(size_t who, const std::string& nonce, int64_t expires = 1700000900, const std::string& hold = "leak-critical", uint64_t setAt = 0)
    {
        return people.approval(who, hold, setAt ? setAt : c->holdSetAt(hold), nonce, expires);
    }
    size_t count(const std::string& type) { size_t n = 0; for (auto& e : allEntries(*ledger)) if (e.type == type) ++n; return n; }
    std::string N(int i) { char b[33]; snprintf(b, sizeof b, "%032x", i); return b; }
};

TEST_F(ApprovalFixture, TwoPeopleInTheRequiredRolesReleaseTheHoldAndTheLedgerNamesThem)
{
    auto r = c->releaseHold("leak-critical", json::array({ap(0, N(1)), ap(2, N(2))})); // alice safety-officer + carol facility-engineer
    ASSERT_TRUE(r.released) << r.reason << " " << r.detail;
    EXPECT_TRUE(c->holds().empty());
    const auto e = allEntries(*ledger).back();
    EXPECT_EQ(e.type, "hold_released");
    EXPECT_EQ(e.body["approvers"], json::array({"alice", "carol"}));
    EXPECT_FALSE(e.body.contains("by"));                                                    // no free-text identity any more
}

TEST_F(ApprovalFixture, NoApprovalsMeansNoRelease)
{
    auto r = c->releaseHold("leak-critical", json::array());
    EXPECT_FALSE(r.released);
    EXPECT_EQ(r.reason, "too-few");
    EXPECT_EQ(c->holds().size(), 1u);
    EXPECT_EQ(count("release_refused"), 1u);
}

TEST_F(ApprovalFixture, OneApprovalIsNotEnough)
{
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({ap(0, N(1))})).reason, "too-few");
}

TEST_F(ApprovalFixture, TheSamePersonTwiceIsRefused)
{
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({ap(0, N(1)), ap(0, N(2))})).reason, "same-person");
}

TEST_F(ApprovalFixture, TheWrongRolesAreRefused)
{
    auto r = c->releaseHold("leak-critical", json::array({ap(1, N(1)), ap(3, N(2))})); // operator + security-officer, leak needs safety-officer + facility-engineer
    EXPECT_EQ(r.reason, "wrong-roles");
    EXPECT_EQ(c->holds().size(), 1u);
}

TEST_F(ApprovalFixture, ASignatureForAnotherHoldIsRefused)
{
    auto a = ap(0, N(1), 1700000900, "drain-recommended", c->holdSetAt("leak-critical"));
    a["approver"] = "alice";
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({a, ap(2, N(2))})).reason, "bad-signature");
}

TEST_F(ApprovalFixture, AnApprovalForAnEarlierSettingOfTheSameHoldIsRefused)
{
    auto stale = ap(0, N(1), 1700000900, "leak-critical", c->holdSetAt("leak-critical") - 1);
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({stale, ap(2, N(2))})).reason, "bad-signature");
}

TEST_F(ApprovalFixture, ExpiredApprovalsAreRefused)
{
    t += 7200;
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({ap(0, N(1)), ap(2, N(2))})).reason, "expired");
}

TEST_F(ApprovalFixture, AnApprovalCannotBeUsedTwiceNotEvenAfterARestart)
{
    auto first = json::array({ap(0, N(1)), ap(2, N(2))});
    ASSERT_TRUE(c->releaseHold("leak-critical", first).released);
    // the same hold is set again (a new leak): the old approvals are for the old setting and the nonces are spent
    c->onFacility({{"kind", "leak"}, {"name", "tray"}, {"level", "critical"}, {"state", "deasserted"}});
    c->onFacility({{"kind", "leak"}, {"name", "tray"}, {"level", "critical"}, {"state", "asserted"}});
    ASSERT_NE(c->holdSetAt("leak-critical"), 0u);
    EXPECT_NE(c->releaseHold("leak-critical", first).reason, "ok");
    start();                                                                                // the Coordinator restarts and rebuilds its memory from the ledger
    auto again = c->releaseHold("leak-critical", json::array({ap(0, N(1)), ap(2, N(3))}));  // nonce 1 reused with a fresh signature for the new setting
    EXPECT_EQ(again.reason, "replayed");
}

TEST_F(ApprovalFixture, UnknownPeopleAreRefused)
{
    auto a = ap(0, N(1)); a["approver"] = "mallory";
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({a, ap(2, N(2))})).reason, "unknown-approver");
}

TEST_F(ApprovalFixture, ADamagedOrMissingRosterReleasesNothing)
{
    std::ofstream(people.roster) << "{}";
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({ap(0, N(1)), ap(2, N(2))})).reason, "bad-roster");
    fs::remove(people.roster);
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({ap(0, N(3)), ap(2, N(4))})).reason, "bad-roster");
    EXPECT_EQ(c->holds().size(), 1u);
}

TEST_F(ApprovalFixture, ARosterSignedByAnotherKeyIsRefused)
{
    testkit::TestApprovers other;                   // a different provisioning key writes a roster to the same path, listing the same people
    std::ifstream in(other.roster); std::string text((std::istreambuf_iterator<char>(in)), {});
    std::ofstream(people.roster) << text;
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({ap(0, N(1)), ap(2, N(2))})).reason, "bad-roster");
}

TEST_F(ApprovalFixture, MalformedApprovalsAreRefusedWithAMessageNotACrash)
{
    std::vector<json> bad = {json::array({1, 2}), json::array({json::object(), json::object()}), json("text"), json::array({{{"approver", 5}, {"nonce", "x"}, {"expires", 1}, {"signature", "y"}}, {{"approver", "a"}}}),
                             json::array({{{"approver", "alice"}, {"nonce", "zz"}, {"expires", 1}, {"signature", "00"}}, {{"approver", "carol"}, {"nonce", "zz"}, {"expires", 1}, {"signature", "00"}}})};
    for (auto& b : bad)
    {
        auto r = c->releaseHold("leak-critical", b);
        EXPECT_FALSE(r.released);
    }
    EXPECT_EQ(c->holds().size(), 1u);
}

TEST_F(ApprovalFixture, AHoldNeedsThePerHoldRolesAndTheDefaultAppliesToTheRest)
{
    c->onCperEvent({{"severity", "fatal"}, {"section_type", "processor"}});               // some rule sets 'drain-recommended' (default roles operator + safety-officer)
    if (c->holdSetAt("drain-recommended") == 0) GTEST_SKIP() << "this rule set did not open the hold";
    EXPECT_TRUE(c->releaseHold("drain-recommended", json::array({ap(1, N(1), 1700000900, "drain-recommended"), ap(0, N(2), 1700000900, "drain-recommended")})).released);
}


TEST_F(ApprovalFixture, ApprovalsAreBoundToThisBmcAndHaveAShortLife)
{
    c->setApprovalPolicy(people.roster.string(), toHex(people.provisioning.publicKey()), "bmc-one");
    auto signedFor = [&](const std::string& bmc, size_t who, const std::string& nonce, int64_t expires) {
        Bytes msg = approvalMessage("leak-critical", c->holdSetAt("leak-critical"), nonce, expires, people.people[who].first, bmc);
        return json{{"approver", people.people[who].first}, {"nonce", nonce}, {"expires", expires}, {"signature", toHex(people.keys[who]->sign(msg))}};
    };
    // a pair signed for another BMC (or none) does not work here
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({signedFor("bmc-two", 0, N(1), 1700000900), signedFor("bmc-two", 2, N(2), 1700000900)})).reason, "bad-signature");
    // an approval valid for days is refused even though everything else is right
    EXPECT_EQ(c->releaseHold("leak-critical", json::array({signedFor("bmc-one", 0, N(3), 1700000000 + 86400), signedFor("bmc-one", 2, N(4), 1700000900)})).reason, "too-long");
    EXPECT_TRUE(c->releaseHold("leak-critical", json::array({signedFor("bmc-one", 0, N(5), 1700000900), signedFor("bmc-one", 2, N(6), 1700000900)})).released);
}
