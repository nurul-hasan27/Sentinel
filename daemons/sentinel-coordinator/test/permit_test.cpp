// permit_test.cpp — P07a task 4 (revised after the independent review): the Coordinator hands out an activation permit only after an allow decision, and the permit is
// bound to the exact component image that the signed release list names for the package. Plain English: no permit during a leak hold, none for a package that is not on
// the list or has no image digest there, a signed single-use permit otherwise (115 bytes: kind, nonce, time, lifetime, image digest, signature), every issue and refusal
// written to the ledger. The Python tests check that the pretend device accepts exactly these bytes. Test keys only.
#include <gtest/gtest.h>
#include "ledger_helper.hpp"

#include <filesystem>
#include <fstream>

#include "coordinator.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

namespace
{
const std::string PKG(64, 'a'), IMG(64, 'b'), PKG2(64, 'c');
}

struct PermitFixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-permit-test.jsonl";
    fs::path list = fs::temp_directory_path() / "sentinel-permit-list.json";
    Ed25519Key key = Ed25519Key::generate();
    Ed25519Key relKey = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    int64_t t = 1700000000;
    void writeList(json releases)
    {
        json body = {{"format", "sentinel.release/v1"}, {"device_class", "test-accel"}, {"issued", 1000}, {"expires", 4102444800}, {"min_version", "1.0.0"}, {"releases", releases}, {"revoked", json::array()}, {"key_id", "t"}};
        std::string canon = canonicalJson(body);
        body["signature"] = base64(relKey.sign(Bytes(canon.begin(), canon.end())));
        std::ofstream(list) << body.dump(2);
    }
    void SetUp() override
    {
        fs::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-22T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });
        c->setPermitSigner([this](const Bytes& m) { return key.sign(m); });
        writeList(json::array({{{"version", "1.1.0"}, {"sha256", PKG}, {"image_sha256", IMG}}, {{"version", "1.2.0"}, {"sha256", PKG2}}}));      // PKG2 has no image digest
        c->setReleasePolicy(list.string(), toHex(relKey.publicKey()));
    }
    size_t count(const std::string& type) { size_t n = 0; for (auto& e : allEntries(*ledger)) if (e.type == type) ++n; return n; }
    json ctx(const std::string& pkg = PKG) { return {{"device", "1_9"}, {"package_sha256", pkg}}; }
};

TEST_F(PermitFixture, AllowedActivationGetsASignedPermitBoundToTheImage)
{
    auto r = c->issuePermit("firmware.activate", ctx());
    ASSERT_EQ(r.verdict, "allow") << r.text;
    Bytes tok = fromHex(r.tokenHex);
    ASSERT_EQ(tok.size(), 115u);
    EXPECT_EQ(tok[0], 1);
    uint64_t issued = 0;
    for (int i = 0; i < 8; ++i) issued = (issued << 8) | tok[9 + i];
    EXPECT_EQ(issued, 1700000000u);
    EXPECT_EQ((tok[17] << 8) | tok[18], 600);
    EXPECT_EQ(toHex(Bytes(tok.begin() + 19, tok.begin() + 51)), IMG);                       // the image digest is inside the signed part
    Bytes head(tok.begin(), tok.begin() + 51), sig(tok.begin() + 51, tok.end());
    std::string domain("sentinel-permit/v2\0", 19);
    Bytes msg(domain.begin(), domain.end());
    msg.insert(msg.end(), head.begin(), head.end());
    EXPECT_TRUE(Ed25519Key::verify(key.publicKey(), msg, sig));
    EXPECT_EQ(count("permit_issued"), 1u);
}

TEST_F(PermitFixture, RollbackPermitHasItsOwnKind)
{
    auto r = c->issuePermit("firmware.rollback", ctx());
    ASSERT_EQ(r.verdict, "allow");
    EXPECT_EQ(fromHex(r.tokenHex)[0], 2);
}

TEST_F(PermitFixture, EveryPermitIsDifferent)
{
    auto a = c->issuePermit("firmware.activate", ctx()), b = c->issuePermit("firmware.activate", ctx());
    EXPECT_NE(a.tokenHex, b.tokenHex);
}

TEST_F(PermitFixture, NoPermitForAPackageNotOnTheListOrWithoutAnImageDigestOrWithoutAPackage)
{
    EXPECT_EQ(c->issuePermit("firmware.activate", ctx(std::string(64, 'd'))).verdict, "error");           // not on the list
    EXPECT_EQ(c->issuePermit("firmware.activate", ctx(PKG2)).verdict, "error");                            // listed, but no image digest
    EXPECT_EQ(c->issuePermit("firmware.activate", {{"device", "1_9"}}).verdict, "error");                  // no package named at all
    EXPECT_EQ(count("permit_issued"), 0u);
    EXPECT_EQ(count("permit_refused"), 3u);
}

TEST_F(PermitFixture, ABrokenListMeansNoPermit)
{
    std::ofstream(list) << "{}";
    EXPECT_EQ(c->issuePermit("firmware.activate", ctx()).verdict, "error");
}

TEST_F(PermitFixture, ACriticalLeakMeansNoPermit)
{
    c->onFacility({{"kind", "leak"}, {"name", "tray"}, {"level", "critical"}, {"state", "asserted"}});
    auto r = c->issuePermit("firmware.activate", ctx());
    EXPECT_NE(r.verdict, "allow");
    EXPECT_TRUE(r.tokenHex.empty());
    EXPECT_EQ(count("permit_issued"), 0u);
}

TEST_F(PermitFixture, OtherActionsAndBadLifetimesAreNotPermitted)
{
    EXPECT_THROW(c->issuePermit("firmware.stage", ctx()), std::invalid_argument);
    EXPECT_THROW(c->issuePermit("firmware.activate", ctx(), 0), std::invalid_argument);
    EXPECT_THROW(c->issuePermit("firmware.activate", ctx(), 901), std::invalid_argument);
}

TEST_F(PermitFixture, WithoutAKeyNoPermitIsIssuedAndTheRefusalIsRecorded)
{
    c->setPermitSigner(nullptr);
    auto r = c->issuePermit("firmware.activate", ctx());
    EXPECT_EQ(r.verdict, "error");
    EXPECT_TRUE(r.tokenHex.empty());
    EXPECT_EQ(count("permit_refused"), 1u);
}
