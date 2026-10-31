// release_test.cpp — P07a task 2: the signed release list. Plain English: every way a package can be wrong is refused with its own reason, and a
// correct one is allowed. Test keys only. Docs: docs/adr/0034, docs/phases/P07a-closure-and-bmc-update/PLAN.md section 7 (E30).
#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>
#include <functional>
#include <vector>

#include "coordinator.hpp"
#include "ledger.hpp"
#include "ledger_helper.hpp"
#include "release.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

namespace
{
const std::string H1(64, 'a'), H2(64, 'b'), H3(64, 'c'), H4(64, 'd');

json baseBody()
{
    return {{"format", "sentinel.release/v1"}, {"device_class", "test-accel"}, {"issued", 1000}, {"expires", 5000}, {"min_version", "1.0.0"},
            {"releases", json::array({{{"version", "1.0.0"}, {"sha256", H1}}, {{"version", "1.1.0"}, {"sha256", H2}}, {{"version", "0.9.0"}, {"sha256", H3}, {"rollback_of", "1.0.0"}}})},
            {"revoked", json::array()}, {"key_id", "t"}};
}

fs::path write(const std::string& name, json body, const Ed25519Key* key)
{
    auto file = fs::temp_directory_path() / ("sentinel-rel-" + name + ".json");
    if (key)
    {
        std::string canon = canonicalJson(body);
        body["signature"] = base64(key->sign(Bytes(canon.begin(), canon.end())));
    }
    std::ofstream(file) << body.dump(2);
    return file;
}
} // namespace

struct RelFixture : ::testing::Test
{
    Ed25519Key key = Ed25519Key::generate();
    Ed25519Key other = Ed25519Key::generate();
    ReleaseManifest load(const std::string& n, json b, const Ed25519Key* signer) { return loadReleaseManifest(write(n, b, signer).string(), key.publicKey()); }
    ReleaseManifest good() { return load("good", baseBody(), &key); }
};

TEST_F(RelFixture, ListedPackageIsAllowed)
{
    auto v = checkRelease(good(), "test-accel", H2, "1.1.0", "1.0.0", 2000);
    EXPECT_TRUE(v.allowed);
    EXPECT_EQ(v.reason, "ok");
}

TEST_F(RelFixture, UnsignedListIsRefused)
{
    try { load("unsigned", baseBody(), nullptr); FAIL(); }
    catch (const std::invalid_argument& e) { EXPECT_EQ(std::string(e.what()).rfind("unsigned", 0), 0u); }
}

TEST_F(RelFixture, WrongKeyIsRefused)
{
    try { load("wrongkey", baseBody(), &other); FAIL(); }
    catch (const std::invalid_argument& e) { EXPECT_EQ(std::string(e.what()).rfind("bad-signature", 0), 0u); }
}

TEST_F(RelFixture, ChangedListIsRefused)
{
    auto file = write("changed", baseBody(), &key);
    std::ifstream rd(file);
    json doc = json::parse(rd);
    doc["min_version"] = "0.1.0"; // an attacker lowers the minimum after signing
    std::ofstream(file) << doc.dump(2);
    try { loadReleaseManifest(file.string(), key.publicKey()); FAIL(); }
    catch (const std::invalid_argument& e) { EXPECT_EQ(std::string(e.what()).rfind("bad-signature", 0), 0u); }
}

TEST_F(RelFixture, ModifiedPackageIsNotOnTheList)
{
    auto v = checkRelease(good(), "test-accel", H4, "1.1.0", "1.0.0", 2000);
    EXPECT_FALSE(v.allowed);
    EXPECT_EQ(v.reason, "unlisted");
}

TEST_F(RelFixture, PackageVersionMustMatchTheList)
{
    auto v = checkRelease(good(), "test-accel", H2, "1.0.0", "1.0.0", 2000); // the file's own header claims 1.0.0 but the list says 1.1.0
    EXPECT_FALSE(v.allowed);
    EXPECT_EQ(v.reason, "unlisted");
}

