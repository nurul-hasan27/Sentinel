// amd_decode.hpp — decode the AMD GPU "non-standard error" CPER section into named fields.
// Plain English: turns the raw bytes of an AMD accelerator error report into labelled values (firmware id, status
// register bits, the faulting address, ...). Layout from the public Linux header drivers/gpu/drm/amd/include/amd_cper.h
// (MIT). All sample data in this project is simulated. No AMD-internal information is used.
#pragma once
#include <nlohmann/json.hpp>

#include <cstdint>
#include <span>

namespace sentinel::amd
{

/// Section type GUID 32AC0C78-2623-48F6-81A2-AC691780551D as it appears in CPER bytes (mixed-endian).
inline constexpr uint8_t kGpuNonstdGuid[16] = {0x78, 0x0C, 0xAC, 0x32, 0x23, 0x26, 0xF6, 0x48, 0x81, 0xA2, 0xAC, 0x69, 0x17, 0x80, 0x55, 0x1D};
inline constexpr const char* kGpuNonstdGuidString = "32ac0c78-2623-48f6-81a2-ac691780551d";

/// Decodes every AMD GPU section of a full CPER record. Returns {"Sections": [...]}; the array is empty if the record
/// has no such section. Throws std::invalid_argument for a record that is too short or has a bad signature, and
/// std::out_of_range when a section descriptor points outside the record. Never reads outside `record`.
nlohmann::json decodeRecord(std::span<const uint8_t> record);

} // namespace sentinel::amd
