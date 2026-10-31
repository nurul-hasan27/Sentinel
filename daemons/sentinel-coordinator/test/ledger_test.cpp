#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>

#include "ledger.hpp"

using namespace sentinel;
namespace fs = std::filesystem;

static fs::path tmp(const std::string& n)
{
    auto p = fs::temp_directory_path() / ("sentinel-ledger-test-" + n);
    fs::remove(p);
    fs::remove(p.string() + ".checkpoint");
    return p;
}
static int tick = 0;
static std::string clk()
{
    int t = tick++;
    return "2026-10-20T10:00:" + std::string(t < 10 ? "0" : "") + std::to_string(t) + "Z";
}

TEST(Crypto, Sha256KnownVectorAndHex)
{
    // SHA-256("abc")
    Bytes abc{'a', 'b', 'c'};
    EXPECT_EQ(toHex(sha256(abc)), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    EXPECT_EQ(fromHex("00ff10"), (Bytes{0x00, 0xff, 0x10}));
    EXPECT_THROW(fromHex("abc"), std::invalid_argument);
}

TEST(Crypto, Ed25519SignVerifyAndRejectTamper)
{
    auto k = Ed25519Key::generate();
    Bytes m{1, 2, 3};
    auto sig = k.sign(m);
    EXPECT_EQ(sig.size(), 64u);
    EXPECT_TRUE(Ed25519Key::verify(k.publicKey(), m, sig));
    m[0] = 9;
    EXPECT_FALSE(Ed25519Key::verify(k.publicKey(), m, sig));
}

TEST(Crypto, Ed25519Rfc8032Vector1)
{
    // RFC 8032 section 7.1, TEST 1: empty message
    auto seed = fromHex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60");
    auto k = Ed25519Key::loadOrCreate([&] {
        auto p = fs::temp_directory_path() / "sentinel-rfc8032-key";
        fs::remove(p);
        std::ofstream(p) << toHex(seed) << "\n";
        return p;
    }());
    EXPECT_EQ(toHex(k.publicKey()), "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a");
    EXPECT_EQ(toHex(k.sign({})),
              "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b");
}

TEST(Merkle, Rfc9162ShapesForOneTwoThreeLeaves)
{
    auto leaf = [](uint8_t b) { return Bytes(32, b); };
    EXPECT_EQ(toHex(merkleRoot({})), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"); // SHA-256("")
    EXPECT_EQ(merkleRoot({leaf(1)}), leaf(1));
    auto node = [](const Bytes& a, const Bytes& b) {
        Bytes d{0x01};
        d.insert(d.end(), a.begin(), a.end());
        d.insert(d.end(), b.begin(), b.end());
        return sha256(d);
    };
    EXPECT_EQ(merkleRoot({leaf(1), leaf(2)}), node(leaf(1), leaf(2)));
    EXPECT_EQ(merkleRoot({leaf(1), leaf(2), leaf(3)}), node(node(leaf(1), leaf(2)), leaf(3)));
    EXPECT_EQ(merkleRoot({leaf(1), leaf(2), leaf(3), leaf(4), leaf(5)}),
              node(node(node(leaf(1), leaf(2)), node(leaf(3), leaf(4))), leaf(5))); // split at 4
}

TEST(Ledger, AppendChainsAndSurvivesReopen)
{
    auto f = tmp("chain");
    auto key = Ed25519Key::generate();
    {
        Ledger l(f, &key, "sentinel-test", clk);
        auto a = l.append("cper_received", {{"severity", "fatal"}});
        auto b = l.append("verdict", {{"text", "drain"}});
        EXPECT_EQ(a.index, 0u);
        EXPECT_EQ(a.prevHash, std::string(64, '0'));
        EXPECT_EQ(b.prevHash, a.hash);
        EXPECT_NE(a.hash, b.hash);
    }
    Ledger again(f, &key, "sentinel-test", clk);
    EXPECT_EQ(again.size(), 2u);
    auto c = again.append("hold_set", {});
    EXPECT_EQ(c.index, 2u);
    EXPECT_EQ(c.prevHash, again.entries()[1].hash);
}

TEST(Ledger, CheckpointIsSignedNoteWithMerkleRoot)
{
    auto f = tmp("ckpt");
    auto key = Ed25519Key::generate();
    Ledger l(f, &key, "sentinel-test", clk);
    l.append("a", {});
    l.append("b", {});
    auto note = l.checkpoint();
    EXPECT_EQ(l.size(), 3u); // the checkpoint is itself an entry
    EXPECT_NE(note.find("sentinel-test\n2\n"), std::string::npos);
    EXPECT_NE(note.find("\n\xE2\x80\x94 sentinel-test "), std::string::npos);
    EXPECT_TRUE(fs::exists(f.string() + ".checkpoint"));
    EXPECT_EQ(l.entries().back().body.at("size"), 2);
}

TEST(Ledger, ReopenRefusesATamperedFile)
{
    auto f = tmp("tamper");
    auto key = Ed25519Key::generate();
    {
        Ledger l(f, &key, "o", clk);
        l.append("a", {{"x", 1}});
        l.append("b", {{"x", 2}});
    }
    std::string s;
    {
        std::ifstream in(f);
        s.assign(std::istreambuf_iterator<char>(in), {});
    }
    auto pos = s.find("\"x\":1");
    s.replace(pos, 5, "\"x\":9");
    std::ofstream(f) << s;
    EXPECT_THROW(Ledger(f, &key, "o", clk), std::runtime_error);
}

TEST(Ledger, CanonicalJsonSortsKeysAndKeepsUtf8)
{
    nlohmann::json j = {{"b", 1}, {"a", "é"}};
    EXPECT_EQ(canonicalJson(j), "{\"a\":\"é\",\"b\":1}");
}
