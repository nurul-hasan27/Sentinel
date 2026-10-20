// plugin.cpp — phosphor-logging CPER decoder plugin for the AMD GPU section (API: phosphor::logging::cper::v1).
// Plain English: the CPER processor on the BMC calls this when a report contains an AMD GPU section, and the fields
// we decode here appear in the Redfish log entry under Oem -> "SentinelAmd". Built only inside the BMC image.
#include <phosphor-logging/cper.hpp>

#include "amd_decode.hpp"

namespace v1 = phosphor::logging::cper::v1;

namespace
{
const v1::Register reg{
    std::string(sentinel::amd::kGpuNonstdGuidString),
    [](v1::Type type, std::span<const std::uint8_t> raw, const v1::Oem&, std::span<const v1::Guid>) -> v1::Entry {
        // Only whole records (ContentType CPER) are decoded here; a bare section would need its own descriptor.
        if (type != v1::Type::CPER)
        {
            return {};
        }
        auto decoded = sentinel::amd::decodeRecord(raw);
        if (decoded["Sections"].empty())
        {
            return {};
        }
        return {.key = "SentinelAmd", .value = decoded};
    }};
} // namespace
