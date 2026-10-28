// keystore_test.cpp — the ledger key in the TPM (P09). A fake helper stands in for sentinel-keyseal; the live proof is story E42.
#include "keystore.hpp"

#include <gtest/gtest.h>

#include <fstream>

using namespace sentinel;

namespace
{
struct FakeTpm : KeyHelper
{
    std::string sealed;        // 64 hex or empty
    bool present = true;       // the TPM answers
    bool sealWorks = true;
    bool corrupt = false;      // the blob cannot be opened (TPM reset)
    int sealCalls = 0;
    std::pair<int, std::string> read(const std::string& verb) override
    {
        if (!present) return {1, ""};
        if (verb == "status") return {0, sealed.empty() ? "absent\n" : "sealed\n"};
        if (verb == "unseal") return corrupt || sealed.empty() ? std::pair<int, std::string>{1, ""} : std::pair<int, std::string>{0, sealed + "\n"};
        return {2, ""};
    }
    int write(const std::string& verb, const std::string& input) override
    {
        if (verb != "seal" || !present || !sealWorks) return 1;
        ++sealCalls;
        sealed = input.substr(0, 64);
        return 0;
    }
};

std::filesystem::path tmpFile(const char* name)
{
    auto d = std::filesystem::temp_directory_path() / ("sentinel-keystore-" + std::to_string(::getpid()));
    std::filesystem::create_directories(d);
    auto f = d / name;
    std::filesystem::remove(f);
    return f;
}
KeyStoreConfig tpmCfg() { KeyStoreConfig c; c.mode = "tpm"; return c; }
} // namespace

TEST(KeyStore, FileModeKeepsTheOldBehaviour)
{
    auto f = tmpFile("file-mode.key");
    FakeTpm tpm;
    auto a = obtainLedgerKey(KeyStoreConfig{}, f, false, tpm);
    ASSERT_TRUE(a.key);
    EXPECT_EQ(a.source, "file");
    EXPECT_TRUE(std::filesystem::exists(f));
    EXPECT_EQ(tpm.sealCalls, 0);
    auto b = obtainLedgerKey(KeyStoreConfig{}, f, true, tpm);
    EXPECT_EQ(b.key->publicKey(), a.key->publicKey());
}

TEST(KeyStore, FreshTpmModeMakesAKeyOnlyInsideTheTpm)
{
    auto f = tmpFile("fresh.key");
    FakeTpm tpm;
    auto o = obtainLedgerKey(tpmCfg(), f, false, tpm);
    ASSERT_TRUE(o.key);
    EXPECT_EQ(o.source, "tpm-provisioned");
    EXPECT_FALSE(std::filesystem::exists(f)) << "no clear key file may exist";
    EXPECT_EQ(tpm.sealed, toHex(o.key->seed()));
}

TEST(KeyStore, MigrationSealsTheExistingKeyKeepsItsPublicKeyAndRemovesTheFile)
{
    auto f = tmpFile("migrate.key");
    auto old = Ed25519Key::loadOrCreate(f);
    FakeTpm tpm;
    auto o = obtainLedgerKey(tpmCfg(), f, true, tpm);
    ASSERT_TRUE(o.key);
    EXPECT_EQ(o.source, "tpm-migrated");
    EXPECT_EQ(o.key->publicKey(), old.publicKey()) << "the ledger must stay verifiable";
    EXPECT_FALSE(std::filesystem::exists(f));
    auto again = obtainLedgerKey(tpmCfg(), f, true, tpm);
    EXPECT_EQ(again.source, "tpm-sealed");
    EXPECT_EQ(again.key->publicKey(), old.publicKey());
}

TEST(KeyStore, AFailedSealKeepsTheClearKeyAndSaysSo)
{
    auto f = tmpFile("sealfail.key");
    Ed25519Key::loadOrCreate(f);
    FakeTpm tpm;
    tpm.sealWorks = false;
    auto o = obtainLedgerKey(tpmCfg(), f, true, tpm);
    ASSERT_TRUE(o.key);
    EXPECT_EQ(o.source, "file");
    EXPECT_FALSE(o.problem.empty());
    EXPECT_TRUE(std::filesystem::exists(f));
}

TEST(KeyStore, AResetTpmGivesNoKeyAndNeverANewOne)
{
    auto f = tmpFile("reset.key");
    FakeTpm tpm;
    auto first = obtainLedgerKey(tpmCfg(), f, false, tpm);
    ASSERT_TRUE(first.key);
    tpm.corrupt = true;                       // the TPM's owner seed changed: the blob cannot be opened
    auto o = obtainLedgerKey(tpmCfg(), f, true, tpm);
    EXPECT_FALSE(o.key);
    EXPECT_EQ(o.source, "none");
    EXPECT_NE(o.problem.find("no new key"), std::string::npos);
    EXPECT_FALSE(std::filesystem::exists(f)) << "must not have made a file key either";
    EXPECT_EQ(tpm.sealed, toHex(first.key->seed())) << "must not have sealed another key over it";
}

TEST(KeyStore, ARemovedTpmGivesNoKey)
{
    auto f = tmpFile("gone.key");
    FakeTpm tpm;
    tpm.present = false;
    auto o = obtainLedgerKey(tpmCfg(), f, true, tpm);
    EXPECT_FALSE(o.key);
    EXPECT_FALSE(std::filesystem::exists(f));
}

TEST(KeyStore, ALedgerWithoutAnyKeyIsNotGivenANewOne)
{
    auto f = tmpFile("nokey.key");
    FakeTpm tpm;                              // nothing sealed, no file, but the ledger already has entries
    auto o = obtainLedgerKey(tpmCfg(), f, true, tpm);
    EXPECT_FALSE(o.key);
    EXPECT_TRUE(tpm.sealed.empty());
}

TEST(KeyStore, ToolsOnlyOpenAndNeverCreateInTpmMode)
{
    auto f = tmpFile("tool.key");
    FakeTpm tpm;
    auto none = openLedgerKey(tpmCfg(), f, tpm);
    EXPECT_FALSE(none.key);
    EXPECT_FALSE(std::filesystem::exists(f));
    auto made = obtainLedgerKey(tpmCfg(), f, false, tpm);
    auto opened = openLedgerKey(tpmCfg(), f, tpm);
    ASSERT_TRUE(opened.key);
    EXPECT_EQ(opened.key->publicKey(), made.key->publicKey());
}

TEST(KeyStore, ConfigFileParsesModeAndHelperAndIgnoresJunk)
{
    auto f = tmpFile("keystore.conf");
    std::ofstream(f) << "# comment\nmode = tpm\nhelper=/opt/x\nnonsense\nmode=bogus\n";
    auto c = KeyStoreConfig::load(f);
    EXPECT_EQ(c.mode, "tpm");
    EXPECT_EQ(c.helper, "/opt/x");
    EXPECT_EQ(KeyStoreConfig::load("/nonexistent/file").mode, "file");
}
