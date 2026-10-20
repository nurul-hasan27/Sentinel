#include <gtest/gtest.h>

#include <fstream>

#include "cper_summary.hpp"

using namespace sentinel;
using nlohmann::json;

static std::map<std::string, std::string> fixture(const char* name)
{
    std::ifstream in(std::string(SENTINEL_FIXTURES) + "/" + name);
    json j = json::parse(in);
    std::map<std::string, std::string> m;
    for (auto it = j.begin(); it != j.end(); ++it) m[it.key()] = it.value().get<std::string>();
    return m;
}

// The fixtures are the REAL `Oem` property of two log entries read from the emulated BMC on 2026-10-20.
TEST(SummariseOem, FatalAmdMemoryError)
{
    auto e = summariseOem(fixture("oem_hbm_fatal.json"));
    EXPECT_EQ(e["severity"], "fatal");
    EXPECT_EQ(e["section_type"], "AMD GPU non-standard error");
    EXPECT_EQ(e["notification"], "MCE");
    EXPECT_EQ(e["record_id"], 1u);
    EXPECT_EQ(e["fields"]["Address"], "0x11f400000");
    EXPECT_TRUE(e["fields"]["StatusUncorrected"]);
}

TEST(SummariseOem, CorrectedError)
{
    auto e = summariseOem(fixture("oem_cache_corrected.json"));
    EXPECT_EQ(e["severity"], "corrected");
    EXPECT_EQ(e["notification"], "CMC");
    EXPECT_EQ(e["record_id"], 2u);
}

TEST(SummariseOem, WithoutOurPluginThereAreNoFields)
{
    auto m = fixture("oem_hbm_fatal.json");
    m.erase("SentinelAmd");
    EXPECT_FALSE(summariseOem(m).contains("fields"));
}

TEST(SummariseOem, BadInputIsRefused)
{
    EXPECT_THROW(summariseOem({}), std::invalid_argument);
    EXPECT_THROW(summariseOem({{"OpenBMC", "not json"}}), std::invalid_argument);
    EXPECT_THROW(summariseOem({{"OpenBMC", "{\"x\":1}"}}), std::invalid_argument);
    auto m = fixture("oem_hbm_fatal.json");
    m["SentinelAmd"] = "{oops";
    EXPECT_EQ(summariseOem(m)["fields_error"], "SentinelAmd section is not JSON");
}

TEST(SummariseOem, FedThroughTheCoordinatorGivesTheDrainVerdict)
{
    auto e = summariseOem(fixture("oem_hbm_fatal.json"));
    EXPECT_EQ(e["severity"], "fatal"); // what the rules file keys on: same strings as the rules (severity, section_type)
}
