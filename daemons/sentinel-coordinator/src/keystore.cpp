// keystore.cpp — see keystore.hpp. Plain English: choose, open, seal and migrate the ledger's signing key.
#include "keystore.hpp"

#include <sys/wait.h>

#include <cstdio>
#include <fstream>
#include <sstream>
#include <stdexcept>

namespace sentinel
{
namespace
{
std::string trim(std::string s)
{
    while (!s.empty() && (s.back() == '\n' || s.back() == '\r' || s.back() == ' ' || s.back() == '\t')) s.pop_back();
    size_t i = 0;
    while (i < s.size() && (s[i] == ' ' || s[i] == '\t')) ++i;
    return s.substr(i);
}

bool isSeedHex(const std::string& h)
{
    if (h.size() != 64) return false;
    for (char c : h)
        if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F'))) return false;
    return true;
}

/// Opens the sealed seed; returns a key or fills `why`.
std::optional<Ed25519Key> openSealed(KeyHelper& helper, std::string& why)
{
    auto [rc, out] = helper.read("unseal");
    out = trim(out);
    if (rc != 0 || !isSeedHex(out))
    {
        why = "the key sealed in the TPM cannot be opened (the TPM was reset or replaced, or it does not answer); no new key is made";
        return std::nullopt;
    }
    return Ed25519Key::fromSeedBytes(fromHex(out));
}

bool sealAndCheck(KeyHelper& helper, const Ed25519Key& key, std::string& why)
{
    std::string hex = toHex(key.seed());
    if (helper.write("seal", hex + "\n") != 0)
    {
        why = "the TPM refused to seal the key";
        return false;
    }
    std::string w;
    auto back = openSealed(helper, w);
    if (!back || back->publicKey() != key.publicKey())
    {
        why = "the sealed key did not read back the same: the clear key is kept";
        return false;
    }
    return true;
}
} // namespace

std::pair<int, std::string> ShellKeyHelper::read(const std::string& verb)
{
    std::string cmd = program_ + " " + verb + " 2>/dev/null";
    FILE* p = ::popen(cmd.c_str(), "r");
    if (!p) return {127, ""};
    std::string out;
    char buf[256];
    while (size_t n = std::fread(buf, 1, sizeof buf, p)) out.append(buf, n);
    int st = ::pclose(p);
    return {WIFEXITED(st) ? WEXITSTATUS(st) : 127, out};
}

int ShellKeyHelper::write(const std::string& verb, const std::string& input)
{
    std::string cmd = program_ + " " + verb + " >/dev/null 2>&1";
    FILE* p = ::popen(cmd.c_str(), "w");
    if (!p) return 127;
    std::fwrite(input.data(), 1, input.size(), p);
    int st = ::pclose(p);
    return WIFEXITED(st) ? WEXITSTATUS(st) : 127;
}

KeyStoreConfig KeyStoreConfig::load(const std::filesystem::path& file)
{
    KeyStoreConfig c;
    std::ifstream in(file);
    std::string line;
    while (std::getline(in, line))
    {
        line = trim(line);
        if (line.empty() || line[0] == '#') continue;
        auto eq = line.find('=');
        if (eq == std::string::npos) continue;
        std::string k = trim(line.substr(0, eq)), v = trim(line.substr(eq + 1));
        if (k == "mode" && (v == "file" || v == "tpm")) c.mode = v;
        else if (k == "helper" && !v.empty()) c.helper = v;
    }
    return c;
}

KeyOutcome obtainLedgerKey(const KeyStoreConfig& cfg, const std::filesystem::path& keyFile, bool ledgerHasEntries, KeyHelper& helper)
{
    KeyOutcome o;
    if (cfg.mode != "tpm")
    {
        o.key = Ed25519Key::loadOrCreate(keyFile);
        o.source = "file";
        return o;
    }
    auto [rc, st] = helper.read("status");
    st = trim(st);
    if (rc != 0)
    {
        o.source = "none";
        o.problem = "the TPM does not answer (status " + std::to_string(rc) + "); no key, no new key is made";
        return o;
    }
    if (st == "sealed")
    {
        std::string why;
        o.key = openSealed(helper, why);
        if (!o.key) { o.source = "none"; o.problem = why; return o; }
        o.source = "tpm-sealed";
        if (std::filesystem::exists(keyFile))                 // a clear copy left by an interrupted migration: remove it only if it is the same key
        {
            try
            {
                std::ifstream in(keyFile);
                std::string hex;
                in >> hex;
                if (isSeedHex(hex) && Ed25519Key::fromSeedBytes(fromHex(hex)).publicKey() == o.key->publicKey()) std::filesystem::remove(keyFile);
            }
            catch (...) {}
        }
        return o;
    }
    if (std::filesystem::exists(keyFile))                     // migration: keep the same key (same public key, the ledger stays verifiable), seal it, remove the clear file
    {
        std::string why;
        auto key = Ed25519Key::loadOrCreate(keyFile);
        if (!sealAndCheck(helper, key, why)) { o.key = std::move(key); o.source = "file"; o.problem = why; return o; }
        std::filesystem::remove(keyFile);
        o.key = std::move(key);
        o.source = "tpm-migrated";
        return o;
    }
    if (ledgerHasEntries)
    {
        o.source = "none";
        o.problem = "a ledger exists but its key is neither sealed in the TPM nor on disk; no new key is made";
        return o;
    }
    auto key = Ed25519Key::generate();
    std::string why;
    if (!sealAndCheck(helper, key, why)) { o.source = "none"; o.problem = why; return o; }
    o.key = std::move(key);
    o.source = "tpm-provisioned";
    return o;
}

KeyOutcome openLedgerKey(const KeyStoreConfig& cfg, const std::filesystem::path& keyFile, KeyHelper& helper)
{
    KeyOutcome o;
    if (cfg.mode != "tpm")
    {
        o.key = Ed25519Key::loadOrCreate(keyFile);
        o.source = "file";
        return o;
    }
    std::string why;
    o.key = openSealed(helper, why);
    if (o.key) { o.source = "tpm-sealed"; return o; }
    if (std::filesystem::exists(keyFile))                     // not sealed yet (before the first start of the Coordinator): the clear file is still the key
    {
        auto [rc, st] = helper.read("status");
        if (rc == 0 && trim(st) != "sealed") { o.key = Ed25519Key::loadOrCreate(keyFile); o.source = "file"; return o; }
    }
    o.source = "none";
    o.problem = why;
    return o;
}

} // namespace sentinel
