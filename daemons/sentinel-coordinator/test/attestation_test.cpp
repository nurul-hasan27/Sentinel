#include <gtest/gtest.h>
#include "ledger_helper.hpp"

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
// one measurement block as an SPDM device reports it: index, spec, size(LE) | valueType, valueSize(LE), value
std::string block(unsigned index, const std::string& valueHex)
{
    Bytes v = fromHex(valueHex);
    Bytes b = {static_cast<uint8_t>(index), 1, static_cast<uint8_t>((v.size() + 3) & 0xFF), static_cast<uint8_t>((v.size() + 3) >> 8), 0,
               static_cast<uint8_t>(v.size() & 0xFF), static_cast<uint8_t>(v.size() >> 8)};
    b.insert(b.end(), v.begin(), v.end());
    return toHex(b);
}
std::string hex64(uint8_t fill) { return std::string(128, "0123456789abcdef"[fill & 15]); }

fs::path writeBundle(const fs::path& file, const Ed25519Key& key, json measurements)
{
    json body = {{"format", "sentinel.refvals/v1"}, {"device_class", "test-accel"}, {"source", "corim:test"}, {"measurements", measurements}, {"key_id", "t"}};
    std::string canon = canonicalJson(body);
    body["signature"] = base64(key.sign(Bytes(canon.begin(), canon.end())));
    std::ofstream(file) << body.dump(2);
    return file;
}
} // namespace

struct AttFixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-att-test.jsonl";
    fs::path bundle = fs::temp_directory_path() / "sentinel-att-refvals.json";
    Ed25519Key key = Ed25519Key::generate();      // ledger key
    Ed25519Key prov = Ed25519Key::generate();     // provisioning key (signs reference values)
    std::unique_ptr<Ledger> ledger;
    std::unique_ptr<Coordinator> c;
    void SetUp() override
    {
        fs::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-21T10:00:00Z"); });
        c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [] { return int64_t(1000); });
        writeBundle(bundle, prov, {{"1", hex64(1)}, {"2", hex64(2)}});
        c->setRefValues(loadRefValues(bundle.string(), prov.publicKey()));
    }
    json genuine() { return {{"device", "gpu0"}, {"endpoint", "9"}, {"identity", "success"}, {"measurements_hex", block(1, hex64(1)) + block(2, hex64(2))}}; }
};

TEST_F(AttFixture, GenuineDeviceWithMatchingMeasurementsIsTrustedAndSetsNoHold)
{
    auto r = c->onAttestation(genuine());
    EXPECT_EQ(r.verdict, "trusted");
    EXPECT_EQ(r.ruleId, "attest-trusted");
    EXPECT_TRUE(r.holdName.empty());
    EXPECT_EQ(c->decide("firmware.activate", {{"device", "gpu0"}}).verdict, "allow");
}

TEST_F(AttFixture, FailedIdentityIsRejectedAndQuarantined)
{
    json in = genuine();
    in["identity"] = "failed";
    auto r = c->onAttestation(in);
    EXPECT_EQ(r.verdict, "rejected");
    EXPECT_EQ(r.holdName, "device-untrusted:gpu0");
    EXPECT_EQ(c->decide("firmware.activate", {{"device", "gpu0"}}).verdict, "deny");
    EXPECT_EQ(c->decide("device.use", {{"device", "gpu0"}}).verdict, "deny");
    EXPECT_EQ(c->decide("firmware.activate", {{"device", "gpu1"}}).verdict, "allow") << "another device is not affected";
    EXPECT_EQ(c->decide("firmware.activate").verdict, "allow") << "an action without a device is not affected";
}

TEST_F(AttFixture, ChangedFirmwareMeasurementIsQuarantinedAndNamesTheBlock)
{
    json in = genuine();
    in["measurements_hex"] = block(1, hex64(1)) + block(2, hex64(9));
    auto r = c->onAttestation(in);
    EXPECT_EQ(r.verdict, "quarantine");
    EXPECT_EQ(r.measurements, "mismatch");
    EXPECT_EQ(r.mismatchedBlocks, std::vector<unsigned>{2});
    EXPECT_EQ(c->decide("firmware.activate", {{"device", "gpu0"}}).verdict, "deny");
}

TEST_F(AttFixture, MissingRequiredBlockIsQuarantined)
{
    json in = genuine();
    in["measurements_hex"] = block(1, hex64(1));
    EXPECT_EQ(c->onAttestation(in).measurements, "missing");
    json none = genuine();
    none.erase("measurements_hex");
    none["device"] = "gpu1";
    auto r = c->onAttestation(none);
    EXPECT_EQ(r.verdict, "quarantine");
    EXPECT_EQ(r.measurements, "missing");
}

TEST_F(AttFixture, NoReferenceValuesMeansNotTrusted)
{
    c->setRefValues(RefValues{});
    auto r = c->onAttestation(genuine());
    EXPECT_EQ(r.measurements, "no-reference");
    EXPECT_EQ(r.verdict, "quarantine");
}

