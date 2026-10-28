// update_test.cpp — P07: firmware versions in reference values, update records, the update-rolled-back hold and the stage/activate rules.
#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>

#include "approver_helper.hpp"
#include "coordinator.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

static sentinel::testkit::TestApprovers& people() { static sentinel::testkit::TestApprovers p; return p; }
static bool releaseAs(sentinel::Coordinator& c, const std::string& hold) { people().arm(c); return people().releaseAll(c, hold).released; }

namespace
{
std::string block(unsigned index, const std::string& valueHex)
{
    Bytes v = fromHex(valueHex);
    Bytes b = {static_cast<uint8_t>(index), 1, static_cast<uint8_t>((v.size() + 3) & 0xFF), static_cast<uint8_t>((v.size() + 3) >> 8), 0,
               static_cast<uint8_t>(v.size() & 0xFF), static_cast<uint8_t>(v.size() >> 8)};
    b.insert(b.end(), v.begin(), v.end());
    return toHex(b);
}
std::string hex64(uint8_t fill) { return std::string(128, "0123456789abcdef"[fill & 15]); }

fs::path writeBundle(const fs::path& file, const Ed25519Key& key, json measurements, const std::string& version)
{
    json body = {{"format", "sentinel.refvals/v1"}, {"device_class", "test-accel"}, {"source", "corim:test-" + version}, {"measurements", measurements}, {"key_id", "t"},
                 {"firmware_version", version}};
    std::string canon = canonicalJson(body);
    body["signature"] = base64(key.sign(Bytes(canon.begin(), canon.end())));
    std::ofstream(file) << body.dump(2);
    return file;
}
} // namespace

struct UpdFixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-upd-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    Ed25519Key prov = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    int64_t t = 1000;
    void SetUp() override
    {
        fs::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-22T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });
        auto a = writeBundle(fs::temp_directory_path() / "sentinel-upd-100.json", prov, {{"1", hex64(1)}, {"2", hex64(2)}}, "1.0.0");
        auto b = writeBundle(fs::temp_directory_path() / "sentinel-upd-110.json", prov, {{"1", hex64(3)}, {"2", hex64(4)}}, "1.1.0");
        c->setRefValues(loadRefValues(a.string(), prov.publicKey()));
        c->addRefValues(loadRefValues(b.string(), prov.publicKey()));
    }
    json device(const std::string& m1, const std::string& m2) { return {{"device", "gpu0"}, {"identity", "success"}, {"measurements_hex", block(1, m1) + block(2, m2)}}; }
};

TEST_F(UpdFixture, EachKnownVersionMatchesAndNamesItself)
{
    auto old = c->onAttestation(device(hex64(1), hex64(2)));
    EXPECT_EQ(old.verdict, "trusted");
    EXPECT_EQ(old.firmwareVersion, "1.0.0");
    auto nw = c->onAttestation(device(hex64(3), hex64(4)));
    EXPECT_EQ(nw.verdict, "trusted");
    EXPECT_EQ(nw.firmwareVersion, "1.1.0");
    auto la = c->lastAttestation("gpu0");
    ASSERT_TRUE(la.has_value());
    EXPECT_EQ(la->firmwareVersion, "1.1.0");
    EXPECT_EQ(la->verdict, "trusted");
    EXPECT_FALSE(c->lastAttestation("gpu9").has_value());
}

TEST_F(UpdFixture, UnknownFirmwareMatchesNoSetAndIsQuarantined)
{
    auto r = c->onAttestation(device(hex64(5), hex64(6)));
    EXPECT_EQ(r.verdict, "quarantine");
    EXPECT_EQ(r.measurements, "mismatch");
    EXPECT_EQ(r.firmwareVersion, "");
    EXPECT_EQ(r.holdName, "device-untrusted:gpu0");
}

TEST_F(UpdFixture, MixedBlocksFromTwoVersionsDoNotMatch)
{
    auto r = c->onAttestation(device(hex64(1), hex64(4)));   // block 1 from 1.0.0, block 2 from 1.1.0: no single known-good set
    EXPECT_EQ(r.measurements, "mismatch");
    EXPECT_EQ(r.verdict, "quarantine");
}

