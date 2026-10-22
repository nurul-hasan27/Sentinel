// witness.hpp — the BMC's side of the off-box witness: send the ledger and a signed checkpoint to an independent store every few seconds.
// Plain English: a black box that only lives inside the thing it records can be erased by whoever takes over that thing. So every few seconds the Coordinator
// sends the witness (a separate machine) the new ledger lines and a signed statement "the ledger has N lines and this fingerprint". The witness keeps its own
// copy and checks that each new statement continues the old one. If the BMC's ledger is later deleted, shortened, rewound or rewritten, the witness still has
// the old copy and raises an alarm. The Coordinator itself sends; if it is stopped, the witness notices the silence.
// Protocol (HTTP/1.1, JSON, plain text on a local bench network): GET /state -> {"size": N, "head": "<hash>"}; POST /submit {origin, note, from_size, entries:[...]}
// -> 200 {"status":"ok","size":N,"cosignature":"..."} | 409 {"status":"need","need_from":M} | 422 {"status":"tamper","reason":"..."}.
// Limits: the witness is a bench emulator (a Python process on the Mac); a real one is a separate trusted machine or service with its own key custody. The network
// path is plain HTTP: it carries only public, already-signed data. Docs: docs/adr/0037-ledger-witness-and-checkpoints.md.
#pragma once
#include <functional>
#include <string>

#include "http_client.hpp"
#include "ledger.hpp"

namespace sentinel
{

struct WitnessConfig
{
    std::string hostPort; // "10.0.2.2:8071"; empty = no witness
    int intervalSeconds = 10;
    int timeoutMs = 3000;
};

/// Reads "witness=<host:port>" and "interval_s=<n>" lines from a small file. Missing file or no witness line => disabled (hostPort empty). Never throws.
WitnessConfig loadWitnessConfig(const std::string& path);

enum class WitnessStatus { Disabled, Ok, Need, Tamper, Unreachable, Error };

struct WitnessResult
{
    WitnessStatus status = WitnessStatus::Disabled;
    std::string detail;
    size_t witnessSize = 0;
};

using WitnessTransport = std::function<HttpResponse(const std::string& method, const std::string& path, const std::string& body)>;

class WitnessClient
{
  public:
    WitnessClient(WitnessConfig cfg, WitnessTransport transport = nullptr);
    /// One round: learn what the witness already has, send what it lacks (at most 500 lines per round) with a signed note covering exactly what it will hold afterwards.
    WitnessResult tick(const Ledger& ledger);
    const WitnessConfig& config() const { return cfg_; }

  private:
    WitnessConfig cfg_;
    WitnessTransport transport_;
    long long known_ = -1; // the witness's size as we last saw it; -1 = ask first
};

} // namespace sentinel
