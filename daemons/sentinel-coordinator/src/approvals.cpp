// approvals.cpp — see approvals.hpp. Docs: docs/adr/0036-two-person-hold-release.md.
#include "approvals.hpp"

#include <algorithm>
#include <fstream>
#include <sstream>
#include <stdexcept>

#include "ledger.hpp"

namespace sentinel
{

using nlohmann::json;

namespace
{
Bytes fromB64(const std::string& s)
{
    static const std::string tbl = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    Bytes out;
    unsigned buf = 0;
    int bits = 0;
    for (char c : s)
    {
        if (c == '=') break;
        auto p = tbl.find(c);
        if (p == std::string::npos) throw std::invalid_argument("roster signature is not valid base64");
        buf = (buf << 6) | static_cast<unsigned>(p);
        bits += 6;
        if (bits >= 8)
        {
            bits -= 8;
            out.push_back(static_cast<uint8_t>((buf >> bits) & 0xFF));
        }
    }
    return out;
}

bool isHex(const std::string& s, size_t minLen, size_t maxLen)
{
    return s.size() >= minLen && s.size() <= maxLen && s.size() % 2 == 0 && std::all_of(s.begin(), s.end(), [](char c) { return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'); });
}
} // namespace

const Approver* Roster::find(const std::string& id) const
{
    for (auto& a : approvers)
        if (a.id == id) return &a;
    return nullptr;
}

const std::vector<std::string>& Roster::rolesFor(const std::string& hold) const
{
    static const std::vector<std::string> none;
    auto it = requiredRoles.find(hold);
    if (it != requiredRoles.end()) return it->second;
    auto colon = hold.find(':');
    if (colon != std::string::npos)
    {
        it = requiredRoles.find(hold.substr(0, colon));
        if (it != requiredRoles.end()) return it->second;
    }
    it = requiredRoles.find("default");
    return it == requiredRoles.end() ? none : it->second;
}

static Roster loadRosterImpl(const std::string& path, const Bytes& pub)
{
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::invalid_argument("approver roster not found: " + path);
    std::stringstream ss;
    ss << in.rdbuf();
    std::string text = ss.str();
    if (text.size() > 256 * 1024) throw std::invalid_argument("approver roster is too large");
    json doc;
    try { doc = json::parse(text); }
    catch (const json::parse_error& e) { throw std::invalid_argument(std::string("approver roster is not valid JSON: ") + e.what()); }
    if (!doc.is_object() || doc.value("format", "") != "sentinel.approvers/v1") throw std::invalid_argument("approver roster: expected format sentinel.approvers/v1");
    if (!doc.contains("signature") || !doc["signature"].is_string()) throw std::invalid_argument("approver roster is not signed");
    json body = doc;
    body.erase("signature");
    std::string canon = canonicalJson(body);
    if (!Ed25519Key::verify(pub, Bytes(canon.begin(), canon.end()), fromB64(doc["signature"].get<std::string>())))
        throw std::invalid_argument("approver roster: signature does not verify with the provisioning key (changed or signed by someone else)");
    Roster r;
    if (!doc.contains("approvers") || !doc["approvers"].is_array() || doc["approvers"].empty() || doc["approvers"].size() > 100) throw std::invalid_argument("approver roster: 'approvers' must be a list of 1 to 100");
    for (auto& a : doc["approvers"])
    {
        if (!a.is_object() || !a.contains("id") || !a["id"].is_string() || !a.contains("role") || !a["role"].is_string() || !a.contains("pub") || !a["pub"].is_string())
            throw std::invalid_argument("approver roster: every approver needs id, role and pub");
        Approver ap{a["id"].get<std::string>(), a["role"].get<std::string>(), {}};
        if (ap.id.empty() || ap.id.size() > 64 || ap.role.empty() || ap.role.size() > 64) throw std::invalid_argument("approver roster: id and role must be 1 to 64 characters");
        if (!isHex(a["pub"].get<std::string>(), 64, 64)) throw std::invalid_argument("approver roster: pub must be 64 lower-case hex characters");
        ap.pub = fromHex(a["pub"].get<std::string>());
        if (r.find(ap.id)) throw std::invalid_argument("approver roster: the same id is listed twice");
        r.approvers.push_back(std::move(ap));
    }
    if (!doc.contains("holds") || !doc["holds"].is_object()) throw std::invalid_argument("approver roster: 'holds' must say which roles each hold needs");
    for (auto it = doc["holds"].begin(); it != doc["holds"].end(); ++it)
    {
        if (!it.value().is_array() || it.value().empty() || it.value().size() > 8) throw std::invalid_argument("approver roster: each hold needs 1 to 8 roles");
        std::vector<std::string> roles;
        for (auto& role : it.value())
        {
            if (!role.is_string()) throw std::invalid_argument("approver roster: roles are strings");
            roles.push_back(role.get<std::string>());
        }
        r.requiredRoles[it.key()] = std::move(roles);
    }
    Bytes raw(text.begin(), text.end());
    r.fileSha256 = toHex(sha256(raw));
    return r;
}

Roster loadRoster(const std::string& path, const Bytes& pub)
{
    try { return loadRosterImpl(path, pub); }
    catch (const nlohmann::json::exception& e) { throw std::invalid_argument(std::string("approver roster has a field of the wrong type: ") + e.what()); }
}

Bytes approvalMessage(const std::string& hold, uint64_t setAt, const std::string& nonce, int64_t expires, const std::string& approver, const std::string& bmcId)
{
    // v2 (P07a review): the approval names the BMC (its ledger public key), so a pair captured on one BMC does not work on another, nor on the same BMC after its key was replaced
    json body = {{"v", 2}, {"bmc", bmcId}, {"hold", hold}, {"set_at", setAt}, {"nonce", nonce}, {"expires", expires}, {"approver", approver}};
    std::string text = std::string("sentinel-hold-release/v2\0", 25) + canonicalJson(body);
    return Bytes(text.begin(), text.end());
}

ApprovalCheck checkApprovals(const Roster& roster, const std::string& hold, uint64_t setAt, const json& approvals, int64_t now, const std::set<std::string>& usedNonces, const std::string& bmcId)
{
    ApprovalCheck res;
    auto no = [&](const char* reason, std::string detail) {
        res.ok = false; res.reason = reason; res.detail = std::move(detail);
        return res;
    };
    const auto& need = roster.rolesFor(hold);
    if (need.empty()) return no("wrong-roles", "the roster names no roles for this hold, so nobody can release it");
    if (!approvals.is_array() || approvals.size() > 16) return no("bad-form", "approvals must be a list (at most 16)");
    if (approvals.size() < need.size()) return no("too-few", "this hold needs " + std::to_string(need.size()) + " approvals from different people, got " + std::to_string(approvals.size()));
    std::set<std::string> seenIds, seenNonces;
    std::vector<const Approver*> counted;
    try
    {
        for (auto& a : approvals)
        {
            if (!a.is_object() || !a.contains("approver") || !a["approver"].is_string() || !a.contains("nonce") || !a["nonce"].is_string() ||
                !a.contains("expires") || !a["expires"].is_number_integer() || !a.contains("signature") || !a["signature"].is_string())
                return no("bad-form", "every approval needs approver, nonce, expires and signature");
            std::string id = a["approver"].get<std::string>(), nonce = a["nonce"].get<std::string>(), sigHex = a["signature"].get<std::string>();
            int64_t expires = a["expires"].get<int64_t>();
            if (!isHex(nonce, 16, 64) || !isHex(sigHex, 128, 128)) return no("bad-form", "nonce must be 8 to 32 bytes and signature 64 bytes, as lower-case hex");
            const Approver* who = roster.find(id);
            if (!who) return no("unknown-approver", "'" + id + "' is not on the roster");
            if (!seenIds.insert(id).second) return no("same-person", "the same person signed twice (" + id + ")");
            if (!seenNonces.insert(nonce).second) return no("replayed", "the same nonce appears twice");
            Bytes msg = approvalMessage(hold, setAt, nonce, expires, id, bmcId);
            if (!Ed25519Key::verify(who->pub, msg, fromHex(sigHex))) return no("bad-signature", "the signature of " + id + " does not verify for this hold");
            if (now > expires) return no("expired", "the approval of " + id + " has expired");
            if (expires - now > kMaxApprovalLifetimeS) return no("too-long", "the approval of " + id + " is valid for longer than " + std::to_string(kMaxApprovalLifetimeS) + " s: refused (a stolen approval must have a short life)");
            if (usedNonces.count(nonce)) return no("replayed", "the approval of " + id + " was already used");
            counted.push_back(who);
            res.approvers.push_back(id);
            res.nonces.push_back(nonce);
        }
    }
    catch (const json::exception& e)
    {
        return no("bad-form", std::string("an approval has a field of the wrong type: ") + e.what());
    }
    catch (const std::invalid_argument& e)
    {
        return no("bad-form", e.what());
    }
    // every required role must be covered by a different person
    std::vector<bool> used(counted.size(), false);
    for (auto& role : need)
    {
        bool found = false;
        for (size_t i = 0; i < counted.size() && !found; ++i)
            if (!used[i] && counted[i]->role == role) { used[i] = true; found = true; }
        if (!found) return no("wrong-roles", "no distinct approver in the required role '" + role + "'");
    }
    res.ok = true;
    res.reason = "ok";
    res.detail = "released by " + std::to_string(counted.size()) + " approvers";
    return res;
}

} // namespace sentinel