TEST_F(UpdFixture, UpdateRecordsAreWhitelistedAndRolledBackOpensTheHold)
{
    uint64_t first = c->onUpdateRecord("update_staged", {{"device", "gpu0"}, {"to", "1.1.0"}});
    EXPECT_EQ(c->onUpdateRecord("update_activated", {{"device", "gpu0"}}), first + 1) << "each record is one ledger entry";
    EXPECT_NO_THROW(c->onUpdateRecord("firmware_drift", {{"device", "gpu0"}, {"confirmed", "1.1.0"}, {"running", "1.0.0"}}));
    EXPECT_NO_THROW(c->onUpdateRecord("config_restored", {{"file", "/etc/sentinel/rules.json"}}));
    EXPECT_NO_THROW(c->onUpdateRecord("update_wait_resumed", {{"device", "gpu0"}, {"version", "1.1.0"}}));            // P09: the boot-time resume unit
    EXPECT_NO_THROW(c->onUpdateRecord("lane_recovered", {{"lane", "i2c"}, {"old_eid", 9}, {"new_eid", 9}}));            // P09: the lane watcher
    EXPECT_NO_THROW(c->onUpdateRecord("lane_recovery_failed", {{"lane", "i2c"}, {"reason", "no answer"}}));
    EXPECT_THROW(c->onUpdateRecord("ledger_clear", json::object()), std::invalid_argument);
    EXPECT_THROW(c->onUpdateRecord("update_staged", json::array()), std::invalid_argument);
    EXPECT_TRUE(c->holds().empty());
    c->onUpdateRecord("update_rolled_back", {{"device", "gpu0"}, {"reason", "new firmware did not attest"}});
    ASSERT_EQ(c->holds().size(), 1u);
    EXPECT_EQ(c->holds()[0].name, "update-rolled-back");
    EXPECT_NE(c->holds()[0].text.find("new firmware did not attest"), std::string::npos);
    c->onUpdateRecord("update_rolled_back", {{"device", "gpu0"}});          // a second one does not open a second hold
    EXPECT_EQ(c->holds().size(), 1u);
}

TEST_F(UpdFixture, RolledBackHoldBlocksStagingAndActivationUntilAPersonReleasesIt)
{
    EXPECT_EQ(c->decide("firmware.stage").verdict, "allow");
    c->onUpdateRecord("update_rolled_back", {{"device", "gpu0"}});
    EXPECT_EQ(c->decide("firmware.stage").verdict, "defer");
    EXPECT_EQ(c->decide("firmware.activate").verdict, "defer");
    EXPECT_EQ(c->decide("firmware.rollback").verdict, "allow") << "a rollback is never blocked by the hold it creates";
    people().arm(*c);
    EXPECT_FALSE(c->releaseHold("update-rolled-back", nlohmann::json::array()).released);           // a hold is not released by nobody
    EXPECT_TRUE(releaseAs(*c, "update-rolled-back"));
    EXPECT_EQ(c->decide("firmware.stage").verdict, "allow");
}

TEST_F(UpdFixture, StagingIsAllowedDuringALeakButActivationWaits)
{
    json leak = {{"kind", "leak"}, {"name", "tray"}, {"level", "critical"}, {"state", "asserted"}};
    c->onFacility(leak);
    EXPECT_EQ(c->decide("firmware.activate").verdict, "defer");
    EXPECT_EQ(c->decide("firmware.stage").verdict, "allow") << "copying the image to the inactive bank does not disturb the device";
}

TEST_F(UpdFixture, QuarantinedDeviceCannotBeStagedOrActivatedButCanBeRolledBack)
{
    c->onAttestation(device(hex64(5), hex64(6)));
    EXPECT_EQ(c->decide("firmware.stage", {{"device", "gpu0"}}).verdict, "deny");
    EXPECT_EQ(c->decide("firmware.activate", {{"device", "gpu0"}}).verdict, "deny");
    auto rb = c->decide("firmware.rollback", {{"device", "gpu0"}});
    EXPECT_EQ(rb.verdict, "allow");
    EXPECT_EQ(rb.ruleId, "rollback-always-allowed") << "the policy is a visible rule, not the fall-through default";
}

TEST_F(UpdFixture, HoldFromARollbackSurvivesARestart)
{
    c->onUpdateRecord("update_rolled_back", {{"device", "gpu0"}});
    Coordinator again(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });
    ASSERT_EQ(again.holds().size(), 1u);
    EXPECT_EQ(again.decide("firmware.activate").verdict, "defer");
}

TEST_F(UpdFixture, AnUnavailableLedgerKeyHoldBlocksStagingAndActivationButNotARollbackOrTheLeakResponse)
{
    // the daemon writes this hold when the TPM cannot open the key (main.cpp); a restart restores it from the ledger like any hold
    ledger->append("hold_set", {{"hold", "ledger-key-unavailable"}, {"text", "the ledger signing key cannot be opened"}, {"rule", "key-unavailable"}, {"about", 0}});
    Coordinator again(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });
    ASSERT_EQ(again.holds().size(), 1u);
    EXPECT_EQ(again.decide("firmware.stage").verdict, "defer");
    EXPECT_EQ(again.decide("firmware.activate").verdict, "defer");
    EXPECT_EQ(again.decide("firmware.rollback").verdict, "allow") << "putting the old firmware back is never blocked by this hold";
    auto leak = again.onFacility({{"kind", "leak"}, {"name", "tray"}, {"level", "critical"}, {"state", "asserted"}});
    EXPECT_EQ(leak.ruleId, "leak-critical") << "the leak response does not depend on the key";
}
