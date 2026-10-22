// witness_test.cpp — P07a task 6: the BMC's side of the off-box witness. Plain English: with a stand-in witness it shows the Coordinator learns what the witness has,
// sends only what is missing (with a signed note for exactly that), copes with a silent witness and an unreachable one, and reports a tamper refusal. The full
// two-language round trip with the real Python witness is orchestrator/tests/test_witness_roundtrip.py. Test keys only.
#include <gtest/gtest.h>

#include <cstring>
#include <filesystem>
#include <fstream>

#include "http_client.hpp"
#include "witness.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

struct WitnessFixture : ::testing::Test
{
    fs::path file = fs::temp_directory_path() / "sentinel-witness-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    size_t witnessSize = 0;
    int submits = 0, gets = 0;
    int mode = 0; // 0 normal, 1 unreachable, 2 tamper, 3 need
    json lastReq;
    void SetUp() override
    {
        fs::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "sentinel-ledger", [] { return std::string("2026-10-22T10:00:00Z"); });
        for (int i = 0; i < 10; ++i) ledger->append("event", {{"n", i}});
    }
    WitnessTransport fake()
    {
        return [this](const std::string& method, const std::string& path, const std::string& body) {
            HttpResponse r;
            if (mode == 1) { r.error = "connection refused"; return r; }
            if (method == "GET" && path == "/state") { ++gets; r.status = 200; r.body = json{{"size", witnessSize}}.dump(); return r; }
            ++submits;
            lastReq = json::parse(body);
            if (mode == 2) { r.status = 422; r.body = json{{"status", "tamper"}, {"reason", "rollback: shorter"}}.dump(); return r; }
            if (mode == 3) { r.status = 409; r.body = json{{"status", "need"}, {"need_from", 0}}.dump(); return r; }
            witnessSize = lastReq["from_size"].get<size_t>() + lastReq["entries"].size();
            r.status = 200; r.body = json{{"status", "ok"}, {"size", witnessSize}}.dump();
            return r;
        };
    }
};

TEST_F(WitnessFixture, DisabledWithoutAnAddress)
{
    WitnessClient c(WitnessConfig{}, fake());
    EXPECT_EQ(c.tick(*ledger).status, WitnessStatus::Disabled);
    EXPECT_EQ(submits, 0);
}

TEST_F(WitnessFixture, SendsEverythingTheFirstTimeThenOnlyWhatIsNew)
{
    WitnessClient c(WitnessConfig{"h:1", 10, 1000}, fake());
    auto r = c.tick(*ledger);
    ASSERT_EQ(r.status, WitnessStatus::Ok);
    EXPECT_EQ(r.witnessSize, 10u);
    EXPECT_EQ(lastReq["entries"].size(), 10u);
    EXPECT_EQ(lastReq["from_size"], 0);
    EXPECT_EQ(gets, 1);
    ledger->append("event", {{"n", 99}});
    r = c.tick(*ledger);
    EXPECT_EQ(r.witnessSize, 11u);
    EXPECT_EQ(lastReq["entries"].size(), 1u);
    EXPECT_EQ(lastReq["from_size"], 10);
    EXPECT_EQ(gets, 1) << "it does not ask again while all goes well";
    r = c.tick(*ledger);                                                    // a heartbeat: nothing new, still a signed note
    EXPECT_EQ(r.status, WitnessStatus::Ok);
    EXPECT_EQ(lastReq["entries"].size(), 0u);
}

TEST_F(WitnessFixture, TheNoteCoversExactlyWhatTheWitnessWillHold)
{
    WitnessClient c(WitnessConfig{"h:1", 10, 1000}, fake());
    c.tick(*ledger);
    std::string note = lastReq["note"];
    EXPECT_EQ(note.rfind("sentinel-ledger\n10\n", 0), 0u);
    EXPECT_NE(note.find("\n\n"), std::string::npos);                       // a C2SP signed note: text, blank line, signature
}

TEST_F(WitnessFixture, ALargeBacklogGoesInChunksOfAtMost500WithMatchingNotes)
{
    for (int i = 0; i < 1200; ++i) ledger->append("event", {{"n", i}});
    WitnessClient c(WitnessConfig{"h:1", 10, 1000}, fake());
    size_t rounds = 0;
    while (witnessSize < ledger->size() && rounds < 10)
    {
        ASSERT_EQ(c.tick(*ledger).status, WitnessStatus::Ok);
        EXPECT_LE(lastReq["entries"].size(), 500u);
        std::string note = lastReq["note"];
        EXPECT_EQ(note.rfind("sentinel-ledger\n" + std::to_string(witnessSize) + "\n", 0), 0u);
        ++rounds;
    }
    EXPECT_EQ(witnessSize, ledger->size());
    EXPECT_EQ(rounds, 3u);
}

