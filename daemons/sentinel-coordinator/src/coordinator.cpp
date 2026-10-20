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
    for (const auto& e : ledger_.entries())
    {
        if (e.type == "hold_set")
        {
            holds_[e.body.value("hold", "")] = HoldInfo{e.body.value("hold", ""), e.body.value("text", ""), e.index};
        }
        else if (e.type == "hold_released")
        {
            holds_.erase(e.body.value("hold", ""));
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
    }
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
        measState = "match";
        for (const auto& [idx, expected] : ref_.value)
        {
            auto it = reported.find(idx);
            if (it == reported.end()) { measState = "missing"; break; }
        }
        if (measState == "match")
        {
            for (const auto& [idx, expected] : ref_.value)
                if (reported[idx] != expected) res.mismatchedBlocks.push_back(idx);
            if (!res.mismatchedBlocks.empty()) measState = "mismatch";
        }
    }
    res.measurements = measState;
    json received = {{"device", res.device}, {"endpoint", in.value("endpoint", "")}, {"identity", res.identity}, {"algorithm", in.value("algorithm", "")},
                     {"measurements", measState}, {"blocks", blocksJson}, {"mismatched_blocks", res.mismatchedBlocks},
                     {"refvals_sha256", ref_.bundleSha256}, {"refvals_source", ref_.source}, {"measurements_note", in.value("measurements_note", "")}};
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
    if (!holdName.empty() && !holds_.count(holdName))
    {
        auto e = ledger_.append("hold_set", {{"hold", holdName}, {"text", holdText}, {"rule", res.ruleId}, {"about", res.ledgerReceived}});
        holds_[holdName] = HoldInfo{holdName, holdText, e.index};
        res.holdName = holdName;
    }
    return res;
}

bool Coordinator::release(const std::string& hold, const std::string& who)
{
    if (who.empty())
    {
        throw std::invalid_argument("a hold can only be released by a named person or component");
    }
    auto it = holds_.find(hold);
    if (it == holds_.end())
    {
        return false;
    }
    ledger_.append("hold_released", {{"hold", hold}, {"by", who}, {"set_at", it->second.setAt}});
    holds_.erase(it);
    return true;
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
