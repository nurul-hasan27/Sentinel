#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>
#include <sstream>

#if defined(__APPLE__)
#include <malloc/malloc.h>
#elif defined(__GLIBC__)
#include <malloc.h>
#endif

#include "ledger.hpp"
#include "ledger_helper.hpp"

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
    EXPECT_EQ(c.prevHash, allEntries(again)[1].hash);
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
    EXPECT_EQ(allEntries(l).back().body.at("size"), 2);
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

// ---- P09 amendment 1: the ledger keeps a summary in memory, not every line (docs/phases/P09-closure-polish-soak/AMENDMENT-1-ledger-rotation.md) ----

static void fill(Ledger& l, int n)
{
    for (int i = 0; i < n; ++i) l.append(i % 7 == 0 ? "hold_set" : "verdict", {{"i", i}, {"hold", "h" + std::to_string(i % 3)}, {"text", "x"}});
}
static std::string fixedClock() { return "2026-10-30T00:00:00Z"; }

TEST(LedgerFrontier, RootEqualsRfc9162MerkleRootForEveryLengthUpTo300AndAroundPowersOfTwo)
{
    for (size_t n : {size_t(0), size_t(1), size_t(2), size_t(3), size_t(4), size_t(5), size_t(6), size_t(7), size_t(8), size_t(9), size_t(1000), size_t(2047), size_t(2048), size_t(2049)})
    {
        std::vector<Bytes> leaves;
        MerkleFrontier f;
        for (size_t i = 0; i < n; ++i)
        {
            Bytes leaf = sha256(Bytes{static_cast<uint8_t>(i), static_cast<uint8_t>(i >> 8)});
            leaves.push_back(leaf);
            f.push(leaf);
        }
        EXPECT_EQ(f.root(), merkleRoot(leaves)) << "n=" << n;
    }
    std::vector<Bytes> leaves;
    MerkleFrontier f;
    for (size_t n = 1; n <= 300; ++n)
    {
        Bytes leaf = sha256(Bytes{static_cast<uint8_t>(n), 7});
        leaves.push_back(leaf);
        f.push(leaf);
        ASSERT_EQ(f.root(), merkleRoot(leaves)) << "n=" << n;
    }
}

TEST(Ledger, RootsAndHeadMatchValuesWrittenByTheCodeBeforeTheChange)
{
    // Golden values produced by the pre-amendment Ledger (all entries in memory) for this exact 300-entry ledger and fixed clock.
    auto f = tmp("golden");
    auto key = Ed25519Key::generate();
    Ledger l(f, &key, "o", fixedClock);
    fill(l, 300);
    const std::pair<size_t, const char*> golden[] = {
        {1, "ad283961756416f5e7b456afd75ed7761e0db3b629aa9cdf8d1bb2f748a4fbbf"},
        {2, "560de6aae18dc9dedcc2ff72d5bd9a8240103f04322591a8ce5756bc57673a6d"},
        {3, "71501032bb1450ab1f29e51fdaa30a17cbb582adbeb067d647fd3adbb8e096c6"},
        {63, "4ba4bfd4cec2bb03aaf9cfb9496d80051f2ca51fb61be58af67ccb942b239b60"},
        {64, "8fa98bafab32ec72c97bdfb950515752ff4982c8a9446240978a339299cf5ea6"},
        {65, "7588a8b9f767b9b980dfe3ea312a95a85e8e51de254b4d68df6c2af01e233697"},
        {127, "6bf26f97e0fc96feb54cc646807e851f386863267c1f653a23f70fdb4b737103"},
        {128, "e4fcdf3cc09a492a7065dfa20894bb6acdc5a8976c3b05a1d43f1ec139b0df64"},
        {129, "88a1a4691f1dd9d1553a7337e7bc2fb755e94c086ea1d8e240de501380fa76fa"},
        {299, "dc1a408c041a032a15473f2dc97ff65bad7c51ab0f9df71928b12f12ba653875"},
        {300, "235e988e592e2c95e5165da192ff0c90bfde63c0738adcb7389f7b7570b330d8"},
    };
    for (auto& g : golden) EXPECT_EQ(toHex(l.root(g.first)), g.second) << "n=" << g.first;
    EXPECT_EQ(l.read(299, 300).at(0).hash, "3788bebf779552c9b2004d39e36bd538ca2e71c179ae0d8e40720670f5d958fc");
    // after a reopen (frontier and marks rebuilt from the file) the answers are the same
    Ledger again(f, &key, "o", fixedClock);
    EXPECT_EQ(again.size(), 300u);
    for (auto& g : golden) EXPECT_EQ(toHex(again.root(g.first)), g.second) << "reopened n=" << g.first;
    // and the append that follows chains onto the right head
    auto e = again.append("x", {});
    EXPECT_EQ(e.index, 300u);
    EXPECT_EQ(e.prevHash, "3788bebf779552c9b2004d39e36bd538ca2e71c179ae0d8e40720670f5d958fc");
}

TEST(Ledger, ReadReturnsTheSameLinesAsTheFileForRangesAcrossTheMarkBoundary)
{
    auto f = tmp("readrange");
    auto key = Ed25519Key::generate();
    Ledger l(f, &key, "o", fixedClock);
    fill(l, 200);
    std::vector<std::string> lines;
    {
        std::ifstream in(f);
        std::string s;
        while (std::getline(in, s)) lines.push_back(s);
    }
    ASSERT_EQ(lines.size(), 200u);
    for (auto [a, b] : std::vector<std::pair<size_t, size_t>>{{0, 200}, {0, 1}, {63, 64}, {63, 65}, {64, 65}, {64, 128}, {65, 130}, {127, 129}, {199, 200}, {100, 100}})
    {
        auto got = l.read(a, b);
        ASSERT_EQ(got.size(), b - a) << a << "," << b;
        for (size_t i = 0; i < got.size(); ++i) EXPECT_EQ(canonicalJson(got[i].toJson()), lines[a + i]);
    }
    EXPECT_THROW(l.read(0, 201), std::out_of_range);
    EXPECT_THROW(l.read(5, 4), std::out_of_range);
}