TEST_F(RelFixture, ExpiredAndNotYetValid)
{
    auto m = good();
    EXPECT_EQ(checkRelease(m, "test-accel", H2, "", "1.0.0", 5001).reason, "expired");
    EXPECT_EQ(checkRelease(m, "test-accel", H2, "", "1.0.0", 999).reason, "not-yet-valid");
    EXPECT_TRUE(checkRelease(m, "test-accel", H2, "", "1.0.0", 5000).allowed); // the last second still counts
}

TEST_F(RelFixture, RevokedPackageIsRefusedEvenIfListed)
{
    auto b = baseBody();
    b["revoked"] = json::array({H2});
    auto v = checkRelease(load("revoked", b, &key), "test-accel", H2, "1.1.0", "1.0.0", 2000);
    EXPECT_FALSE(v.allowed);
    EXPECT_EQ(v.reason, "revoked");
}

TEST_F(RelFixture, BelowMinimumIsRefusedUnlessItIsTheSignedWayBack)
{
    auto b = baseBody();
    b["min_version"] = "1.0.0";
    auto m = load("min", b, &key);
    EXPECT_EQ(checkRelease(m, "test-accel", H3, "0.9.0", "1.1.0", 2000).reason, "below-minimum"); // rollback_of 1.0.0, but 1.1.0 is running
    EXPECT_EQ(checkRelease(m, "test-accel", H3, "0.9.0", "", 2000).reason, "below-minimum");      // nothing known about the running version
    auto ok = checkRelease(m, "test-accel", H3, "0.9.0", "1.0.0", 2000);
    EXPECT_TRUE(ok.allowed);
    EXPECT_EQ(ok.reason, "ok-rollback");
}

TEST_F(RelFixture, WrongDeviceClassIsRefused)
{
    EXPECT_EQ(checkRelease(good(), "other-accel", H2, "1.1.0", "1.0.0", 2000).reason, "wrong-device-class");
}

TEST_F(RelFixture, MalformedListsAreRefusedWithAMessageNotACrash)
{
    auto cases = std::vector<std::pair<std::string, std::function<void(json&)>>>{
        {"nofmt", [](json& b) { b["format"] = "x"; }},
        {"fmtnum", [](json& b) { b["format"] = 1; }},              // fuzzer finding: a number where text is expected
        {"classnum", [](json& b) { b["device_class"] = 7; }},
        {"rollnum", [](json& b) { b["releases"][2]["rollback_of"] = 3; }},
        {"nodev", [](json& b) { b.erase("device_class"); }},
        {"badmin", [](json& b) { b["min_version"] = "one"; }},
        {"expiry", [](json& b) { b["expires"] = 10; }},
        {"hexlen", [](json& b) { b["releases"][0]["sha256"] = "abc"; }},
        {"upper", [](json& b) { b["releases"][0]["sha256"] = std::string(64, 'A'); }},
        {"dup", [](json& b) { b["releases"][1]["sha256"] = H1; }},
        {"badrev", [](json& b) { b["revoked"] = json::array({5}); }},
        {"norel", [](json& b) { b["releases"] = "none"; }},
        {"badver", [](json& b) { b["releases"][0]["version"] = "1..0"; }},
        {"hugever", [](json& b) { b["releases"][0]["version"] = "99999999999999"; }},
    };
    for (auto& [name, mutate] : cases)
    {
        auto b = baseBody();
        mutate(b);
        EXPECT_THROW(load("mal-" + name, b, &key), std::invalid_argument) << name;
    }
}

TEST_F(RelFixture, NotJsonAndMissingFile)
{
    auto file = fs::temp_directory_path() / "sentinel-rel-garbage.json";
    std::ofstream(file) << "{{{ not json";
    EXPECT_THROW(loadReleaseManifest(file.string(), key.publicKey()), std::invalid_argument);
    EXPECT_THROW(loadReleaseManifest("/nonexistent/release.json", key.publicKey()), std::invalid_argument);
}

