// release_test.cpp — P07a task 2: the signed release list. Plain English: every way a package can be wrong is refused with its own reason, and a
// correct one is allowed. Test keys only. Docs: docs/adr/0034, docs/phases/P07a-closure-and-bmc-update/PLAN.md section 7 (E30).
#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>
#include <functional>
#include <vector>

#include "ledger.hpp"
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
