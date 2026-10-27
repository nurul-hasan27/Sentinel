#include "rules.hpp"

#include <fstream>
#include <stdexcept>

namespace sentinel
{

using nlohmann::json;

static void need(bool ok, const std::string& id, const std::string& what)
{
    if (!ok)
    {
        throw std::invalid_argument("rule " + id + ": " + what);
    }
}

static void onlyKeys(const json& obj, const std::set<std::string>& allowed, const std::string& id, const char* where)
{
    for (auto it = obj.begin(); it != obj.end(); ++it)
    {
        need(allowed.count(it.key()) > 0, id, std::string("unknown key '") + it.key() + "' in " + where);
    }
}

RuleSet RuleSet::parse(const json& doc)
{
    if (!doc.is_object() || doc.value("version", 0) != 1 || !doc.contains("rules") || !doc["rules"].is_array())
    {
        throw std::invalid_argument("rules file: expected {\"version\": 1, \"rules\": [...]}");
    }
    RuleSet rs;
    std::set<std::string> ids;
    for (const auto& r : doc["rules"])
    {
        std::string id = r.value("id", "");
        need(!id.empty(), id.empty() ? "<missing id>" : id, "every rule needs an id");
        need(ids.insert(id).second, id, "duplicate id");
        onlyKeys(r, {"id", "kind", "when", "then", "note"}, id, "rule");
        std::string kind = r.value("kind", "");
        need(kind == "event" || kind == "action" || kind == "attestation" || kind == "facility", id,
             "kind must be 'event', 'action', 'attestation' or 'facility'");
        need(r.contains("when") && r["when"].is_object(), id, "missing 'when' object");
        need(r.contains("then") && r["then"].is_object(), id, "missing 'then' object");
        const json& when = r["when"];
        const json& then = r["then"];
        if (kind == "event")
        {
            onlyKeys(when, {"severity", "section_type", "count_gte", "window_s"}, id, "when");
            onlyKeys(then, {"recommendation", "text", "hold"}, id, "then");
            need(then.contains("recommendation") && then.contains("text"), id, "event rule needs recommendation and text");
            need(when.contains("count_gte") == when.contains("window_s"), id, "count_gte and window_s go together");
            if (when.contains("window_s"))
            {
                need(when["window_s"].is_number_unsigned() && when["window_s"].get<unsigned>() > 0, id, "window_s must be a positive integer");
                need(when["count_gte"].is_number_unsigned() && when["count_gte"].get<unsigned>() > 0, id, "count_gte must be a positive integer");
                rs.maxWindow_ = std::max<unsigned>(rs.maxWindow_, when["window_s"].get<unsigned>());
            }
            if (then.contains("hold"))
            {
                onlyKeys(then["hold"], {"name", "text"}, id, "hold");
                need(!then["hold"].value("name", "").empty(), id, "hold needs a name");
            }
        }
        else if (kind == "attestation")
        {
            onlyKeys(when, {"identity", "measurements"}, id, "when");
            onlyKeys(then, {"verdict", "text", "hold"}, id, "then");
            std::string v = then.value("verdict", "");
            need(v == "trusted" || v == "rejected" || v == "quarantine" || v == "pending", id, "verdict must be trusted, rejected, quarantine or pending");
            need(!then.value("text", "").empty(), id, "attestation rule needs text");
            if (when.contains("identity"))
                need(when["identity"] == "success" || when["identity"] == "failed" || when["identity"] == "unknown", id, "identity must be success, failed or unknown");
            if (when.contains("measurements"))
                need(when["measurements"] == "match" || when["measurements"] == "mismatch" || when["measurements"] == "missing" || when["measurements"] == "no-reference", id,
                     "measurements must be match, mismatch, missing or no-reference");
            if (then.contains("hold"))
            {
                onlyKeys(then["hold"], {"name", "text"}, id, "hold");
                need(!then["hold"].value("name", "").empty(), id, "hold needs a name");
            }
        }
        else if (kind == "facility")
        {
            onlyKeys(when, {"kind", "level", "state"}, id, "when");
            onlyKeys(then, {"grade", "recommendation", "text", "steps", "hold", "release_hold"}, id, "then");
            need(then.contains("grade") && then["grade"].is_number_unsigned() && then["grade"].get<unsigned>() <= 2, id, "grade must be 0, 1 or 2");
            need(then.contains("recommendation") && !then.value("text", "").empty(), id, "facility rule needs recommendation and text");
            if (when.contains("kind")) need(when["kind"] == "leak" || when["kind"] == "pump" || when["kind"] == "power", id, "kind must be leak, pump or power");
            if (when.contains("level")) need(when["level"] == "warning" || when["level"] == "critical" || when["level"] == "normal", id, "level must be warning, critical or normal");
            if (when.contains("state")) need(when["state"] == "asserted" || when["state"] == "deasserted", id, "state must be asserted or deasserted");
            bool hasHoldStep = false;
            if (then.contains("steps"))
            {
                need(then["steps"].is_array(), id, "steps must be a list");
                for (const auto& st : then["steps"])
                {
                    need(st == "close_valve" || st == "hold" || st == "request_power_off" || st == "set_power_cap" || st == "release_power_cap", id,
                         "steps may only be close_valve, hold, request_power_off, set_power_cap or release_power_cap");
                    hasHoldStep = hasHoldStep || st == "hold";
                }
            }
            if (then.contains("hold"))
            {
                onlyKeys(then["hold"], {"name", "text"}, id, "hold");
                need(!then["hold"].value("name", "").empty(), id, "hold needs a name");
            }
            need(then.contains("hold") == hasHoldStep, id, "a 'hold' step and a 'hold' object go together");
            need(!then.contains("release_hold") || then["release_hold"].is_string(), id, "release_hold must be a hold name");
        }
        else
        {
            onlyKeys(when, {"action", "hold_active", "device_hold"}, id, "when");
            onlyKeys(then, {"verdict", "text"}, id, "then");
            std::string v = then.value("verdict", "");
            need(v == "allow" || v == "defer" || v == "deny", id, "verdict must be allow, defer or deny");
            need(!then.value("text", "").empty(), id, "action rule needs text");
        }
        rs.rules_.push_back(Rule{id, kind, when, then});
    }
    return rs;
}

RuleSet RuleSet::load(const std::string& path)
{
    std::ifstream in(path);
    if (!in)
    {
        throw std::invalid_argument("rules file not found: " + path);
    }
    json doc;
    try
    {
        doc = json::parse(in);
    }
    catch (const json::parse_error& e)
    {
        throw std::invalid_argument(std::string("rules file is not valid JSON: ") + e.what());
    }
    return parse(doc);
}

bool RuleSet::eventWhenMatches(const json& when, const EventFacts& f, unsigned count) const
{
    if (when.contains("severity") && when["severity"].get<std::string>() != f.severity)
    {
        return false;
    }
    if (when.contains("section_type") && when["section_type"].get<std::string>() != f.sectionType)
    {
        return false;
    }
    if (when.contains("count_gte") && count < when["count_gte"].get<unsigned>())
    {
        return false;
    }
    return true;
}

std::optional<ActionOutcome> RuleSet::matchAction(const ActionFacts& f) const
{
    for (const auto& r : rules_)
    {
        if (r.kind != "action")
        {
            continue;
        }
        if (r.when.contains("action") && r.when["action"].get<std::string>() != "*" && r.when["action"].get<std::string>() != f.action)
        {
            continue;
        }
        if (r.when.contains("hold_active") && f.activeHolds.count(r.when["hold_active"].get<std::string>()) == 0)
        {
            continue;
        }
        if (r.when.contains("device_hold") &&
            (f.device.empty() || f.activeHolds.count(r.when["device_hold"].get<std::string>() + ":" + f.device) == 0))
        {
            continue;
        }
        return ActionOutcome{r.id, r.then["verdict"].get<std::string>(), r.then["text"].get<std::string>()};
    }
    return std::nullopt;
}

std::optional<AttestationOutcome> RuleSet::matchAttestation(const AttestationFacts& f) const
{
    for (const auto& r : rules_)
    {
        if (r.kind != "attestation")
        {
            continue;
        }
        if (r.when.contains("identity") && r.when["identity"].get<std::string>() != f.identity)
        {
            continue;
        }
        if (r.when.contains("measurements") && r.when["measurements"].get<std::string>() != f.measurements)
        {
            continue;
        }
        AttestationOutcome o;
        o.ruleId = r.id;
        o.verdict = r.then["verdict"].get<std::string>();
        o.text = r.then["text"].get<std::string>();
        if (r.then.contains("hold"))
        {
            o.hold = HoldSpec{r.then["hold"].value("name", ""), r.then["hold"].value("text", "")};
        }
        return o;
    }
    return std::nullopt;
}

std::optional<FacilityOutcome> RuleSet::matchFacility(const FacilityFacts& f) const
{
    for (const auto& r : rules_)
    {
        if (r.kind != "facility")
        {
            continue;
        }
        if (r.when.contains("kind") && r.when["kind"].get<std::string>() != f.kind) continue;
        if (r.when.contains("level") && r.when["level"].get<std::string>() != f.level) continue;
        if (r.when.contains("state") && r.when["state"].get<std::string>() != f.state) continue;
        FacilityOutcome o;
        o.ruleId = r.id;
        o.grade = r.then["grade"].get<int>();
        o.recommendation = r.then["recommendation"].get<std::string>();
        o.text = r.then["text"].get<std::string>();
        if (r.then.contains("steps")) o.steps = r.then["steps"].get<std::vector<std::string>>();
        if (r.then.contains("hold")) o.hold = HoldSpec{r.then["hold"].value("name", ""), r.then["hold"].value("text", "")};
        o.releaseHold = r.then.value("release_hold", "");
        return o;
    }
    return std::nullopt;
}

} // namespace sentinel
