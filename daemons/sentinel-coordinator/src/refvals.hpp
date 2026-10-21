// refvals.hpp — known-good firmware measurements ("reference values") and the parser for what a device reports.
// Plain English: the list of fingerprints a genuine device's firmware must have, signed by whoever provisioned this
// BMC, so a tampered list is refused. A host tool turns a CoRIM (the IETF format for such lists) into this small
// signed file, because the BMC's flash is too small for a full CoRIM toolchain (docs/adr/0017).
// File format "sentinel.refvals/v1" (JSON): {format, device_class, source, measurements: {"<index>": "<hex>"}, key_id, signature}
// signature = Ed25519 over the canonical JSON of the object without "signature" (same canonical form as the ledger).
#pragma once
#include <map>
#include <string>
#include <vector>

#include "crypto.hpp"

namespace sentinel
{

struct RefValues
{
    std::string deviceClass;
    std::string source;                    // e.g. "corim:<sha256 of the CoRIM file>"
    std::string firmwareVersion;           // optional (P07): which firmware version these values describe, e.g. "1.1.0"
    std::map<unsigned, std::string> value; // measurement block index -> expected value (lower-case hex)
    std::string bundleSha256;              // fingerprint of the file as read (goes into the ledger)
    bool present() const { return !value.empty(); }
};

/// Throws std::invalid_argument with a plain message if the file is missing, malformed or the signature does not verify.
RefValues loadRefValues(const std::string& path, const Bytes& provisioningPublicKey);

struct MeasurementBlock
{
    unsigned index = 0;
    unsigned valueType = 0; // DMTF value-type byte (bit 7 = raw bitstream instead of a digest)
    Bytes value;
};

/// Parses a concatenation of SPDM measurement blocks: index(1) spec(1) size(2, LE) | valueType(1) valueSize(2, LE) value.
/// Throws std::invalid_argument if the bytes are truncated or inconsistent.
std::vector<MeasurementBlock> parseMeasurementBlocks(const Bytes& blob);

} // namespace sentinel
