// cper_summary.hpp — turn the raw bytes of a CPER record into the small "event" the Coordinator reasons about.
// Plain English: reads only the standard header of the error report (how bad, what kind, which section types),
// plus the decoded AMD fields when an AMD section is present. Written defensively: a malformed record is rejected
// with an exception, never read past its end.
#pragma once
#include <nlohmann/json.hpp>

#include <cstdint>
#include <map>
#include <span>
#include <string>

namespace sentinel
{

/// Builds {severity, section_type, notification, record_id, raw_sha256, section_count, sections:[{type,guid}], fields?}.
/// severity is one of fatal | recoverable | corrected | informational. Throws std::invalid_argument / std::out_of_range.
nlohmann::json summariseCper(std::span<const uint8_t> record);

/// Same event, built from the `Oem` property of a processed log entry (`Logging.Extension.CPER.Processed`): the CPER
/// processor's own decoding under key "OpenBMC" (libcper JSON) and, if present, our AMD plugin's fields under
/// "SentinelAmd". Used by the daemon, which sees the processor's output rather than the raw bytes. Throws
/// std::invalid_argument when the "OpenBMC" entry is missing or is not the expected CPER JSON.
nlohmann::json summariseOem(const std::map<std::string, std::string>& oem);

} // namespace sentinel