TEST(Ledger, ReadRefusesALineEditedOrRemovedAfterStartUp)
{
    auto key = Ed25519Key::generate();
    auto fileText = [](const fs::path& p) { std::ifstream in(p); return std::string(std::istreambuf_iterator<char>(in), {}); };
    { // a line edited
        auto f = tmp("edit-after");
        Ledger l(f, &key, "o", fixedClock);
        fill(l, 150);
        std::string s = fileText(f);
        auto pos = s.find("\"i\":70,");
        ASSERT_NE(pos, std::string::npos);
        s.replace(pos, 7, "\"i\":71,");
        std::ofstream(f) << s;
        EXPECT_NO_THROW(l.read(0, 10));          // before the edit
        EXPECT_THROW(l.read(60, 80), std::runtime_error);
        EXPECT_THROW(l.forEach([](const LedgerEntry&) {}), std::runtime_error);
    }
    { // the tail cut off
        auto f = tmp("cut-after");
        Ledger l(f, &key, "o", fixedClock);
        fill(l, 150);
        std::string s = fileText(f);
        std::ofstream(f) << s.substr(0, s.size() * 9 / 10);
        EXPECT_THROW(l.read(100, 150), std::runtime_error);
    }
    { // two lines swapped
        auto f = tmp("swap-after");
        Ledger l(f, &key, "o", fixedClock);
        fill(l, 10);
        std::vector<std::string> lines;
        {
            std::ifstream in(f);
            std::string t;
            while (std::getline(in, t)) lines.push_back(t);
        }
        std::swap(lines[3], lines[4]);
        std::ofstream out(f);
        for (auto& t : lines) out << t << "\n";
        out.close();
        EXPECT_THROW(l.read(0, 10), std::runtime_error);
    }
    { // the last line replaced by a different but self-consistent last line: the head that was verified at start-up no longer matches
        auto f = tmp("head-after");
        auto g = tmp("head-other");
        Ledger l(f, &key, "o", fixedClock);
        fill(l, 5);
        {
            Ledger other(g, &key, "o", fixedClock);
            fill(other, 4);
            other.append("verdict", {{"i", 999}});
        }
        auto lastLine = [](const fs::path& p) { std::ifstream in(p); std::string t, last; while (std::getline(in, t)) last = t; return last; };
        std::vector<std::string> a;
        { std::ifstream in(f); std::string t; while (std::getline(in, t)) a.push_back(t); }
        a[4] = lastLine(g);
        std::ofstream out(f);
        for (auto& t : a) out << t << "\n";
        out.close();
        EXPECT_THROW(l.read(0, 5), std::runtime_error);
    }
}

TEST(Ledger, RootOfAnEarlierSizeIsRecomputedFromTheFileAndMatchesTheWitnessView)
{
    auto f = tmp("earlier-root");
    auto key = Ed25519Key::generate();
    Ledger l(f, &key, "o", fixedClock);
    fill(l, 130);
    std::vector<Bytes> leaves;
    for (auto& e : l.read(0, 130)) leaves.push_back(fromHex(e.hash));
    for (size_t n : {size_t(0), size_t(1), size_t(64), size_t(100), size_t(129), size_t(130)})
        EXPECT_EQ(l.root(n), merkleRoot(std::vector<Bytes>(leaves.begin(), leaves.begin() + static_cast<long>(n)))) << n;
    EXPECT_THROW(l.root(131), std::out_of_range);
    EXPECT_FALSE(l.signedNoteFor(100).empty());
}

#if defined(__SANITIZE_ADDRESS__)
#define SENTINEL_ASAN 1
#elif defined(__has_feature)
#if __has_feature(address_sanitizer)
#define SENTINEL_ASAN 1
#endif
#endif

static size_t heapInUse()
{
#if defined(SENTINEL_ASAN)
    return 0; // AddressSanitizer keeps freed blocks in a quarantine that these statistics count as in use, so the measurement means nothing there
#elif defined(__APPLE__)
    malloc_statistics_t s;
    malloc_zone_statistics(nullptr, &s);
    return s.size_in_use;
#elif defined(__GLIBC__)
    return static_cast<size_t>(mallinfo2().uordblks);
#else
    return 0;
#endif
}

TEST(Ledger, MemoryDoesNotGrowWithTheNumberOfEntries)
{
    // Before the amendment one loaded entry cost about 1.4 kB (5,000 entries about 6.8 MB). Now the cost is the frontier plus one mark per 64 entries.
    auto key = Ed25519Key::generate();
    auto make = [&](const char* name, int n) {
        auto f = tmp(name);
        { Ledger l(f, &key, "o", fixedClock); fill(l, n); }
        return f;
    };
    auto small = make("mem-small", 100), big = make("mem-big", 5000);
    if (heapInUse() == 0) GTEST_SKIP() << "no heap statistics on this platform";
    size_t b0 = heapInUse();
    size_t smallCost, bigCost;
    { Ledger l(small, &key, "o", fixedClock); smallCost = heapInUse() - b0; }
    size_t b1 = heapInUse();
    { Ledger l(big, &key, "o", fixedClock); bigCost = heapInUse() - b1; EXPECT_EQ(l.size(), 5000u); }
    EXPECT_LT(bigCost, smallCost + 16 * 1024) << "100 entries: " << smallCost << " B, 5000 entries: " << bigCost << " B";
}
