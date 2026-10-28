#include "crypto.hpp"

#include <openssl/evp.h>
#include <openssl/rand.h>

#include <fstream>
#include <memory>
#include <stdexcept>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>

namespace sentinel
{

Bytes randomBytes(size_t n)
{
    Bytes out(n);
    if (n > 0 && RAND_bytes(out.data(), static_cast<int>(n)) != 1) throw std::runtime_error("random number generator failed");
    return out;
}

Bytes sha256(const Bytes& data)
{
    Bytes out(32);
    unsigned int len = 0;
    if (EVP_Digest(data.data(), data.size(), out.data(), &len, EVP_sha256(), nullptr) != 1 || len != 32)
    {
        throw std::runtime_error("sha256 failed");
    }
    return out;
}

std::string toHex(const Bytes& b)
{
    static const char* d = "0123456789abcdef";
    std::string s;
    s.reserve(b.size() * 2);
    for (auto c : b)
    {
        s += d[c >> 4];
        s += d[c & 15];
    }
    return s;
}

Bytes fromHex(std::string_view hex)
{
    if (hex.size() % 2 != 0)
    {
        throw std::invalid_argument("odd hex length");
    }
    auto nib = [](char c) -> int {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        throw std::invalid_argument("bad hex digit");
    };
    Bytes out;
    for (size_t i = 0; i < hex.size(); i += 2)
    {
        out.push_back(static_cast<uint8_t>((nib(hex[i]) << 4) | nib(hex[i + 1])));
    }
    return out;
}

std::string base64(const Bytes& b)
{
    static const char* t = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    std::string s;
    size_t i = 0;
    for (; i + 2 < b.size(); i += 3)
    {
        uint32_t v = (b[i] << 16) | (b[i + 1] << 8) | b[i + 2];
        s += t[v >> 18];
        s += t[(v >> 12) & 63];
        s += t[(v >> 6) & 63];
        s += t[v & 63];
    }
    if (i + 1 == b.size())
    {
        uint32_t v = b[i] << 16;
        s += t[v >> 18];
        s += t[(v >> 12) & 63];
        s += "==";
    }
    else if (i + 2 == b.size())
    {
        uint32_t v = (b[i] << 16) | (b[i + 1] << 8);
        s += t[v >> 18];
        s += t[(v >> 12) & 63];
        s += t[(v >> 6) & 63];
        s += '=';
    }
    return s;
}

static EVP_PKEY* fromSeed(const Bytes& seed)
{
    return EVP_PKEY_new_raw_private_key(EVP_PKEY_ED25519, nullptr, seed.data(), seed.size());
}

Ed25519Key Ed25519Key::fromSeedBytes(const Bytes& seed)
{
    if (seed.size() != 32) throw std::invalid_argument("an Ed25519 seed is 32 bytes");
    EVP_PKEY* k = fromSeed(seed);
    if (!k) throw std::runtime_error("ed25519 key failed");
    return Ed25519Key(k);
}

Ed25519Key Ed25519Key::generate()
{
    Bytes seed(32);
    if (RAND_bytes(seed.data(), static_cast<int>(seed.size())) != 1)
    {
        throw std::runtime_error("random failed");
    }
    EVP_PKEY* k = fromSeed(seed);
    if (!k)
    {
        throw std::runtime_error("ed25519 key failed");
    }
    return Ed25519Key(k);
}

Ed25519Key Ed25519Key::loadOrCreate(const std::filesystem::path& file)
{
    if (std::filesystem::exists(file))
    {
        std::ifstream in(file);
        std::string hex;
        in >> hex;
        EVP_PKEY* k = fromSeed(fromHex(hex));
        if (!k)
        {
            throw std::runtime_error("cannot load ledger key");
        }
        return Ed25519Key(k);
    }
    auto key = generate();
    if (file.has_parent_path())
    {
        std::filesystem::create_directories(file.parent_path());
    }
    {
        // created with mode 0600 from the start (no moment when other users could read it), and never over an existing file
        int fd = ::open(file.c_str(), O_WRONLY | O_CREAT | O_EXCL, 0600);
        if (fd < 0)
        {
            throw std::runtime_error("cannot create ledger key file " + file.string());
        }
        std::string text = toHex(key.seed()) + "\n";
        ssize_t n = ::write(fd, text.data(), text.size());
        ::close(fd);
        if (n != static_cast<ssize_t>(text.size()))
        {
            throw std::runtime_error("cannot write ledger key file");
        }
    }
    return key;
}

Ed25519Key::Ed25519Key(Ed25519Key&& o) noexcept : pkey_(o.pkey_)
{
    o.pkey_ = nullptr;
}

Ed25519Key& Ed25519Key::operator=(Ed25519Key&& o) noexcept
{
    if (this != &o)
    {
        EVP_PKEY_free(static_cast<EVP_PKEY*>(pkey_));
        pkey_ = o.pkey_;
        o.pkey_ = nullptr;
    }
    return *this;
}

Ed25519Key::~Ed25519Key()
{
    EVP_PKEY_free(static_cast<EVP_PKEY*>(pkey_));
}

Bytes Ed25519Key::sign(const Bytes& msg) const
{
    std::unique_ptr<EVP_MD_CTX, decltype(&EVP_MD_CTX_free)> ctx(EVP_MD_CTX_new(), EVP_MD_CTX_free);
    if (EVP_DigestSignInit(ctx.get(), nullptr, nullptr, nullptr, static_cast<EVP_PKEY*>(pkey_)) != 1)
    {
        throw std::runtime_error("sign init failed");
    }
    size_t len = 64;
    Bytes sig(len);
    if (EVP_DigestSign(ctx.get(), sig.data(), &len, msg.data(), msg.size()) != 1)
    {
        throw std::runtime_error("sign failed");
    }
    sig.resize(len);
    return sig;
}

Bytes Ed25519Key::publicKey() const
{
    size_t len = 32;
    Bytes pub(len);
    if (EVP_PKEY_get_raw_public_key(static_cast<EVP_PKEY*>(pkey_), pub.data(), &len) != 1)
    {
        throw std::runtime_error("public key failed");
    }
    return pub;
}

Bytes Ed25519Key::seed() const
{
    size_t len = 32;
    Bytes s(len);
    if (EVP_PKEY_get_raw_private_key(static_cast<EVP_PKEY*>(pkey_), s.data(), &len) != 1)
    {
        throw std::runtime_error("private key failed");
    }
    return s;
}

bool Ed25519Key::verify(const Bytes& pub, const Bytes& msg, const Bytes& sig)
{
    EVP_PKEY* k = EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519, nullptr, pub.data(), pub.size());
    if (!k)
    {
        return false;
    }
    std::unique_ptr<EVP_MD_CTX, decltype(&EVP_MD_CTX_free)> ctx(EVP_MD_CTX_new(), EVP_MD_CTX_free);
    bool ok = EVP_DigestVerifyInit(ctx.get(), nullptr, nullptr, nullptr, k) == 1 &&
              EVP_DigestVerify(ctx.get(), sig.data(), sig.size(), msg.data(), msg.size()) == 1;
    EVP_PKEY_free(k);
    return ok;
}

} // namespace sentinel
