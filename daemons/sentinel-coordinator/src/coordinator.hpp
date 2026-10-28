// coordinator.hpp — the Safety Coordinator: one decision-maker for error events and for risky actions.
// Plain English: when an error report arrives it concludes what it means and what to do (e.g. "drain this server"),
// sets a hold, and writes everything to the evidence ledger. Other components ask it "may I do X now?" and it
// answers allow, defer or deny with a reason. In P03 the answers are advice recorded in the ledger; real
// enforcement hooks arrive with firmware update (P07) and power/cooling (P05).
#pragma once
#include <nlohmann/json.hpp>

#include <deque>
#include <functional>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <vector>

#include "ledger.hpp"
#include "approvals.hpp"
#include "refvals.hpp"
#include "release.hpp"
#include "rules.hpp"

namespace sentinel
{

struct EventResult
{
    std::string ruleId;
    std::string recommendation;
    std::string text;
    std::string holdName; // empty if no hold was set
    uint64_t ledgerReceived = 0;
    uint64_t ledgerVerdict = 0;
    uint64_t ledgerHold = 0; // 0 if none (index 0 can never be a hold: "received" is written first)
};

struct AttestationResult
{
    std::string device;
    std::string verdict;       // trusted | rejected | quarantine | pending
    std::string ruleId;
    std::string text;
    std::string identity;      // success | failed | unknown (as reported)
    std::string measurements;  // match | mismatch | missing | no-reference
    std::string firmwareVersion; // known-good version matched (empty if none or the set has no version)
    std::vector<unsigned> mismatchedBlocks;
    std::string holdName;      // empty if none
    uint64_t ledgerReceived = 0;
    uint64_t ledgerVerdict = 0;
};

struct ActuationResult
{
    bool ok = false;
    std::string detail; // what was done / why it failed; goes into the ledger
};
/// Does one real-world step (close the valve, request power-off). `step` is the rule's step name, `ctx` the facility report.
using Actuator = std::function<ActuationResult(const std::string& step, const nlohmann::json& ctx)>;

struct FacilityStep
{
    std::string step;
    bool ok = false;
    std::string detail;
    uint64_t ledgerIndex = 0;
};

struct FacilityResult
{
    std::string name;
    std::string ruleId;
    int grade = 0;
    std::string recommendation;
    std::string text;
    std::string holdName;       // empty if no hold was set
    std::string releasedHold;   // empty if none
    bool escalated = false;     // a step failed
    std::vector<FacilityStep> steps;
    uint64_t ledgerReceived = 0;
    uint64_t ledgerVerdict = 0;
};

struct Decision
{
    std::string action;
    std::string verdict;
    std::string ruleId;
    std::string text;
    uint64_t ledgerIndex = 0;
};

struct LastAttestation
{
    std::string verdict;         // trusted | rejected | quarantine | pending
    std::string measurements;    // match | mismatch | missing | no-reference
    std::string firmwareVersion; // which known-good version the measurements matched ("" if none or unknown)
    uint64_t ledgerVerdict = 0;
    int64_t at = 0;              // epoch seconds
};

struct ReleaseResult
{
    bool allowed = false;
    std::string reason; // see release.hpp; plus no-release-key, bad-list, unsigned, bad-signature when the list itself cannot be used
    std::string detail;
    uint64_t ledgerIndex = 0;
};

struct PermitResult
{
    std::string verdict; // allow | defer | deny | error
    std::string ruleId;
    std::string text;
    std::string tokenHex; // the 83-byte activation permit as hex; empty unless verdict is allow
    uint64_t ledgerIndex = 0;
};

struct HoldReleaseResult
{
    bool released = false;
    std::string reason; // ok, no-such-hold, no-roster, bad-roster, or a reason from checkApprovals (too-few, same-person, bad-signature, expired, replayed, wrong-roles, ...)
    std::string detail;
    std::vector<std::string> approvers;
    uint64_t ledgerIndex = 0;
};

/// P09: the systemd unit named in the text of /proc/<pid>/cgroup ("0::/system.slice/bmcweb.service" gives "bmcweb.service"); empty if none.
std::string unitFromCgroup(const std::string& cgroupText);

/// P09: the answer to one Redfish-identity approval of a hold release.
struct IdentityApprovalResult
{
    bool released = false;
    std::string reason; // ok (released), pending (counted, more needed), no-such-hold, caller-not-bmcweb, role-not-allowed, same-person
    std::string detail;
    std::vector<std::string> users; // the distinct users counted so far (or the approvers when released)
    uint64_t ledgerIndex = 0;
};

struct HoldInfo
{
    std::string name;
    std::string text;
    uint64_t setAt = 0; // ledger index
};

class Coordinator
{
  public:
    using EpochClock = std::function<int64_t()>; // seconds
    Coordinator(RuleSet rules, Ledger& ledger, EpochClock now) : rules_(std::move(rules)), ledger_(ledger), now_(std::move(now)) { restore(); }