TEST_F(WitnessFixture, AnUnreachableWitnessIsReportedAndRetriedLater)
{
    WitnessClient c(WitnessConfig{"h:1", 10, 1000}, fake());
    mode = 1;
    EXPECT_EQ(c.tick(*ledger).status, WitnessStatus::Unreachable);
    mode = 0;
    EXPECT_EQ(c.tick(*ledger).status, WitnessStatus::Ok);
}

TEST_F(WitnessFixture, ATamperAnswerIsReportedAsSuch)
{
    WitnessClient c(WitnessConfig{"h:1", 10, 1000}, fake());
    mode = 2;
    auto r = c.tick(*ledger);
    EXPECT_EQ(r.status, WitnessStatus::Tamper);
    EXPECT_NE(r.detail.find("rollback"), std::string::npos);
}

TEST_F(WitnessFixture, ALedgerShorterThanTheWitnessCopyIsSentAsAShorterNoteWithNoLines)
{
    witnessSize = 50;                                                       // the witness holds more than this ledger
    WitnessClient c(WitnessConfig{"h:1", 10, 1000}, fake());
    c.tick(*ledger);
    EXPECT_EQ(lastReq["from_size"], 50);
    EXPECT_EQ(lastReq["entries"].size(), 0u);
    std::string note = lastReq["note"];
    EXPECT_EQ(note.rfind("sentinel-ledger\n10\n", 0), 0u) << "the witness learns the truth: the ledger has 10 entries now";
}

TEST_F(WitnessFixture, ANeedAnswerMakesItAskAgainNextTime)
{
    WitnessClient c(WitnessConfig{"h:1", 10, 1000}, fake());
    mode = 3;
    EXPECT_EQ(c.tick(*ledger).status, WitnessStatus::Need);
    mode = 0;
    c.tick(*ledger);
    EXPECT_EQ(gets, 2);
}

TEST(WitnessConfigTest, ReadsAddressAndIntervalAndIgnoresJunk)
{
    auto f = fs::temp_directory_path() / "sentinel-witness-test.conf";
    std::ofstream(f) << "# comment\nwitness=10.0.2.2:8071\ninterval_s=7\nnonsense\ninterval_s=abc\n";
    auto c = loadWitnessConfig(f.string());
    EXPECT_EQ(c.hostPort, "10.0.2.2:8071");
    EXPECT_EQ(c.intervalSeconds, 7);
    EXPECT_TRUE(loadWitnessConfig("/nonexistent/witness.conf").hostPort.empty());
}

#include <chrono>
#include <thread>

#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>

// A peer that accepts the connection and then sends one byte at a time must not hold the caller for longer than the overall deadline.
TEST(HttpClientTest, ADrippingPeerCannotHoldTheCallerLongerThanTheOverallDeadline)
{
    int srv = ::socket(AF_INET, SOCK_STREAM, 0);
    sockaddr_in a{}; a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(INADDR_LOOPBACK); a.sin_port = 0;
    ASSERT_EQ(::bind(srv, reinterpret_cast<sockaddr*>(&a), sizeof a), 0);
    ASSERT_EQ(::listen(srv, 1), 0);
    socklen_t len = sizeof a; ::getsockname(srv, reinterpret_cast<sockaddr*>(&a), &len);
    std::thread t([srv] {
        int c = ::accept(srv, nullptr, nullptr);
        char junk[64]; (void)!::recv(c, junk, sizeof junk, 0);
        const char* head = "HTTP/1.1 200 OK\r\nContent-Length: 100000\r\n\r\n";
        (void)!::send(c, head, std::strlen(head), 0);
        for (int i = 0; i < 40; ++i) { if (::send(c, "x", 1, MSG_NOSIGNAL) < 0) break; std::this_thread::sleep_for(std::chrono::milliseconds(150)); }
        ::close(c);
    });
    auto t0 = std::chrono::steady_clock::now();
    auto r = httpRequest("127.0.0.1:" + std::to_string(ntohs(a.sin_port)), "GET", "/state", "", 400);
    auto took = std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - t0).count();
    t.join(); ::close(srv);
    EXPECT_FALSE(r.error.empty());
    EXPECT_LT(took, 1800) << "3 x 400 ms overall deadline plus slack, not 40 drips of 150 ms";
}
