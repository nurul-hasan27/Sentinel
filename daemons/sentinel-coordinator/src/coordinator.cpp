#include "coordinator.hpp"

#include <ctime>
#include <stdexcept>

namespace sentinel
{

using nlohmann::json;

void Coordinator::restore()
{
    const int64_t horizon = static_cast<int64_t>(rules_.maxWindowSeconds());
    int64_t nowT = now_();
    ledger_.forEach([&](const LedgerEntry& e)
    {
        if (e.type == "hold_set" || e.type == "hold_inherited")
        {
            holds_[e.body.value("hold", "")] = HoldInfo{e.body.value("hold", ""), e.body.value("text", ""), e.index};
        }
        else if (e.type == "release_checked" && e.body.contains("list_issued") && e.body["list_issued"].is_number_integer())
        {
            maxListIssued_ = std::max<int64_t>(maxListIssued_, e.body["list_issued"].get<int64_t>());
        }
        else if (e.type == "hold_released")
        {
            holds_.erase(e.body.value("hold", ""));
            if (e.body.contains("approval_nonces") && e.body["approval_nonces"].is_array())
                for (auto& n : e.body["approval_nonces"])
                    if (n.is_string()) usedApprovalNonces_.insert(n.get<std::string>());
        }
        else if (e.type == "cper_received" && e.body.contains("severity") && e.body.contains("section_type"))
        {
            std::tm tm{};
            if (strptime(e.ts.c_str(), "%Y-%m-%dT%H:%M:%SZ", &tm))
            {
                int64_t ts = static_cast<int64_t>(timegm(&tm));
                if (ts >= nowT - horizon)
                {
                    recent_.emplace_back(ts, e.body.at("severity").get<std::string>(), e.body.at("section_type").get<std::string>());
                }
            }
        }
    });
}

size_t Coordinator::inheritHolds(const json& peerHolds, const json& meta)
{
    if (!peerHolds.is_array()) throw std::invalid_argument("peerHolds must be an array");
    json names = json::array();
    for (const auto& h : peerHolds)
        if (h.contains("hold") && h["hold"].is_string()) names.push_back(h["hold"]);
    json body = meta.is_object() ? meta : json::object();
    body["holds"] = names;
    ledger_.append("peer_takeover", body);
    size_t n = 0;
    for (const auto& h : peerHolds)
    {
        if (!h.contains("hold") || !h["hold"].is_string()) continue;
        const std::string name = h["hold"].get<std::string>();
        if (holds_.count(name)) continue; // already open here: nothing to inherit twice
        const std::string text = h.value("text", "");
        auto e = ledger_.append("hold_inherited", {{"hold", name}, {"text", text}, {"peer_index", h.value("peer_index", static_cast<uint64_t>(0))}});
        holds_[name] = HoldInfo{name, text, e.index};
        ++n;
    }
    return n;
}

EventResult Coordinator::onCperEvent(const json& event)
{
    std::string severity = event.at("severity");
    std::string section = event.at("section_type");
    int64_t t = now_();

    // forget events older than the longest window any rule looks at
    while (!recent_.empty() && std::get<0>(recent_.front()) < t - static_cast<int64_t>(rules_.maxWindowSeconds()))
    {
        recent_.pop_front();
    }
    recent_.emplace_back(t, severity, section);

    EventResult res;
    res.ledgerReceived = ledger_.append("cper_received", event).index;

    auto count = [&](unsigned window) {
        unsigned n = 0;
        for (const auto& [ts, sev, sec] : recent_)
        {
            if (ts >= t - static_cast<int64_t>(window) && sev == severity && sec == section)
            {
                ++n;
            }
        }
        return n;
    };
    auto out = rules_.matchEvent(EventFacts{severity, section}, count);
    if (!out)
    {
        res.ruleId = "none";
        res.recommendation = "log-only";
        res.text = "No rule matched this event; it is recorded only.";
    }
    else
    {
        res.ruleId = out->ruleId;
        res.recommendation = out->recommendation;
        res.text = out->text;
    }
    json verdict = {{"rule", res.ruleId}, {"recommendation", res.recommendation}, {"text", res.text}, {"about", res.ledgerReceived}};
    res.ledgerVerdict = ledger_.append("verdict", verdict).index;

    if (out && out->hold && !holds_.count(out->hold->name))
    {
        auto e = ledger_.append("hold_set", {{"hold", out->hold->name}, {"text", out->hold->text}, {"rule", out->ruleId}, {"about", res.ledgerReceived}});
        holds_[out->hold->name] = HoldInfo{out->hold->name, out->hold->text, e.index};
        res.holdName = out->hold->name;
        res.ledgerHold = e.index;
    }
    return res;
}

Decision Coordinator::decide(const std::string& action, const json& context)
{
    std::set<std::string> active;
    for (const auto& [name, _] : holds_)
    {
        active.insert(name);
    }
    std::string device = context.is_object() && context.contains("device") && context["device"].is_string() ? context["device"].get<std::string>() : "";
    auto out = rules_.matchAction(ActionFacts{action, active, device});
    Decision d;
    d.action = action;
    if (!out)
    {
        d.verdict = "deny"; // fail closed: no rule, no permission
        d.ruleId = "builtin-fail-closed";
        d.text = "No rule covers this action, so it is denied.";
    }
    else
    {
        d.verdict = out->verdict;
        d.ruleId = out->ruleId;
        d.text = out->text;
    }
    json holdsNow = json::array();
    for (const auto& h : active)
    {
        holdsNow.push_back(h);
    }
    d.ledgerIndex = ledger_.append("decision", {{"action", action}, {"verdict", d.verdict}, {"rule", d.ruleId}, {"text", d.text}, {"holds", holdsNow}, {"context", context}}).index;
    return d;
}

static std::string replaceAll(std::string s, const std::string& from, const std::string& to)
{
    for (size_t p = s.find(from); p != std::string::npos; p = s.find(from, p + to.size())) s.replace(p, from.size(), to);
    return s;
}

AttestationResult Coordinator::onAttestation(const json& in)
{
    AttestationResult res;
    res.device = in.at("device").get<std::string>();
    res.identity = in.value("identity", "unknown");
    if (res.identity != "success" && res.identity != "failed") res.identity = "unknown";

    // 1) what the device reported, compared with the reference values
    json blocksJson = json::array();
    std::map<unsigned, std::string> reported;
    std::string measState = "missing";
    if (!ref_.present())
    {
        measState = "no-reference";
    }
    if (in.contains("measurements_hex") && !in["measurements_hex"].get<std::string>().empty())
    {
        for (auto& b : parseMeasurementBlocks(fromHex(in["measurements_hex"].get<std::string>())))
        {
            reported[b.index] = toHex(b.value);
            blocksJson.push_back({{"index", b.index}, {"value", toHex(b.value)}});
        }
    }
    if (ref_.present() && !reported.empty())
    {
        // compare against one set of known-good values: match | mismatch | missing (a required block was not reported)
        auto compare = [&](const RefValues& rv, std::vector<unsigned>& bad) {
            for (const auto& [idx, expected] : rv.value)
                if (!reported.count(idx)) return std::string("missing");
            for (const auto& [idx, expected] : rv.value)
                if (reported[idx] != expected) bad.push_back(idx);
            return std::string(bad.empty() ? "match" : "mismatch");
        };
        measState = compare(ref_, res.mismatchedBlocks);
        res.firmwareVersion = ref_.firmwareVersion;
        if (measState != "match")
        {
            for (const auto& rv : extra_)
            {
                std::vector<unsigned> bad;
                if (rv.present() && compare(rv, bad) == "match")
                {
                    measState = "match";
                    res.mismatchedBlocks.clear();
                    res.firmwareVersion = rv.firmwareVersion;
                    break;
                }
            }
        }
        if (measState != "match") res.firmwareVersion.clear();
    }
    res.measurements = measState;
    json received = {{"device", res.device}, {"endpoint", in.value("endpoint", "")}, {"identity", res.identity}, {"algorithm", in.value("algorithm", "")},
                     {"measurements", measState}, {"blocks", blocksJson}, {"mismatched_blocks", res.mismatchedBlocks},
                     {"refvals_sha256", ref_.bundleSha256}, {"refvals_source", ref_.source}, {"matched_firmware_version", res.firmwareVersion}, {"measurements_note", in.value("measurements_note", "")}};
    res.ledgerReceived = ledger_.append("attestation_received", received).index;

    // 2) rules
    auto out = rules_.matchAttestation(AttestationFacts{res.identity, measState});
    std::string holdName, holdText;
    if (!out)
    {
        res.ruleId = "none";
        res.verdict = "quarantine"; // fail closed: an attestation nobody has a rule for is not trusted
        res.text = "No attestation rule matched; the device is not trusted.";
        holdName = "device-untrusted:" + res.device;
        holdText = "Device quarantined because no attestation rule matched.";
    }
    else
    {
        res.ruleId = out->ruleId;
        res.verdict = out->verdict;
        res.text = replaceAll(out->text, "{device}", res.device);
        if (out->hold)
        {
            holdName = replaceAll(out->hold->name, "{device}", res.device);
            holdText = replaceAll(out->hold->text, "{device}", res.device);
        }
    }
    json verdict = {{"kind", "attestation"}, {"rule", res.ruleId}, {"recommendation", res.verdict}, {"text", res.text}, {"about", res.ledgerReceived},
                    {"device", res.device}, {"identity", res.identity}, {"measurements", measState}};
    res.ledgerVerdict = ledger_.append("verdict", verdict).index;
    lastAtt_[res.device] = LastAttestation{res.verdict, measState, res.firmwareVersion, res.ledgerVerdict, now_()};
    if (!holdName.empty() && !holds_.count(holdName))
    {
        auto e = ledger_.append("hold_set", {{"hold", holdName}, {"text", holdText}, {"rule", res.ruleId}, {"about", res.ledgerReceived}});
        holds_[holdName] = HoldInfo{holdName, holdText, e.index};
        res.holdName = holdName;
    }
    return res;
}

std::optional<LastAttestation> Coordinator::lastAttestation(const std::string& device) const
{
    auto it = lastAtt_.find(device);
    if (it == lastAtt_.end()) return std::nullopt;
    return it->second;
}

uint64_t Coordinator::onUpdateRecord(const std::string& type, const json& body)
{
    static const std::set<std::string> allowed = {"update_staged", "update_activated", "update_confirmed", "update_rolled_back", "update_failed", "service_healed", "config_restored", "firmware_drift", "update_wait_resumed", "lane_recovered", "lane_recovery_failed"};
    if (!allowed.count(type)) throw std::invalid_argument("not an update record type: " + type);
    if (!body.is_object()) throw std::invalid_argument("update record body must be a JSON object");
    uint64_t idx = ledger_.append(type, body).index;
    if (type == "update_rolled_back" && !holds_.count("update-rolled-back"))
    {
        std::string text = "An update was rolled back automatically (" + body.value("reason", std::string("health check failed")) +
                           "). A named person must look at why before the next update.";
        auto e = ledger_.append("hold_set", {{"hold", "update-rolled-back"}, {"text", text}, {"rule", "update-record"}, {"about", idx}});
        holds_["update-rolled-back"] = HoldInfo{"update-rolled-back", text, e.index};
    }
    return idx;
}

PermitResult Coordinator::issuePermit(const std::string& action, const json& context, int ttlSeconds)
{
    if (action != "firmware.activate" && action != "firmware.rollback") throw std::invalid_argument("a permit exists only for firmware.activate and firmware.rollback");
    if (ttlSeconds < 1 || ttlSeconds > 900) throw std::invalid_argument("permit lifetime must be 1..900 seconds");
    auto d = decide(action, context);
    PermitResult r{d.verdict, d.ruleId, d.text, "", d.ledgerIndex};
    if (d.verdict != "allow") return r;
    auto refuse = [&](const std::string& why) {
        r.verdict = "error"; r.text = why;
        r.ledgerIndex = ledger_.append("permit_refused", {{"action", action}, {"reason", why}, {"decision_index", d.ledgerIndex}, {"package_sha256", context.value("package_sha256", std::string())}}).index;
        return r;
    };
    if (!permitSigner_) return refuse("no signing key for permits is set up");
    // The permit is bound to the exact component image the signed release list names for this package (the device compares it with the image it holds).
    std::string pkg = context.value("package_sha256", std::string());
    if (pkg.empty()) return refuse("a permit needs the package hash so that it can be bound to the image");
    std::string imageHex;
    try
    {
        auto m = loadReleaseManifest(releaseList_, fromHex(releasePubHex_));
        const ReleaseEntry* e = findRelease(m, pkg);
        if (!e) return refuse("the package is not on the signed release list: no permit");
        imageHex = e->imageSha256;
    }
    catch (const std::exception& ex) { return refuse(std::string("the release list cannot be used: ") + ex.what()); }
    if (imageHex.size() != 64) return refuse("the release list does not give the image digest of this package: no permit");
    const uint8_t kind = action == "firmware.rollback" ? 2 : 1;
    Bytes nonce = randomBytes(8);
    uint64_t issued = static_cast<uint64_t>(now_());
    Bytes head = {kind};
    head.insert(head.end(), nonce.begin(), nonce.end());
    for (int i = 7; i >= 0; --i) head.push_back(static_cast<uint8_t>((issued >> (8 * i)) & 0xFF));
    head.push_back(static_cast<uint8_t>((ttlSeconds >> 8) & 0xFF));
    head.push_back(static_cast<uint8_t>(ttlSeconds & 0xFF));
    Bytes image = fromHex(imageHex);
    head.insert(head.end(), image.begin(), image.end());
    static const std::string domain("sentinel-permit/v2\0", 19);
    Bytes msg(domain.begin(), domain.end());
    msg.insert(msg.end(), head.begin(), head.end());
    Bytes sig = permitSigner_(msg);
    Bytes token = head;
    token.insert(token.end(), sig.begin(), sig.end());
    r.tokenHex = toHex(token);
    r.ledgerIndex = ledger_.append("permit_issued", {{"action", action}, {"kind", kind}, {"nonce", toHex(nonce)}, {"ttl_s", ttlSeconds}, {"decision_index", d.ledgerIndex},
                                                     {"device", context.value("device", std::string())}, {"package_sha256", pkg}, {"image_sha256", imageHex}}).index;
    return r;
}

ReleaseResult Coordinator::checkRelease(const json& in)
{
    ReleaseResult r;
    std::string cls = in.value("device_class", std::string());
    std::string hash = in.value("sha256", std::string());
    std::string version = in.value("version", std::string());
    std::string running = in.value("running_version", std::string());
    std::string listHash;
    try
    {
        if (releasePubHex_.empty()) { r.reason = "no-release-key"; r.detail = "no release public key is configured, so no package can be checked"; }
        else
        {
            auto m = loadReleaseManifest(releaseList_, fromHex(releasePubHex_));
            listHash = m.fileSha256;
            auto v = sentinel::checkRelease(m, cls, hash, version, running, now_());
            r.allowed = v.allowed; r.reason = v.reason; r.detail = v.detail;
            if (m.issued < maxListIssued_)
            {
                // an older, still-valid list could undo a revocation: once a newer list was accepted, an older one is refused
                r.allowed = false; r.reason = "stale-list"; r.detail = "this release list is older than one already accepted; an older list could bring back a withdrawn package";
            }
            else if (v.allowed || v.reason == "revoked") maxListIssued_ = std::max(maxListIssued_, m.issued);
        }
    }
    catch (const std::invalid_argument& e)
    {
        std::string w = e.what();
        r.reason = w.rfind("unsigned", 0) == 0 ? "unsigned" : w.rfind("bad-signature", 0) == 0 ? "bad-signature" : "bad-list";
        r.detail = w;
    }
    json rec = {{"device", in.value("device", std::string())}, {"device_class", cls}, {"package_sha256", hash}, {"package_label", in.value("package_label", std::string())}, {"version", version}, {"running_version", running},
                {"verdict", r.allowed ? "allow" : "refuse"}, {"reason", r.reason}, {"detail", r.detail}, {"list_sha256", listHash}, {"list_issued", maxListIssued_}};
    r.ledgerIndex = ledger_.append("release_checked", rec).index;
    if (!r.allowed) ledger_.append("update_failed", {{"device", in.value("device", std::string())}, {"stage", "release"}, {"reason", r.reason}, {"about", r.ledgerIndex}});
    return r;
}

FacilityResult Coordinator::onFacility(const json& in)
{
    FacilityResult res;
    std::string kind = in.at("kind").get<std::string>();
    std::string level = in.at("level").get<std::string>();
    std::string state = in.at("state").get<std::string>();
    res.name = in.at("name").get<std::string>();
    res.ledgerReceived = ledger_.append("facility_received", {{"kind", kind}, {"name", res.name}, {"level", level}, {"state", state}}).index;

    auto out = rules_.matchFacility(FacilityFacts{kind, level, state});
    std::optional<HoldSpec> hold;
    std::vector<std::string> steps;
    std::string release;
    if (!out)
    {
        res.ruleId = "none";
        res.grade = 0;
        res.recommendation = "log-only";
        res.text = "No facility rule matched this report; it is recorded only.";
    }
    else
    {
        res.ruleId = out->ruleId;
        res.grade = out->grade;
        res.recommendation = out->recommendation;
        res.text = replaceAll(out->text, "{name}", res.name);
        steps = out->steps;
        release = out->releaseHold;
        if (out->hold) hold = HoldSpec{replaceAll(out->hold->name, "{name}", res.name), replaceAll(out->hold->text, "{name}", res.name)};
    }
    res.ledgerVerdict = ledger_.append("verdict", {{"kind", "facility"}, {"rule", res.ruleId}, {"grade", res.grade}, {"recommendation", res.recommendation},
                                                   {"text", res.text}, {"about", res.ledgerReceived}, {"name", res.name}, {"level", level}, {"state", state}}).index;

    for (const auto& step : steps)
    {
        if (step == "hold")
        {
            if (hold && !holds_.count(hold->name))
            {
                auto e = ledger_.append("hold_set", {{"hold", hold->name}, {"text", hold->text}, {"rule", res.ruleId}, {"about", res.ledgerReceived}});
                holds_[hold->name] = HoldInfo{hold->name, hold->text, e.index};
                res.holdName = hold->name;
            }
            continue;
        }
        ActuationResult a;
        if (!actuator_) a = ActuationResult{false, "no actuator is configured"};
        else
        {
            try { a = actuator_(step, in); }
            catch (const std::exception& e) { a = ActuationResult{false, std::string("actuator error: ") + e.what()}; }
        }
        auto e = ledger_.append("actuation", {{"step", step}, {"ok", a.ok}, {"detail", a.detail}, {"about", res.ledgerReceived}, {"rule", res.ruleId}});
        res.steps.push_back(FacilityStep{step, a.ok, a.detail, e.index});
        if (!a.ok)
        {
            res.escalated = true;
            ledger_.append("escalation", {{"failed_step", step}, {"detail", a.detail}, {"about", res.ledgerReceived},
                                          {"text", "A safety step failed; a person must act: " + step + " (" + a.detail + ")."}});
        }
    }
    if (!release.empty() && holds_.count(release))
    {
        ledger_.append("hold_released", {{"hold", release}, {"by", "rule:" + res.ruleId}, {"set_at", holds_[release].setAt}});
        holds_.erase(release);
        res.releasedHold = release;
    }
    return res;
}

std::string unitFromCgroup(const std::string& text)
{
    // the last path component that ends in .service, taken from the unified (0::) line first, then any line
    std::string found;
    size_t pos = 0;
    while (pos < text.size())
    {
        size_t eol = text.find('\n', pos);
        std::string line = text.substr(pos, eol == std::string::npos ? std::string::npos : eol - pos);
        pos = eol == std::string::npos ? text.size() : eol + 1;
        size_t slash = line.find_last_of('/');
        std::string leaf = slash == std::string::npos ? line : line.substr(slash + 1);
        if (leaf.size() > 8 && leaf.compare(leaf.size() - 8, 8, ".service") == 0)
        {
            if (line.rfind("0::", 0) == 0) return leaf;
            if (found.empty()) found = leaf;
        }
    }
    return found;
}

// bmcweb hands over the BMC's own privilege names (priv-admin, priv-operator, priv-user); the Redfish role names are accepted too.
static std::string normalizeRole(const std::string& r)
{
    if (r == "priv-admin") return "Administrator";
    if (r == "priv-operator") return "Operator";
    if (r == "priv-user") return "ReadOnly";
    return r;
}

IdentityApprovalResult Coordinator::approveHoldRelease(const std::string& hold, const std::string& user, const std::string& roleIn, const std::string& callerUnit)
{
    const std::string role = normalizeRole(roleIn);
    IdentityApprovalResult r;
    auto refuse = [&](const std::string& reason, const std::string& detail) {
        r.reason = reason; r.detail = detail;
        r.ledgerIndex = ledger_.append("release_refused", {{"hold", hold}, {"reason", reason}, {"detail", detail}, {"via", "redfish-identity"}, {"user", user}, {"role", role}, {"caller_unit", callerUnit}}).index;
        return r;
    };
    if (callerUnit != identityUnit_) return refuse("caller-not-bmcweb", "this method only accepts the Redfish service (" + identityUnit_ + "), not " + (callerUnit.empty() ? std::string("an unknown caller") : callerUnit));
    auto it = holds_.find(hold);
    if (it == holds_.end()) { r.reason = "no-such-hold"; r.detail = "there is no open hold with this name"; return r; }
    if (user.empty()) return refuse("no-user", "no logged-in user was named");
    if (role != "Administrator" && role != "Operator") return refuse("role-not-allowed", "role " + role + " may not release a hold (Administrator or Operator needed)");
    const int64_t nowT = now_();
    auto& seen = identityApprovals_[hold];
    for (auto i = seen.begin(); i != seen.end();) i = (nowT - i->second.second > identityWindowS_) ? seen.erase(i) : std::next(i);
    if (seen.count(user)) { r.users.push_back(user); for (auto& kv : seen) if (kv.first != user) r.users.push_back(kv.first); return refuse("same-person", user + " already approved this release; a second, different person is needed"); }
    seen[user] = {role, nowT};
    r.ledgerIndex = ledger_.append("hold_release_approved", {{"hold", hold}, {"user", user}, {"role", role}, {"via", "redfish-identity"}, {"set_at", it->second.setAt}}).index;
    for (auto& kv : seen) r.users.push_back(kv.first);
    if (seen.size() < 2) { r.reason = "pending"; r.detail = "approval counted; one more different person is needed within " + std::to_string(identityWindowS_) + " s"; return r; }
    json who = json::array();
    for (auto& kv : seen) who.push_back({{"user", kv.first}, {"role", kv.second.first}});
    r.ledgerIndex = ledger_.append("hold_released", {{"hold", hold}, {"approvers", who}, {"via", "redfish-identity"}, {"set_at", it->second.setAt}}).index;
    holds_.erase(it);
    identityApprovals_.erase(hold);
    r.released = true; r.reason = "ok"; r.detail = "released by two different logged-in users";
    return r;
}

HoldReleaseResult Coordinator::releaseHold(const std::string& hold, const json& approvals)
{
    HoldReleaseResult r;
    auto refuse = [&](const std::string& reason, const std::string& detail, uint64_t setAt) {
        r.released = false; r.reason = reason; r.detail = detail;
        r.ledgerIndex = ledger_.append("release_refused", {{"hold", hold}, {"reason", reason}, {"detail", detail}, {"set_at", setAt},
                                                           {"approvals_given", approvals.is_array() ? approvals.size() : 0}}).index;
        return r;
    };
    auto it = holds_.find(hold);
    if (it == holds_.end())
    {
        r.reason = "no-such-hold"; r.detail = "there is no open hold with this name";
        return r;
    }
    uint64_t setAt = it->second.setAt;
    if (provisioningPubHex_.empty()) return refuse("no-roster", "no approver roster key is configured, so no hold can be released", setAt);
    Roster roster;
    try { roster = loadRoster(rosterPath_, fromHex(provisioningPubHex_)); }
    catch (const std::invalid_argument& e) { return refuse("bad-roster", e.what(), setAt); }
    auto check = checkApprovals(roster, hold, setAt, approvals, now_(), usedApprovalNonces_, bmcId_);
    if (!check.ok) return refuse(check.reason, check.detail, setAt);
    for (auto& n : check.nonces) usedApprovalNonces_.insert(n);
    r.ledgerIndex = ledger_.append("hold_released", {{"hold", hold}, {"approvers", check.approvers}, {"approval_nonces", check.nonces}, {"set_at", setAt}, {"roster_sha256", roster.fileSha256}}).index;
    holds_.erase(it);
    r.released = true; r.reason = "ok"; r.detail = check.detail; r.approvers = check.approvers;
    return r;
}

std::vector<HoldInfo> Coordinator::holds() const
{
    std::vector<HoldInfo> v;
    for (const auto& [_, h] : holds_)
    {
        v.push_back(h);
    }
    return v;
}

} // namespace sentinel
