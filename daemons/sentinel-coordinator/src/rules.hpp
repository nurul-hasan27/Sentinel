// rules.hpp — the rules file of the Safety Coordinator.
// Plain English: a short list of "if this happens, then do/say that" rules, written as JSON so a person can read
// and review them. The first rule that matches wins. Two kinds: event rules (what do we conclude and recommend when
// an error report arrives?) and action rules (may this action go ahead right now: allow, defer or deny?).
// A malformed rules file is rejected with a message that names the rule, never half-loaded.
#pragma once
#include <nlohmann/json.hpp>

#include <map>
#include <optional>
#include <set>
#include <string>
#include <vector>

namespace sentinel
{

struct HoldSpec
{
    std::string name;
    std::string text;
};

struct EventFacts
{
    std::string severity;    // fatal | recoverable | corrected | informational
    std::string sectionType; // e.g. "AMD GPU non-standard error"
    unsigned countInWindow = 1; // events of the same severity+section within the rule's window (including this one)
};

struct ActionFacts
{
    std::string action;                 // e.g. "firmware.activate"
    std::set<std::string> activeHolds;  // names of holds currently set
    std::string device = "";            // optional: the device the action is about (matches 'device-untrusted:<device>' holds)
};

struct AttestationFacts
{
    std::string identity;     // success | failed | unknown   (the BMC's verdict on the certificate chain + CHALLENGE)
    std::string measurements; // match | mismatch | missing | no-reference
};

struct FacilityFacts
{
    std::string kind;  // leak | pump
    std::string level; // warning | critical | normal   (how bad the sensor says it is)
    std::string state; // asserted | deasserted
};

struct FacilityOutcome
{
    std::string ruleId;
    int grade = 0;              // 0 dry/normal, 1 warning, 2 critical
    std::string recommendation; // e.g. "inspect", "reduce-load", "isolate-and-power-off"
    std::string text;           // may contain {name}
    std::vector<std::string> steps; // in order: close_valve | hold | request_power_off
    std::optional<HoldSpec> hold;
    std::string releaseHold;    // a hold this rule closes (by the rule itself), empty if none
};

struct AttestationOutcome
{
    std::string ruleId;
    std::string verdict; // trusted | rejected | quarantine | pending
    std::string text;
    std::optional<HoldSpec> hold; // name may contain {device}
};

struct EventOutcome
{
    std::string ruleId;
    std::string recommendation; // e.g. "drain", "log-only"
    std::string text;           // plain-language explanation
    std::optional<HoldSpec> hold;
};

struct ActionOutcome
{
    std::string ruleId;
    std::string verdict; // allow | defer | deny
    std::string text;
};

struct Rule
{
    std::string id;
    std::string kind; // event | action | attestation | facility
    nlohmann::json when;
    nlohmann::json then;
};

class RuleSet
{
  public:
    /// Throws std::invalid_argument("rule <id>: <what is wrong>") on any problem.
    static RuleSet parse(const nlohmann::json& doc);
    static RuleSet load(const std::string& path);

    /// Window size (seconds) the event rules need for counting; 0 if no rule counts.
    unsigned maxWindowSeconds() const { return maxWindow_; }
    /// `count` is a callback giving the number of matching events inside a window for (severity, section).
    template <class CountFn>
    std::optional<EventOutcome> matchEvent(const EventFacts& f, CountFn count) const;
    std::optional<ActionOutcome> matchAction(const ActionFacts& f) const;
    std::optional<AttestationOutcome> matchAttestation(const AttestationFacts& f) const;
    std::optional<FacilityOutcome> matchFacility(const FacilityFacts& f) const;
    const std::vector<Rule>& rules() const { return rules_; }

  private:
    bool eventWhenMatches(const nlohmann::json& when, const EventFacts& f, unsigned count) const;
    std::vector<Rule> rules_;
    unsigned maxWindow_ = 0;
};

template <class CountFn>
std::optional<EventOutcome> RuleSet::matchEvent(const EventFacts& f, CountFn count) const
{
    for (const auto& r : rules_)
    {
        if (r.kind != "event")
        {
            continue;
        }
        unsigned window = r.when.value("window_s", 0u);
        unsigned n = window ? count(window) : 1;
        if (!eventWhenMatches(r.when, f, n))
        {
            continue;
        }
        EventOutcome o;
        o.ruleId = r.id;
        o.recommendation = r.then.value("recommendation", "");
        o.text = r.then.value("text", "");
        if (r.then.contains("hold"))
        {
            o.hold = HoldSpec{r.then["hold"].value("name", ""), r.then["hold"].value("text", "")};
        }
        return o;
    }
    return std::nullopt;
}

} // namespace sentinel
