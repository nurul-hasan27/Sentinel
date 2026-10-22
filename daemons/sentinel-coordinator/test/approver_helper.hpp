// approver_helper.hpp — test helper: a roster of four test approvers signed by a test provisioning key, and a function that releases a hold the way a person
// would (every approver signs). Test keys only. Docs: docs/adr/0036-two-person-hold-release.md.
#pragma once
#include <nlohmann/json.hpp>

#include <filesystem>
#include <fstream>
#include <memory>
#include <vector>

#include "approvals.hpp"
#include "coordinator.hpp"
#include "ledger.hpp"

namespace sentinel::testkit
{

struct TestApprovers
{
    Ed25519Key provisioning = Ed25519Key::generate();
    std::vector<std::pair<std::string, std::string>> people = {{"alice", "safety-officer"}, {"bob", "operator"}, {"carol", "facility-engineer"}, {"dave", "security-officer"}};
    std::vector<std::unique_ptr<Ed25519Key>> keys;
    std::filesystem::path roster = std::filesystem::temp_directory_path() / "sentinel-test-approvers.json";

    TestApprovers()
    {
        nlohmann::json list = nlohmann::json::array();
        for (auto& [id, role] : people)
        {
            keys.push_back(std::make_unique<Ed25519Key>(Ed25519Key::generate()));
            list.push_back({{"id", id}, {"role", role}, {"pub", toHex(keys.back()->publicKey())}});
        }
        writeRoster(list);
    }

    void writeRoster(const nlohmann::json& list, nlohmann::json holds = {{"leak-critical", {"safety-officer", "facility-engineer"}}, {"device-untrusted", {"security-officer", "operator"}}, {"default", {"operator", "safety-officer"}}}) const
    {
        nlohmann::json body = {{"format", "sentinel.approvers/v1"}, {"approvers", list}, {"holds", holds}, {"key_id", "t"}};
        std::string canon = canonicalJson(body);
        body["signature"] = base64(provisioning.sign(Bytes(canon.begin(), canon.end())));
        std::ofstream(roster) << body.dump(2);
    }

    void arm(Coordinator& c) const { c.setApprovalPolicy(roster.string(), toHex(provisioning.publicKey())); }

    nlohmann::json approval(size_t who, const std::string& hold, uint64_t setAt, const std::string& nonce, int64_t expires) const
    {
        Bytes msg = approvalMessage(hold, setAt, nonce, expires, people[who].first);
        return {{"approver", people[who].first}, {"nonce", nonce}, {"expires", expires}, {"signature", toHex(keys[who]->sign(msg))}};
    }

    /// Every approver signs: enough for any hold in the test roster. `now` must be before the expiry.
    HoldReleaseResult releaseAll(Coordinator& c, const std::string& hold, int64_t expires = 0) const
    {
        if (expires == 0) expires = c.clockNow() + 900;
        static int n = 0;
        nlohmann::json list = nlohmann::json::array();
        for (size_t i = 0; i < people.size(); ++i)
        {
            char nonce[33];
            snprintf(nonce, sizeof nonce, "%016x%016x", ++n, static_cast<unsigned>(i));
            list.push_back(approval(i, hold, c.holdSetAt(hold), nonce, expires));
        }
        return c.releaseHold(hold, list);
    }
};

} // namespace sentinel::testkit
