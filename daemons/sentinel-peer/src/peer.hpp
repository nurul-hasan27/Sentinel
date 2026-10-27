// peer.hpp — the logic of a two-BMC pair: who is Active, who is Passive, when does the Passive take over, and a verified copy of the Active's ledger.
// Plain English: two BMCs watch each other every second. If the one in charge goes silent for 5 seconds, its partner warns for 10 seconds ("I am about to take
// over") and then takes over, carrying with it every safety hold that was open (for example a leak hold) because it kept a checked copy of the old one's
// ledger. If the old one wakes up later and finds its partner in charge, it steps down: the BMC that took over wins.
// Prototype for the open-source OpenBMC redundancy interfaces; not IBM's RBMC and no code from it. Limits: the link is the bench network (HTTP over the host), not a
// dedicated link; the copy is checked as an unbroken hash chain only (no signed checkpoint; the witness protocol is not used for this); emulated, not real hardware.
// Docs: docs/adr/0041-peer-failover-prototype.md, blocks/scale/failover-check/README.md.
#pragma once
#include <nlohmann/json.hpp>

#include <cstdint>
#include <filesystem>
#include <string>
#include <vector>

namespace sentinel
{

enum class Role { Active, Passive };
const char* roleName(Role r);
Role parseRole(const std::string& s); // "active"|"passive" (anything else throws std::invalid_argument)

struct Heartbeat
{
    std::string id;
    Role role = Role::Passive;
    uint64_t epoch = 0;      // grows by one each takeover; the higher epoch wins a split brain
    uint64_t ledgerSize = 0;
    nlohmann::json toJson() const;
    static Heartbeat fromJson(const nlohmann::json& j); // throws on a malformed answer
};

struct PeerTimes
{
    int64_t missedMs = 5000;        // silence that counts as "the Active is gone"
    int64_t imminentMs = 10000;     // warning period before the takeover (State.BMC.Redundancy FailoverImminent)
    int64_t startupWaitMs = 300000; // a Passive that has never heard the Active waits this long before taking over
};

struct PeerOutput
{
    bool tookOver = false; // the caller must now inherit the holds and tell the Coordinator
    bool demoted = false;  // the caller must tell the world: this BMC stepped down
};

class PeerMachine
{
  public:
    PeerMachine(std::string id, Role initial, uint64_t epoch, PeerTimes t, int64_t nowMs);
    /// A heartbeat answer arrived from the partner.
    PeerOutput onHeartbeat(int64_t nowMs, const Heartbeat& peer);
    /// A planned hand-over (Control.Failover.StartFailover): a Passive becomes Active now, with the next epoch. False if already Active.
    bool forceTakeover();
    /// Time passes (call at least every 500 ms).
    PeerOutput tick(int64_t nowMs);
    Role role() const { return role_; }
    uint64_t epoch() const { return epoch_; }
    bool failoverImminent() const { return imminent_; }
    int64_t imminentSinceMs() const { return imminentSince_; }
    const std::string& id() const { return id_; }

  private:
    std::string id_;
    Role role_;
    uint64_t epoch_;
    PeerTimes t_;
    int64_t startedAt_;
    int64_t lastActiveSeen_ = -1; // when the partner last said it was Active
    int64_t lastHeard_ = -1;      // when the partner last answered at all
    bool partnerKnownPassive_ = false;
    std::string partnerId_;
    bool imminent_ = false;
    int64_t imminentSince_ = 0;
};

struct OpenHold
{
    std::string hold, text;
    uint64_t peerIndex = 0;
};

/// A checked copy of the Active's ledger, kept as a file (one JSON line per entry). Every entry must continue the chain exactly (index, prev_hash, hash);
/// anything else is refused and the copy is left unchanged.
class PeerLedgerCopy
{
  public:
    explicit PeerLedgerCopy(std::filesystem::path file); // loads and checks an existing file; a broken file is moved aside (".bad") and the copy starts empty
    size_t size() const { return entries_.size(); }
    /// Appends the entries (JSON array of ledger lines) if they continue the copy; returns how many were taken, or throws std::runtime_error with the reason.
    size_t append(const nlohmann::json& entries);
    /// Holds open at the end of the copy (hold_set/hold_inherited without a later hold_released).
    std::vector<OpenHold> openHolds() const;
    std::string headHash() const { return entries_.empty() ? std::string(64, '0') : entries_.back().value("hash", ""); }

  private:
    std::vector<nlohmann::json> check(const nlohmann::json& entries) const; // validates, returns the lines to take
    std::filesystem::path file_;
    std::vector<nlohmann::json> entries_;
};

/// `from`..`from+max` lines of a ledger file as {"entries":[...],"size":N}; an unreadable file gives size 0.
nlohmann::json readLedgerLines(const std::filesystem::path& file, size_t from, size_t max);

} // namespace sentinel