TEST(Versions, CompareNumerically)
{
    EXPECT_LT(compareVersions("1.9.0", "1.10.0"), 0);
    EXPECT_EQ(compareVersions("1.0", "1.0.0"), 0);
    EXPECT_GT(compareVersions("2.0.0", "1.99.99"), 0);
    EXPECT_THROW(compareVersions("1.x", "1.0"), std::invalid_argument);
    EXPECT_THROW(compareVersions("", "1.0"), std::invalid_argument);
}

// ---- the Coordinator asks the list and writes the answer to the ledger ----
struct RelCoordFixture : ::testing::Test
{
    fs::path ledgerFile = fs::temp_directory_path() / "sentinel-relc-test.jsonl";
    Ed25519Key ledgerKey = Ed25519Key::generate();
    Ed25519Key rel = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    int64_t t = 2000;
    fs::path list = fs::temp_directory_path() / "sentinel-relc-list.json";
    void SetUp() override
    {
        fs::remove(ledgerFile);
        ledger = std::make_unique<Ledger>(ledgerFile, &ledgerKey, "sentinel-test", [] { return std::string("2026-10-22T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });
        auto f = write("relc", baseBody(), &rel);
        fs::copy_file(f, list, fs::copy_options::overwrite_existing);
        c->setReleasePolicy(list.string(), toHex(rel.publicKey()));
    }
    json ask(const std::string& hash, const std::string& version = "1.1.0") { return {{"device", "acc0"}, {"device_class", "test-accel"}, {"sha256", hash}, {"version", version}, {"running_version", "1.0.0"}}; }
    size_t count(const std::string& type) { size_t n = 0; for (auto& e : allEntries(*ledger)) if (e.type == type) ++n; return n; }
};

TEST_F(RelCoordFixture, AllowedPackageIsRecorded)
{
    auto r = c->checkRelease(ask(H2));
    EXPECT_TRUE(r.allowed);
    EXPECT_EQ(count("release_checked"), 1u);
    EXPECT_EQ(count("update_failed"), 0u);
}

TEST_F(RelCoordFixture, RefusedPackageIsRecordedTwiceOverAndNothingIsAllowed)
{
    auto r = c->checkRelease(ask(H4));
    EXPECT_FALSE(r.allowed);
    EXPECT_EQ(r.reason, "unlisted");
    EXPECT_EQ(count("release_checked"), 1u);
    EXPECT_EQ(count("update_failed"), 1u);
}

TEST_F(RelCoordFixture, NoKeyMeansEverythingIsRefused)
{
    c->setReleasePolicy(list.string(), "");
    auto r = c->checkRelease(ask(H2));
    EXPECT_FALSE(r.allowed);
    EXPECT_EQ(r.reason, "no-release-key");
}

TEST_F(RelCoordFixture, ListIsReadAgainAtEveryCheckSoARevocationTakesEffectAtOnce)
{
    EXPECT_TRUE(c->checkRelease(ask(H2)).allowed);
    auto b = baseBody();
    b["revoked"] = json::array({H2});
    fs::copy_file(write("relc2", b, &rel), list, fs::copy_options::overwrite_existing);
    auto r = c->checkRelease(ask(H2));
    EXPECT_FALSE(r.allowed);
    EXPECT_EQ(r.reason, "revoked");
}

TEST_F(RelCoordFixture, DeletedOrReplacedListFailsClosed)
{
    fs::remove(list);
    auto r = c->checkRelease(ask(H2));
    EXPECT_FALSE(r.allowed);
    EXPECT_EQ(r.reason, "bad-list");
    std::ofstream(list) << "{}"; // an attacker with root writes an empty file
    EXPECT_FALSE(c->checkRelease(ask(H2)).allowed);
}

TEST_F(RelCoordFixture, ExpiryUsesTheCoordinatorClock)
{
    t = 6000;
    EXPECT_EQ(c->checkRelease(ask(H2)).reason, "expired");
}


TEST_F(RelFixture, ADuplicateKeyInTheJsonTakesTheLastValueAndStillMustVerify)
{
    // two "min_version" keys in the signed text: the parser keeps one value; whichever it keeps, the signature (over the canonical form) must match it
    auto file = write("dupkey", baseBody(), &key);
    std::ifstream in(file); std::string text((std::istreambuf_iterator<char>(in)), {});
    auto pos = text.find("\"min_version\"");
    text.insert(pos, "\"min_version\": \"0.0.1\", ");
    std::ofstream(file) << text;
    try { auto m = loadReleaseManifest(file.string(), key.publicKey()); EXPECT_EQ(m.minVersion, "1.0.0"); }       // the real value was the last one and the signature matches it
    catch (const std::invalid_argument&) { SUCCEED(); }                                                         // or the parser refuses: both are safe
}

TEST_F(RelFixture, TruncatedAndOversizedListsAreRefusedWithAMessage)
{
    auto file = write("full", baseBody(), &key);
    std::ifstream in(file); std::string text((std::istreambuf_iterator<char>(in)), {});
    for (size_t cut : {size_t(0), size_t(1), text.size() / 2, text.size() - 1})
    {
        std::ofstream(file) << text.substr(0, cut);
        EXPECT_THROW(loadReleaseManifest(file.string(), key.publicKey()), std::invalid_argument) << cut;
    }
    std::ofstream(file) << std::string(2 * 1024 * 1024, ' ');
    EXPECT_THROW(loadReleaseManifest(file.string(), key.publicKey()), std::invalid_argument);
}

TEST_F(RelFixture, TheImageDigestIsOptionalButMustBeHexWhenGiven)
{
    auto b = baseBody(); b["releases"][1]["image_sha256"] = H4;
    EXPECT_EQ(load("img", b, &key).releases[1].imageSha256, H4);
    b["releases"][1]["image_sha256"] = "xyz";
    EXPECT_THROW(load("imgbad", b, &key), std::invalid_argument);
}

TEST_F(RelCoordFixture, AnOlderListIsRefusedOnceANewerOneWasAccepted)
{
    auto older = baseBody(); older["issued"] = 900;                 // valid, unexpired, correctly signed, but issued before the list in use (1000)
    auto newer = baseBody(); newer["issued"] = 1500; newer["revoked"] = json::array({H2});
    fs::copy_file(write("newer", newer, &rel), list, fs::copy_options::overwrite_existing);
    EXPECT_EQ(c->checkRelease(ask(H2)).reason, "revoked");        // the newer list revokes H2
    fs::copy_file(write("older", older, &rel), list, fs::copy_options::overwrite_existing);
    auto r = c->checkRelease(ask(H2));
    EXPECT_FALSE(r.allowed);                                       // the older list would allow H2 again: it must not
    EXPECT_EQ(r.reason, "stale-list");
    c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });      // restart: the newest 'issued' is rebuilt from the ledger
    c->setReleasePolicy(list.string(), toHex(rel.publicKey()));
    EXPECT_EQ(c->checkRelease(ask(H2)).reason, "stale-list");
}

// --- P09: hold release by two different logged-in Redfish users (the caller's unit must be bmcweb) ----------------------------------------------------
TEST(UnitFromCgroup, FindsTheServiceLeaf)
{
    EXPECT_EQ(unitFromCgroup("0::/system.slice/bmcweb.service\n"), "bmcweb.service");
    EXPECT_EQ(unitFromCgroup("12:cpu:/x\n0::/user.slice/user-0.slice/session-1.scope\n"), "");
    EXPECT_EQ(unitFromCgroup("0::/system.slice/sentinel-coordinator.service\n"), "sentinel-coordinator.service");
    EXPECT_EQ(unitFromCgroup(""), "");
}

struct IdFixture : ::testing::Test
{
    std::filesystem::path file = std::filesystem::temp_directory_path() / "sentinel-id-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    int64_t t = 1000;
    void SetUp() override
    {
        std::filesystem::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-28T10:00:00Z"); });
        ledger->append("hold_set", {{"hold", "leak-critical"}, {"text", "water"}, {"rule", "leak-critical"}, {"about", 0}});
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [this] { return t; });
    }
};

