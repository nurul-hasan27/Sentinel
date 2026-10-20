#include "amd_decode.hpp"

#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <string>

namespace sentinel::amd
{

using nlohmann::json;

namespace
{
constexpr size_t kHeaderLen = 128;
constexpr size_t kDescLen = 72;
constexpr size_t kSectionLen = 272; // header 64 + error info 64 + context 144
constexpr size_t kRegsOffset = 128 + 16; // context starts at 128; register array at +16

uint32_t le32(std::span<const uint8_t> b, size_t o)
{
    if (o + 4 > b.size()) throw std::out_of_range("read past end of record");
    return b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (static_cast<uint32_t>(b[o + 3]) << 24);
}

std::string hex(uint64_t v, int width)
{
    char buf[32];
    std::snprintf(buf, sizeof buf, "0x%0*llx", width, static_cast<unsigned long long>(v));
    return buf;
}
} // namespace

json decodeRecord(std::span<const uint8_t> rec)
{
    if (rec.size() < kHeaderLen || std::memcmp(rec.data(), "CPER", 4) != 0)
    {
        throw std::invalid_argument("not a CPER record");
    }
    uint32_t count = rec[10] | (rec[11] << 8);
    json out = {{"Sections", json::array()}};
    for (uint32_t i = 0; i < count; ++i)
    {
        size_t d = kHeaderLen + static_cast<size_t>(i) * kDescLen;
        if (d + kDescLen > rec.size()) throw std::out_of_range("section descriptor past end of record");
        if (std::memcmp(rec.data() + d + 16, kGpuNonstdGuid, 16) != 0)
        {
            continue;
        }
        uint32_t off = le32(rec, d), len = le32(rec, d + 4);
        if (static_cast<uint64_t>(off) + len > rec.size() || len < kSectionLen)
        {
            throw std::out_of_range("AMD section outside the record or too short");
        }
        auto sec = rec.subspan(off, len);
        std::string fw(reinterpret_cast<const char*>(sec.data() + 16), 48);
        fw.resize(fw.find('\0') == std::string::npos ? fw.size() : fw.find('\0'));
        auto reg = [&](int n) { return static_cast<uint64_t>(le32(sec, kRegsOffset + n * 4)); };
        uint64_t status = (reg(3) << 32) | reg(2);
        uint64_t addr = (reg(5) << 32) | reg(4);
        uint64_t ipid = (reg(11) << 32) | reg(10);
        uint64_t synd = (reg(13) << 32) | reg(12);
        out["Sections"].push_back({
            {"SectionIndex", i},
            {"SectionType", "AMD GPU non-standard error"},
            {"FirmwareId", fw},
            {"AcaStatus", hex(status, 16)},
            {"StatusValid", ((status >> 63) & 1) != 0},
            {"StatusUncorrected", ((status >> 61) & 1) != 0},
            {"Address", hex(addr, 0)},
            {"Ipid", hex(ipid, 16)},
            {"Syndrome", hex(synd, 0)},
        });
    }
    return out;
}

} // namespace sentinel::amd
