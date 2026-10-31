// ledger.hpp — the evidence ledger: an append-only, hash-chained log with signed checkpoints.
// Plain English: a black box. Every event, decision and hold is written as one line; each line carries the
// fingerprint of the line before it, so changing or removing any line breaks every fingerprint after it.
// From time to time the ledger signs a "checkpoint" (how many lines there are and a fingerprint of all of them),
// so even a careful forger who rewrites the fingerprints cannot also forge the signature.
// Format (see docs/adr/0012): line = canonical JSON {index, ts, type, body, prev_hash, hash};
// hash = SHA-256(0x00 || canonical JSON of the line without "hash") (RFC 9162 leaf hash);
// Merkle root per RFC 9162 over the line hashes; checkpoint = C2SP signed note (Ed25519).
#pragma once
#include <nlohmann/json.hpp>

#include <filesystem>
#include <functional>
#include <string>
#include <vector>

#include "crypto.hpp"

namespace sentinel
{

struct LedgerEntry
{
    uint64_t index = 0;
    std::string ts;
    std::string type;
    nlohmann::json body;
    std::string prevHash;
    std::string hash;
    nlohmann::json toJson() const;
};

/// Canonical JSON: keys sorted, no spaces, UTF-8 as is. Python equivalent: json.dumps(x, sort_keys=True, separators=(",",":"), ensure_ascii=False).
std::string canonicalJson(const nlohmann::json& j);
/// RFC 9162 section 2.1.1: Merkle tree hash over already-computed leaf hashes (32-byte values).
Bytes merkleRoot(const std::vector<Bytes>& leaves);

class Ledger
{
  public:
    using Clock = std::function<std::string()>; // returns an ISO-8601 UTC timestamp
    /// Opens (or creates) the ledger file; an existing file must be an intact chain, otherwise throws.
    Ledger(std::filesystem::path file, const Ed25519Key* key, std::string origin, Clock clock);

    LedgerEntry append(const std::string& type, const nlohmann::json& body);
    /// Appends a `checkpoint` entry and returns the signed note text (also written next to the ledger as <file>.checkpoint).
    std::string checkpoint();
    size_t size() const { return entries_.size(); }
    const std::vector<LedgerEntry>& entries() const { return entries_; }
    Bytes root(size_t n) const;
    std::string noteText(size_t n) const; // "<origin>\n<size>\n<base64 root>\n"
    /// A signed note for the first n entries (n <= size) WITHOUT appending anything: what the off-box witness is sent every few seconds. Throws if there is no key.
    std::string signedNoteFor(size_t n) const;

  private:
    void write(const LedgerEntry& e);
    std::filesystem::path file_;
    const Ed25519Key* key_;
    std::string origin_;
    Clock clock_;
    std::vector<LedgerEntry> entries_;
    std::vector<Bytes> leaves_;
};

std::string computeEntryHash(const LedgerEntry& e);
/// Signed note for `text` with Ed25519 key named `name` (C2SP signed-note).
std::string signNote(const std::string& text, const std::string& name, const Ed25519Key& key);

} // namespace sentinel
