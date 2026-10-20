#include <gtest/gtest.h>

#include <vector>

#include "amd_decode.hpp"

using namespace sentinel::amd;

static std::vector<uint8_t> record(bool amd = true)
{
    std::vector<uint8_t> r(128 + 72 + 272, 0);
    std::memcpy(r.data(), "CPER", 4);
    r[10] = 1;
    uint8_t* d = r.data() + 128;
    uint32_t off = 200, len = 272;
    std::memcpy(d, &off, 4);
    std::memcpy(d + 4, &len, 4);
    if (amd) std::memcpy(d + 16, kGpuNonstdGuid, 16);
    std::memcpy(r.data() + 200 + 16, "FW-TEST", 7);
    uint32_t regs[32] = {};
    regs[2] = 0; regs[3] = 0xB4000000; regs[4] = 0x1F400000; regs[5] = 1; regs[12] = 0xDEAD0001;
    std::memcpy(r.data() + 200 + 144, regs, sizeof regs);
    return r;
}

TEST(AmdDecode, DecodesTheDocumentedFields)
{
    auto j = decodeRecord(record());
    ASSERT_EQ(j["Sections"].size(), 1u);
    auto& s = j["Sections"][0];
    EXPECT_EQ(s["FirmwareId"], "FW-TEST");
    EXPECT_EQ(s["AcaStatus"], "0xb400000000000000");
    EXPECT_TRUE(s["StatusValid"]);
    EXPECT_TRUE(s["StatusUncorrected"]);
    EXPECT_EQ(s["Address"], "0x11f400000");
    EXPECT_EQ(s["Syndrome"], "0xdead0001");
}

TEST(AmdDecode, RecordWithoutAmdSectionGivesEmptyList)
{
    EXPECT_TRUE(decodeRecord(record(false))["Sections"].empty());
}

TEST(AmdDecode, MalformedInputIsRejectedNotRead)
{
    EXPECT_THROW(decodeRecord(std::vector<uint8_t>(10, 0)), std::invalid_argument);
    auto bad = record();
    bad[0] = 'X';
    EXPECT_THROW(decodeRecord(bad), std::invalid_argument);
    auto trunc = record();
    trunc.resize(250); // section runs past the end
    EXPECT_THROW(decodeRecord(trunc), std::out_of_range);
    auto huge = record();
    uint32_t off = 0xFFFFFFF0u;
    std::memcpy(huge.data() + 128, &off, 4); // offset+len overflows 32 bits
    EXPECT_THROW(decodeRecord(huge), std::out_of_range);
    auto many = record();
    many[10] = 200; // claims 200 descriptors
    EXPECT_THROW(decodeRecord(many), std::out_of_range);
}

#include <random>

TEST(AmdDecode, RandomCorruptionNeverCrashesOrReadsOutside)
{
    // 30,000 corrupted copies of a valid record: the only allowed outcomes are a result or one of the two documented
    // exceptions. Run under AddressSanitizer + UBSan (make cpp-sanitize) so any out-of-bounds read aborts the test.
    std::mt19937 rng(12345);
    auto base = record();
    int ok = 0, rejected = 0;
    for (int i = 0; i < 30000; ++i)
    {
        auto r = base;
        int flips = 1 + rng() % 6;
        for (int f = 0; f < flips; ++f) r[rng() % r.size()] = static_cast<uint8_t>(rng());
        if (rng() % 5 == 0) r.resize(rng() % (r.size() + 1));
        try { decodeRecord(r); ++ok; }
        catch (const std::invalid_argument&) { ++rejected; }
        catch (const std::out_of_range&) { ++rejected; }
        catch (const nlohmann::json::exception&) { FAIL() << "json exception escaped at iteration " << i; }
    }
    EXPECT_GT(ok, 1000);
    EXPECT_GT(rejected, 1000);
}
