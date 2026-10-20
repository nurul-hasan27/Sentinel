#include "cper_summary.hpp"

#include <cstdio>
#include <cstring>
#include <stdexcept>

#include "amd_decode.hpp"
#include "crypto.hpp"

namespace sentinel
{

using nlohmann::json;

namespace
{
std::string guidString(std::span<const uint8_t> g)
{
    char b[40];
    std::snprintf(b, sizeof b, "%02x%02x%02x%02x-%02x%02x-%02x%02x-%02x%02x-%02x%02x%02x%02x%02x%02x", g[3], g[2], g[1], g[0], g[5], g[4], g[7], g[6], g[8],
                  g[9], g[10], g[11], g[12], g[13], g[14], g[15]);
    return b;
}

std::string sectionName(const std::string& guid)
{
    if (guid == amd::kGpuNonstdGuidString) return "AMD GPU non-standard error";
    if (guid == "d995e954-bbc1-430f-ad91-b44dcb3c6f35") return "PCI Express error";
    if (guid == "a5bc1114-6f64-4ede-b863-3e83ed7c83b1") return "Memory error";
    return guid;
}

std::string notificationName(const std::string& guid)
{
    if (guid == "e8f56ffe-919c-4cc5-ba88-65abe14913bb") return "MCE";
    if (guid == "2dce8bb1-bdd7-450e-b9ad-9cf4ebd4f890") return "CMC";
    return guid;
}
} // namespace

json summariseCper(std::span<const uint8_t> rec)
{
    if (rec.size() < 128 || std::memcmp(rec.data(), "CPER", 4) != 0)
    {
        throw std::invalid_argument("not a CPER record");
    }
    uint32_t sev = rec[12] | (rec[13] << 8) | (rec[14] << 16) | (static_cast<uint32_t>(rec[15]) << 24);
    static const char* names[] = {"recoverable", "fatal", "corrected", "informational"};
    uint32_t count = rec[10] | (rec[11] << 8);
    uint64_t id = 0;
    for (int i = 7; i >= 0; --i) id = (id << 8) | rec[96 + i];

    json sections = json::array();
    for (uint32_t i = 0; i < count; ++i)
    {
        size_t d = 128 + static_cast<size_t>(i) * 72;
        if (d + 72 > rec.size()) throw std::out_of_range("section descriptor past end of record");
        std::string g = guidString(rec.subspan(d + 16, 16));
        sections.push_back({{"guid", g}, {"type", sectionName(g)}});
    }
    json out = {
        {"severity", sev < 4 ? names[sev] : "informational"},
        {"section_type", sections.empty() ? "none" : sections[0]["type"]},
        {"notification", notificationName(guidString(rec.subspan(80, 16)))},
        {"record_id", id},
        {"raw_sha256", toHex(sha256(Bytes(rec.begin(), rec.end())))},
        {"raw_bytes", rec.size()},
        {"section_count", count},
        {"sections", sections},
    };
    auto amdFields = amd::decodeRecord(rec);
    if (!amdFields["Sections"].empty())
    {
        out["fields"] = amdFields["Sections"][0];
    }
    return out;
}

} // namespace sentinel
