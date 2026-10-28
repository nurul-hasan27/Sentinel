// crypto.hpp — SHA-256 and Ed25519 helpers (OpenSSL EVP). Plain English: the small cryptography the
// evidence ledger needs: fingerprints (hashes) and signatures. Software keys only (no TPM/HSM).
#pragma once
#include <array>
#include <cstdint>
#include <filesystem>
#include <string>
#include <string_view>
#include <vector>

namespace sentinel
{

using Bytes = std::vector<uint8_t>;

Bytes sha256(const Bytes& data);
/// n random bytes from OpenSSL's generator; throws std::runtime_error if it fails.
Bytes randomBytes(size_t n);
std::string toHex(const Bytes& b);
Bytes fromHex(std::string_view hex); // throws std::invalid_argument
std::string base64(const Bytes& b);

class Ed25519Key
{
  public:
    static Ed25519Key generate();
    /// P09: a key from its 32-byte seed (for a seed opened from the TPM); throws std::invalid_argument on a wrong length.
    static Ed25519Key fromSeedBytes(const Bytes& seed);
    /// Load a key stored as 64 hex characters (the 32-byte seed); create and save it (mode 0600) if absent.
    static Ed25519Key loadOrCreate(const std::filesystem::path& file);
    Bytes sign(const Bytes& msg) const;
    Bytes publicKey() const; // 32 bytes
    Bytes seed() const;      // 32 bytes
    static bool verify(const Bytes& pub, const Bytes& msg, const Bytes& sig);
    Ed25519Key(const Ed25519Key&) = delete;
    Ed25519Key& operator=(const Ed25519Key&) = delete;
    Ed25519Key(Ed25519Key&&) noexcept;
    Ed25519Key& operator=(Ed25519Key&&) noexcept;
    ~Ed25519Key();

  private:
    explicit Ed25519Key(void* pkey) : pkey_(pkey) {}
    void* pkey_ = nullptr; // EVP_PKEY*
};

} // namespace sentinel
