// release.hpp — the signed release list: "which firmware packages may be installed on this device class".
// Plain English: before a single byte of a firmware package is sent to a device, the BMC asks: is this exact file on a list that the
// release signer signed, still valid, not revoked, not older than the minimum? If not, the answer is no and the reason is written down.
// File format "sentinel.release/v1" (JSON): {format, device_class, issued, expires, min_version, releases:[{version, sha256, rollback_of?}],
// revoked:[sha256], key_id, signature}. signature = Ed25519 over the canonical JSON of the object without "signature" (same form as the ledger).
// The release key is a different key from the provisioning key (a different role). Docs: docs/adr/0034 (P07a), docs/security/threat-model.md (T1).
// Emulated, test keys; real key custody needs hardware.
#pragma once
#include <cstdint>
#include <string>
#include <vector>

#include "crypto.hpp"

namespace sentinel
{

struct ReleaseEntry
{
    std::string version;
    std::string sha256;     // lower-case hex of the whole package file
    std::string rollbackOf; // if set: this package is the signed way back from that running version
    std::string imageSha256; // lower-case hex SHA-256 of the component image inside the package (what the device will hold); the activation permit is bound to it
};

struct ReleaseManifest
{
    std::string deviceClass;
    int64_t issued = 0;
    int64_t expires = 0;
    std::string minVersion;
    std::vector<ReleaseEntry> releases;
    std::vector<std::string> revoked;
    std::string fileSha256; // fingerprint of the file as read (goes into the ledger)
};

/// Throws std::invalid_argument ("unsigned", "bad-signature: ..." or a plain format message) if the file is missing, malformed or not signed by `releasePub`.
ReleaseManifest loadReleaseManifest(const std::string& path, const Bytes& releasePub);

struct ReleaseVerdict
{
    bool allowed = false;
    std::string reason; // machine word: ok, ok-rollback, wrong-device-class, not-yet-valid, expired, revoked, unlisted, below-minimum, bad-version
    std::string detail; // one plain sentence
};

/// Is a package with this SHA-256 and version allowed on `deviceClass` right now? `runningVersion` may be empty. All refusals carry a reason.
ReleaseVerdict checkRelease(const ReleaseManifest& m, const std::string& deviceClass, const std::string& packageSha256, const std::string& packageVersion,
                            const std::string& runningVersion, int64_t now);

/// The entry for this package hash, or nullptr.
const ReleaseEntry* findRelease(const ReleaseManifest& m, const std::string& packageSha256);

/// Compares dotted numeric versions ("1.10.0" > "1.9.0"). Throws std::invalid_argument if either has a non-numeric part or is empty.
int compareVersions(const std::string& a, const std::string& b);

} // namespace sentinel