TEST_F(AttFixture, UnfinishedIdentityCheckIsPendingWithoutHold)
{
    json in = genuine();
    in["identity"] = "unknown";
    auto r = c->onAttestation(in);
    EXPECT_EQ(r.verdict, "pending");
    EXPECT_TRUE(r.holdName.empty());
}

TEST_F(AttFixture, QuarantineSurvivesARestartAndCanBeReleasedByAPerson)
{
    json in = genuine();
    in["identity"] = "failed";
    c->onAttestation(in);
    c.reset();
    ledger = std::make_unique<Ledger>(file, &key, "sentinel-test", [] { return std::string("2026-10-21T10:00:00Z"); });
    c = std::make_unique<Coordinator>(RuleSet::load(SENTINEL_RULES_JSON), *ledger, [] { return int64_t(1000); });
    EXPECT_EQ(c->decide("firmware.activate", {{"device", "gpu0"}}).verdict, "deny");
    EXPECT_TRUE(releaseAs(*c, "device-untrusted:gpu0"));
    EXPECT_EQ(c->decide("firmware.activate", {{"device", "gpu0"}}).verdict, "allow");
}

TEST_F(AttFixture, EveryAttestationStepIsInTheLedger)
{
    json in = genuine();
    in["identity"] = "failed";
    c->onAttestation(in);
    std::vector<std::string> types;
    for (auto& e : allEntries(*ledger)) types.push_back(e.type);
    EXPECT_EQ(types, (std::vector<std::string>{"attestation_received", "verdict", "hold_set"}));
    EXPECT_EQ(allEntries(*ledger)[0].body["refvals_sha256"], c->refValues().bundleSha256);
}

TEST_F(AttFixture, TruncatedMeasurementDataIsRefusedNotGuessed)
{
    json in = genuine();
    in["measurements_hex"] = block(1, hex64(1)).substr(0, 40);
    EXPECT_THROW(c->onAttestation(in), std::invalid_argument);
}

TEST(RefValues, ChangedOrWronglySignedFilesAreRefused)
{
    Ed25519Key prov = Ed25519Key::generate(), other = Ed25519Key::generate();
    fs::path f = fs::temp_directory_path() / "sentinel-refvals-sig.json";
    writeBundle(f, prov, {{"1", hex64(1)}});
    EXPECT_NO_THROW(loadRefValues(f.string(), prov.publicKey()));
    EXPECT_THROW(loadRefValues(f.string(), other.publicKey()), std::invalid_argument) << "signed by someone else";
    std::string text;
    { std::ifstream in(f); text.assign(std::istreambuf_iterator<char>(in), {}); }
    auto pos = text.find(hex64(1));
    text[pos] = 'f';                                                       // change one reference value
    std::ofstream(f) << text;
    EXPECT_THROW(loadRefValues(f.string(), prov.publicKey()), std::invalid_argument) << "edited after signing";
    EXPECT_THROW(loadRefValues("/nonexistent/refvals.json", prov.publicKey()), std::invalid_argument);
}

TEST(RefValues, ParserRejectsInconsistentBlocks)
{
    EXPECT_THROW(parseMeasurementBlocks(fromHex("01010400")), std::invalid_argument);      // size says 4 but nothing follows
    EXPECT_THROW(parseMeasurementBlocks(fromHex("010103000005")), std::invalid_argument); // value size 5 inside a 3-byte block
    EXPECT_EQ(parseMeasurementBlocks(fromHex(block(3, "aabb"))).at(0).value, fromHex("aabb"));
}

TEST(RefValues, ThirtyThousandCorruptedMeasurementBlobsNeverCrashTheParser)
{
    // A device controls these bytes. Valid blobs are mutated at random (flips, truncations, extensions); the parser must either
    // return consistent blocks or throw std::invalid_argument, never read out of bounds (run under ASan/UBSan by `make cpp-sanitize`).
    std::string valid = block(1, hex64(1)) + block(2, hex64(2)) + block(3, "aabbcc");
    Bytes base = fromHex(valid);
    uint32_t state = 12345;
    auto next = [&] { state = state * 1664525u + 1013904223u; return state >> 8; };
    unsigned accepted = 0, refused = 0;
    for (int i = 0; i < 30000; ++i)
    {
        Bytes b = base;
        unsigned flips = next() % 6;
        for (unsigned k = 0; k < flips && !b.empty(); ++k) b[next() % b.size()] ^= static_cast<uint8_t>(1u << (next() % 8));
        if (next() % 3 == 0 && !b.empty()) b.resize(next() % b.size());
        if (next() % 5 == 0) for (unsigned k = next() % 40; k > 0; --k) b.push_back(static_cast<uint8_t>(next()));
        try
        {
            auto blocks = parseMeasurementBlocks(b);
            size_t total = 0;
            for (auto& m : blocks) total += 4 + 3 + m.value.size();
            ASSERT_EQ(total, b.size()) << "accepted blocks must account for every byte";
            ++accepted;
        }
        catch (const std::invalid_argument&) { ++refused; }
    }
    EXPECT_GT(accepted, 0u);
    EXPECT_GT(refused, 0u);
}