    /// `event` keys: severity, section_type, notification (optional), record_id (optional), raw_sha256 (optional),
    /// redfish_uri (optional), fields (object, optional). Unknown keys are kept in the ledger entry as given.
    EventResult onCperEvent(const nlohmann::json& event);
    Decision decide(const std::string& action, const nlohmann::json& context = nlohmann::json::object());
    /// `in` keys: device (required), identity ("success"|"failed"|"unknown"), endpoint (optional), measurements_hex (optional: the
    /// device's measurement blocks as hex), algorithm (optional). Compares with the reference values and applies the attestation rules.
    AttestationResult onAttestation(const nlohmann::json& in);
    /// `in` keys: kind (leak|pump), name, level (warning|critical|normal), state (asserted|deasserted). Graded response:
    /// ledger "facility_received" and "verdict", then each step of the matching rule in order through the actuator (one
    /// "actuation" ledger entry each; a failed step is recorded and escalated, the remaining steps still run).
    FacilityResult onFacility(const nlohmann::json& in);
    void setActuator(Actuator a) { actuator_ = std::move(a); }
    void setRefValues(RefValues rv) { ref_ = std::move(rv); extra_.clear(); }
    /// P07: further signed known-good sets (other firmware versions). A device matches if it matches the first set or any of these.
    void addRefValues(RefValues rv) { extra_.push_back(std::move(rv)); }
    /// P07: the newest attestation outcome for a device (what the post-update check and the health window ask).
    std::optional<LastAttestation> lastAttestation(const std::string& device) const;
    /// P07: facts reported by the update units and the health window. `type` must be one of update_staged, update_activated,
    /// update_confirmed, update_rolled_back, update_failed, service_healed, config_restored, firmware_drift (anything else throws
    /// std::invalid_argument). update_rolled_back also opens the 'update-rolled-back' hold, which only a named person can release.
    uint64_t onUpdateRecord(const std::string& type, const nlohmann::json& body);
    /// P07a: where the signed release list and its public key live. The list is read again at every check (a new list needs no restart);
    /// with no key configured every check is refused (fail closed).
    void setReleasePolicy(std::string listPath, std::string publicKeyHex) { releaseList_ = std::move(listPath); releasePubHex_ = std::move(publicKeyHex); }
    /// `in` keys: device_class, sha256, version (optional), running_version (optional), device (optional). Writes a ledger entry
    /// "release_checked" and, when refused, an "update_failed" record with stage "release". Never throws for a bad list: that is a refusal.
    ReleaseResult checkRelease(const nlohmann::json& in);
    /// P07a: the function that signs activation permits with the Coordinator's key (the same Ed25519 key as the ledger). Without it no permit is issued.
    void setPermitSigner(std::function<Bytes(const Bytes&)> signer) { permitSigner_ = std::move(signer); }
    /// A permit is a decision first: `action` must be firmware.activate or firmware.rollback and is judged exactly like Decide (holds and rules apply).
    /// Only on "allow" is a signed, single-use permit (good for ttl_s seconds, 600 by default) returned and a "permit_issued" ledger entry written.
    PermitResult issuePermit(const std::string& action, const nlohmann::json& context = nlohmann::json::object(), int ttlSeconds = 600);
    const RefValues& refValues() const { return ref_; }
    /// P07a: where the signed approver roster lives and the key that signed it (the provisioning key). Read again at every release (a new roster needs no restart).
    void setApprovalPolicy(std::string rosterPath, std::string provisioningPubHex, std::string bmcId = "") { rosterPath_ = std::move(rosterPath); provisioningPubHex_ = std::move(provisioningPubHex); bmcId_ = std::move(bmcId); }
    /// Releases a hold only on enough valid, distinct, role-correct, unused signed approvals (see approvals.hpp). A typed-in name no longer releases anything.
    /// Every outcome is a ledger entry: "hold_released" (with the approvers' key ids and the nonces) or "release_refused" (with the reason).
    HoldReleaseResult releaseHold(const std::string& hold, const nlohmann::json& approvals);
    /// P09: one Redfish login's approval to release a hold. The caller's systemd unit must be the configured identity unit (bmcweb.service): the identity is
    /// whatever that program says, so this is a label against a hostile root, not a defence. Role must be Administrator or Operator; two DIFFERENT users
    /// within the window release the hold (the two-person rule stays). Approvals are kept in memory and in the ledger; a Coordinator restart forgets the count.
    IdentityApprovalResult approveHoldRelease(const std::string& hold, const std::string& user, const std::string& role, const std::string& callerUnit);
    void setIdentityPolicy(std::string unit, int64_t windowS) { identityUnit_ = std::move(unit); identityWindowS_ = windowS; }
    /// Test helper: the ledger index at which the hold was set (0 if there is no such hold).
    /// The Coordinator's own clock reading (tests use it to make approvals that expire soon enough).
    int64_t clockNow() const { return now_(); }
    uint64_t holdSetAt(const std::string& hold) const { auto it = holds_.find(hold); return it == holds_.end() ? 0 : it->second.setAt; }
    std::vector<HoldInfo> holds() const;
    /// Peer failover (P08): this BMC became Active. Writes one "peer_takeover" entry (`meta` plus the hold names) and one "hold_inherited" entry per hold the old
    /// Active had open in the ledger copy (`peerHolds`: array of {hold, text, peer_index}); holds already open here are skipped. Returns how many were opened.
    size_t inheritHolds(const nlohmann::json& peerHolds, const nlohmann::json& meta);
    const RuleSet& rules() const { return rules_; }

  private:
    /// Rebuilds open holds and the recent-event window from the ledger, so a restart (crash, update) forgets nothing.
    void restore();
    RuleSet rules_;
    Ledger& ledger_;
    EpochClock now_;
    std::map<std::string, HoldInfo> holds_;
    std::function<Bytes(const Bytes&)> permitSigner_;
    std::string rosterPath_, provisioningPubHex_, bmcId_;
    int64_t maxListIssued_ = 0; // the newest 'issued' time of any release list this Coordinator has accepted: an older list is refused (no undoing a revocation)
    std::set<std::string> usedApprovalNonces_;
    std::string identityUnit_ = "bmcweb.service";
    int64_t identityWindowS_ = 600;
    std::map<std::string, std::map<std::string, std::pair<std::string, int64_t>>> identityApprovals_; // hold -> user -> (role, time)
    std::string releaseList_;
    std::string releasePubHex_;
    RefValues ref_;
    std::vector<RefValues> extra_;
    std::map<std::string, LastAttestation> lastAtt_;
    Actuator actuator_;
    std::deque<std::tuple<int64_t, std::string, std::string>> recent_; // time, severity, section
};

} // namespace sentinel