TEST_F(IdFixture, TwoDifferentLoggedInUsersReleaseTheHoldOneDoesNot)
{
    auto a = c->approveHoldRelease("leak-critical", "alice", "Operator", "bmcweb.service");
    EXPECT_FALSE(a.released);
    EXPECT_EQ(a.reason, "pending");
    ASSERT_EQ(c->holds().size(), 1u);
    auto b = c->approveHoldRelease("leak-critical", "bob", "Administrator", "bmcweb.service");
    EXPECT_TRUE(b.released) << b.reason << " " << b.detail;
    EXPECT_TRUE(c->holds().empty());
    bool sawRelease = false, sawApproval = false;
    for (const auto& e : allEntries(*ledger))
    {
        if (e.type == "hold_released" && e.body.value("via", "") == "redfish-identity") { sawRelease = true; EXPECT_EQ(e.body["approvers"].size(), 2u); EXPECT_EQ(e.body["approvers"][0]["user"], "alice"); }
        if (e.type == "hold_release_approved") sawApproval = true;
    }
    EXPECT_TRUE(sawRelease && sawApproval);
}

TEST_F(IdFixture, TheBmcsOwnPrivilegeNamesAreUnderstood)
{
    auto a = c->approveHoldRelease("leak-critical", "alice", "priv-operator", "bmcweb.service");
    EXPECT_EQ(a.reason, "pending") << a.detail;
    auto ro = c->approveHoldRelease("leak-critical", "carol", "priv-user", "bmcweb.service");
    EXPECT_EQ(ro.reason, "role-not-allowed");
    auto b = c->approveHoldRelease("leak-critical", "bob", "priv-admin", "bmcweb.service");
    EXPECT_TRUE(b.released) << b.reason << " " << b.detail;
}

