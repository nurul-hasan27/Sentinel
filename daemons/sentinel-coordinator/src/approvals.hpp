// approvals.hpp — who may release a safety hold, and how a release is proven.
// Plain English: a safety hold (a leak, a rolled-back update, an untrusted device) is released only when two different people, in the roles the roster
// requires for that kind of hold, each sign a statement "I release hold X, which was set at ledger entry N". The roster of people and their public keys is a
// signed file (signed by the provisioning key). The Coordinator checks every signature, the roles, that no signature is reused, and writes the people's key ids,
// not a typed name, into the ledger.
// Roster "sentinel.approvers/v1": {format, approvers:[{id, role, pub(hex)}], holds:{"<hold or prefix>":[role, ...], "default":[role, ...]}, key_id, signature}.
// Approval: {approver, nonce(hex, 8..32 bytes), expires(epoch s), signature(hex, Ed25519)} over b"sentinel-hold-release/v2\0" + canonical JSON
// {"v":2,"bmc":<this BMC's ledger public key, hex>,"hold":..., "set_at":..., "nonce":..., "expires":..., "approver":...}.
// Honest limits: root on the BMC can stop the Coordinator or replace the roster file only by breaking its signature; the approvers' private keys must live off the
// BMC (here: test keys on the Mac, real custody is a hardware/operations matter); there is no break-glass path. Docs: docs/adr/0036-two-person-hold-release.md.
#pragma once
#include <nlohmann/json.hpp>

#include <map>
#include <set>
#include <string>
#include <vector>

#include "crypto.hpp"

namespace sentinel
{

struct Approver
{
    std::string id;
    std::string role;
    Bytes pub;
};

struct Roster
{
    std::vector<Approver> approvers;
    std::map<std::string, std::vector<std::string>> requiredRoles; // hold name (or the part before ':') or "default" -> roles that must each be covered by a different person
    std::string fileSha256;
    const Approver* find(const std::string& id) const;
    /// The roles needed for this hold; the exact name first, then the part before ':', then "default". Empty if the roster names nothing (nothing can release it).
    const std::vector<std::string>& rolesFor(const std::string& hold) const;
};

/// Throws std::invalid_argument with a plain message if the file is missing, malformed or not signed by `provisioningPub`.
Roster loadRoster(const std::string& path, const Bytes& provisioningPub);

struct ApprovalCheck
{
    bool ok = false;
    std::string reason; // ok, too-few, unknown-approver, same-person, bad-signature, expired, replayed, wrong-roles, bad-form
    std::string detail;
    std::vector<std::string> approvers; // ids that counted
    std::vector<std::string> nonces;
};

/// Checks a list of approvals for releasing `hold` (set at ledger entry `setAt`) on the BMC named `bmcId` (its ledger public key, hex) at time `now`. `usedNonces` are nonces already
/// spent (replay protection). An approval that expires more than kMaxApprovalLifetimeS from now is refused, so a stolen approval has a short life.
constexpr int64_t kMaxApprovalLifetimeS = 1800;
ApprovalCheck checkApprovals(const Roster& roster, const std::string& hold, uint64_t setAt, const nlohmann::json& approvals, int64_t now, const std::set<std::string>& usedNonces, const std::string& bmcId = "");

/// The exact message an approver signs (domain string + canonical JSON). Used by the checker, the tests and the host signing tool.
Bytes approvalMessage(const std::string& hold, uint64_t setAt, const std::string& nonce, int64_t expires, const std::string& approver, const std::string& bmcId = "");

} // namespace sentinel
