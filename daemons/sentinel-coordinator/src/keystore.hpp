// keystore.hpp — where the ledger's signing key lives (P09). Plain English: in the default "file" mode the key is a file, as before. In "tpm" mode
// the key's 32-byte seed is sealed inside the TPM (a blob that only this TPM can open) and the clear file is removed; the Coordinator opens the
// seed into memory at start. If the TPM cannot open it (reset, replaced, missing), the Coordinator gets NO key and says so: it never makes a new
// key by itself. Limits: the key sits in memory while the Coordinator runs, so this protects the key at rest, not from a running root process.
// Docs: docs/adr/0046-tpm-sealed-ledger-key.md
#pragma once
#include "crypto.hpp"

#include <filesystem>
#include <optional>
#include <string>
#include <utility>

namespace sentinel
{

/// The program that talks to the TPM (`sentinel-keyseal`): `status` prints sealed|absent, `unseal` prints 64 hex characters, `seal` reads 64 hex on stdin.
class KeyHelper
{
  public:
    virtual ~KeyHelper() = default;
    virtual std::pair<int, std::string> read(const std::string& verb) = 0;                 // exit status, standard output
    virtual int write(const std::string& verb, const std::string& input) = 0;              // exit status
};

class ShellKeyHelper : public KeyHelper
{
  public:
    explicit ShellKeyHelper(std::string program) : program_(std::move(program)) {}
    std::pair<int, std::string> read(const std::string& verb) override;
    int write(const std::string& verb, const std::string& input) override;
  private:
    std::string program_;
};

struct KeyStoreConfig
{
    std::string mode = "file"; // "file" or "tpm"
    std::string helper = "/usr/bin/sentinel-keyseal";
    /// Reads `key=value` lines (mode, helper); a missing file means the defaults.
    static KeyStoreConfig load(const std::filesystem::path& file);
};

struct KeyOutcome
{
    std::optional<Ed25519Key> key;
    std::string source;  // file | tpm-sealed | tpm-migrated | tpm-provisioned | none
    std::string problem; // set when key is empty: why
};

/// The daemon's key. File mode: load or create the file (unchanged behaviour). TPM mode: open the sealed seed; if none is sealed yet, seal the
/// existing clear file (migration, same public key, the clear file is removed) or, only when the ledger is empty, a fresh key. A ledger that exists
/// without any key gives no key and a problem text. Never creates a key when a sealed one exists but cannot be opened.
KeyOutcome obtainLedgerKey(const KeyStoreConfig& cfg, const std::filesystem::path& keyFile, bool ledgerHasEntries, KeyHelper& helper);

/// The key as the small tools need it (witness sender, ledger tool): TPM mode only opens, never creates or migrates.
KeyOutcome openLedgerKey(const KeyStoreConfig& cfg, const std::filesystem::path& keyFile, KeyHelper& helper);

} // namespace sentinel