TEST_F(IdFixture, TheSamePersonTwiceDoesNotCountTwice)
{
    c->approveHoldRelease("leak-critical", "alice", "Operator", "bmcweb.service");
    auto again = c->approveHoldRelease("leak-critical", "alice", "Operator", "bmcweb.service");
    EXPECT_FALSE(again.released);
    EXPECT_EQ(again.reason, "same-person");
    EXPECT_EQ(c->holds().size(), 1u);
}

TEST_F(IdFixture, ACallerThatIsNotBmcwebIsRefusedEvenWithAGoodRoleAndName)
{
    for (const char* unit : {"", "sshd.service", "sentinel-update-window-123.service"})
    {
        auto r = c->approveHoldRelease("leak-critical", "alice", "Administrator", unit);
        EXPECT_FALSE(r.released);
        EXPECT_EQ(r.reason, "caller-not-bmcweb");
    }
    EXPECT_EQ(c->holds().size(), 1u);
}

TEST_F(IdFixture, AReadOnlyRoleCannotApprove)
{
    auto r = c->approveHoldRelease("leak-critical", "carol", "ReadOnly", "bmcweb.service");
    EXPECT_EQ(r.reason, "role-not-allowed");
    auto n = c->approveHoldRelease("leak-critical", "", "Operator", "bmcweb.service");
    EXPECT_EQ(n.reason, "no-user");
}

TEST_F(IdFixture, ApprovalsRunOutAfterTheWindow)
{
    c->approveHoldRelease("leak-critical", "alice", "Operator", "bmcweb.service");
    t += 601;
    auto b = c->approveHoldRelease("leak-critical", "bob", "Operator", "bmcweb.service");
    EXPECT_FALSE(b.released) << "alice's approval is too old";
    EXPECT_EQ(b.reason, "pending");
}

TEST_F(IdFixture, NoSuchHoldIsSaidPlainly)
{
    EXPECT_EQ(c->approveHoldRelease("nothing", "alice", "Operator", "bmcweb.service").reason, "no-such-hold");
}
