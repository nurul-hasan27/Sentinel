// ledger.hpp — the evidence ledger: an append-only, hash-chained log with signed checkpoints.
// Plain English: a black box. Every event, decision and hold is written as one line; each line carries the
// fingerprint of the line before it, so changing or removing any line breaks every fingerprint after it.
// From time to time the ledger signs a "checkpoint" (how many lines there are and a fingerprint of all of them),
// so even a careful forger who rewrites the fingerprints cannot also forge the signature.
// Format (see docs/adr/0012): line = canonical JSON {index, ts, type, body, prev_hash, hash};
// hash = SHA-256(0x00 || canonical JSON of the line without "hash") (RFC 9162 leaf hash);
// Merkle root per RFC 9162 over the line hashes; checkpoint = C2SP signed note (Ed25519).
// P09 amendment 1 (docs/phases/P09-closure-polish-soak/AMENDMENT-1-ledger-rotation.md, ADR 0052): the file format is unchanged, but the ledger
// no longer keeps every line in memory. It keeps the length, the last hash, the Merkle "frontier" (about log2(n) hashes) and one file position
// per 64 lines; older lines are read back from the file when someone asks, and every line read is checked again.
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

/// RFC 9162 compact range: the roots of the perfect sub-trees that make up the first n leaves (at most log2(n) hashes). root() equals merkleRoot() of the same leaves.
class MerkleFrontier
{
  public:
    void push(const Bytes& leaf);
    Bytes root() const;
    size_t size() const { return count_; }

  private:
    struct Node
    {
        Bytes hash;
        unsigned height;
    };
    std::vector<Node> stack_;
    size_t count_ = 0;
};

class Ledger
{
  public:
    using Clock = std::function<std::string()>; // returns an ISO-8601 UTC timestamp
    /// Opens (or creates) the ledger file; an existing file must be an intact chain, otherwise throws.
    Ledger(std::filesystem::path file, const Ed25519Key* key, std::string origin, Clock clock);

    LedgerEntry append(const std::string& type, const nlohmann::json& body);
    /// Appends a `checkpoint` entry and returns the signed note text (also written next to the ledger as <file>.checkpoint).
    std::string checkpoint();
    size_t size() const { return size_; }
    /// Entries [from, to) read back from the file; each line's hash and its link to the line before are checked again, and the last line must be the head we verified.
    /// Throws std::runtime_error if the file no longer matches what was verified at start-up, std::out_of_range if to > size().
    std::vector<LedgerEntry> read(size_t from, size_t to) const;
    /// Streams every entry (one at a time, so memory stays flat) in order, with the same checks as read().
    void forEach(const std::function<void(const LedgerEntry&)>& visit) const;
    /// Merkle root of the first n entries: from the frontier when n == size(), otherwise recomputed by streaming the first n lines from the file.
    Bytes root(size_t n) const;
    std::string noteText(size_t n) const; // "<origin>\n<size>\n<base64 root>\n"
    /// A signed note for the first n entries (n <= size) WITHOUT appending anything: what the off-box witness is sent every few seconds. Throws if there is no key.
    std::string signedNoteFor(size_t n) const;

  private:
    void write(const LedgerEntry& e);
    void readRange(size_t from, size_t to, const std::function<void(const LedgerEntry&)>& visit) const;
    std::filesystem::path file_;
    const Ed25519Key* key_;
    std::string origin_;
    Clock clock_;
    size_t size_ = 0;
    std::string head_;                 // hash of the last entry (64 zeros while empty)
    uint64_t fileEnd_ = 0;             // byte position after the last entry we wrote or verified
    std::vector<uint64_t> marks_;      // marks_[k] = byte position where entry k * 64 starts
    MerkleFrontier frontier_;
};

std::string computeEntryHash(const LedgerEntry& e);
/// Signed note for `text` with Ed25519 key named `name` (C2SP signed-note).
std::string signNote(const std::string& text, const std::string& name, const Ed25519Key& key);

} // namespace sentinel
