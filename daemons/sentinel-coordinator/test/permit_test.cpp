// permit_test.cpp — P07a task 4: the Coordinator hands out an activation permit only after an allow decision. Plain English: no permit during a leak hold, a
// signed single-use permit otherwise, every issue written to the ledger. The Python tests check that the pretend device accepts exactly these bytes.
#include <gtest/gtest.h>

#include <filesystem>

#include "coordinator.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

struct PermitFixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-permit-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    int64_t t = 1700000000;
    void SetUp() override
    {
        fs::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-22T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });
        c->setPermitSigner([this](const Bytes& m) { return key.sign(m); });
    }
    size_t count(const std::string& type) { size_t n = 0; for (auto& e : ledger->entries()) if (e.type == type) ++n; return n; }
};

TEST_F(PermitFixture, AllowedActivationGetsASignedPermitThatTheDeviceFormatAccepts)
{
    auto r = c->issuePermit("firmware.activate", {{"device", "1_9"}});
    ASSERT_EQ(r.verdict, "allow");
    Bytes tok = fromHex(r.tokenHex);
    ASSERT_EQ(tok.size(), 83u);
    EXPECT_EQ(tok[0], 1);
    uint64_t issued = 0;
    for (int i = 0; i < 8; ++i) issued = (issued << 8) | tok[9 + i];
    EXPECT_EQ(issued, 1700000000u);
    EXPECT_EQ((tok[17] << 8) | tok[18], 600);
    Bytes head(tok.begin(), tok.begin() + 19), sig(tok.begin() + 19, tok.end());
    std::string domain("sentinel-permit/v1\0", 19);
    Bytes msg(domain.begin(), domain.end());
    msg.insert(msg.end(), head.begin(), head.end());
    EXPECT_TRUE(Ed25519Key::verify(key.publicKey(), msg, sig));
    EXPECT_EQ(count("permit_issued"), 1u);
}

TEST_F(PermitFixture, RollbackPermitHasItsOwnKind)
{
    auto r = c->issuePermit("firmware.rollback", {{"device", "1_9"}});
    ASSERT_EQ(r.verdict, "allow");
    EXPECT_EQ(fromHex(r.tokenHex)[0], 2);
}

TEST_F(PermitFixture, EveryPermitIsDifferent)
{
    auto a = c->issuePermit("firmware.activate"), b = c->issuePermit("firmware.activate");
    EXPECT_NE(a.tokenHex, b.tokenHex);
}

TEST_F(PermitFixture, ACriticalLeakMeansNoPermit)
{
    c->onFacility({{"kind", "leak"}, {"name", "tray"}, {"level", "critical"}, {"state", "asserted"}});
    auto r = c->issuePermit("firmware.activate", {{"device", "1_9"}});
    EXPECT_NE(r.verdict, "allow");
    EXPECT_TRUE(r.tokenHex.empty());
    EXPECT_EQ(count("permit_issued"), 0u);
}

TEST_F(PermitFixture, OtherActionsAndBadLifetimesAreNotPermitted)
{
    EXPECT_THROW(c->issuePermit("firmware.stage"), std::invalid_argument);
    EXPECT_THROW(c->issuePermit("firmware.activate", {}, 0), std::invalid_argument);
    EXPECT_THROW(c->issuePermit("firmware.activate", {}, 901), std::invalid_argument);
}

TEST_F(PermitFixture, WithoutAKeyNoPermitIsIssuedAndTheRefusalIsRecorded)
{
    c->setPermitSigner(nullptr);
    auto r = c->issuePermit("firmware.activate");
    EXPECT_EQ(r.verdict, "error");
    EXPECT_TRUE(r.tokenHex.empty());
    EXPECT_EQ(count("permit_refused"), 1u);
}
