#include <gtest/gtest.h>

#include "rules.hpp"

using namespace sentinel;
using nlohmann::json;

static json good()
{
    return json::parse(R"({"version":1,"rules":[
      {"id":"fatal-mem","kind":"event","when":{"severity":"fatal","section_type":"AMD GPU non-standard error"},
       "then":{"recommendation":"drain","text":"Drain this server.","hold":{"name":"drain-recommended","text":"Hold until acknowledged"}}},
      {"id":"corrected-burst","kind":"event","when":{"severity":"corrected","count_gte":3,"window_s":60},
       "then":{"recommendation":"watch","text":"Corrected errors are repeating."}},
      {"id":"corrected","kind":"event","when":{"severity":"corrected"},"then":{"recommendation":"log-only","text":"Repaired by the hardware."}},
      {"id":"hold-blocks-fw","kind":"action","when":{"action":"firmware.activate","hold_active":"drain-recommended"},
       "then":{"verdict":"defer","text":"A drain recommendation is open."}},
      {"id":"default","kind":"action","when":{"action":"*"},"then":{"verdict":"allow","text":"No rule objects."}}]})");
}

TEST(Rules, FirstMatchWinsForEvents)
{
    auto rs = RuleSet::parse(good());
    auto o = rs.matchEvent(EventFacts{"fatal", "AMD GPU non-standard error"}, [](unsigned) { return 1u; });
    ASSERT_TRUE(o);
    EXPECT_EQ(o->ruleId, "fatal-mem");
    EXPECT_EQ(o->recommendation, "drain");
    ASSERT_TRUE(o->hold);
    EXPECT_EQ(o->hold->name, "drain-recommended");
}

TEST(Rules, CountWindowRuleNeedsEnoughEvents)
{
    auto rs = RuleSet::parse(good());
    EXPECT_EQ(rs.maxWindowSeconds(), 60u);
    auto few = rs.matchEvent(EventFacts{"corrected", "x"}, [](unsigned w) { EXPECT_EQ(w, 60u); return 2u; });
    EXPECT_EQ(few->ruleId, "corrected");
    auto many = rs.matchEvent(EventFacts{"corrected", "x"}, [](unsigned) { return 3u; });
    EXPECT_EQ(many->ruleId, "corrected-burst");
}

TEST(Rules, ActionRulesUseHoldsAndFallThroughToDefault)
{
    auto rs = RuleSet::parse(good());
    auto held = rs.matchAction(ActionFacts{"firmware.activate", {"drain-recommended"}});
    EXPECT_EQ(held->verdict, "defer");
    EXPECT_EQ(held->ruleId, "hold-blocks-fw");
    auto free = rs.matchAction(ActionFacts{"firmware.activate", {}});
    EXPECT_EQ(free->verdict, "allow");
    auto other = rs.matchAction(ActionFacts{"host.power_cycle", {"drain-recommended"}});
    EXPECT_EQ(other->ruleId, "default");
}

TEST(Rules, NoRuleMeansNoMatch)
{
    auto d = good();
    d["rules"].erase(d["rules"].size() - 1);
    auto rs = RuleSet::parse(d);
    EXPECT_FALSE(rs.matchAction(ActionFacts{"x", {}}));
}

static std::string whyBad(json d)
{
    try
    {
        RuleSet::parse(d);
    }
    catch (const std::invalid_argument& e)
    {
        return e.what();
    }
    return "";
}

TEST(Rules, BadFilesAreRejectedWithTheRuleNamed)
{
    auto d = good();
    d["rules"][0]["when"]["colour"] = "red";
    EXPECT_EQ(whyBad(d), "rule fatal-mem: unknown key 'colour' in when");
    d = good();
    d["rules"][3]["then"]["verdict"] = "maybe";
    EXPECT_EQ(whyBad(d), "rule hold-blocks-fw: verdict must be allow, defer or deny");
    d = good();
    d["rules"][4]["id"] = "fatal-mem";
    EXPECT_EQ(whyBad(d), "rule fatal-mem: duplicate id");
    d = good();
    d["rules"][1]["when"].erase("window_s");
    EXPECT_EQ(whyBad(d), "rule corrected-burst: count_gte and window_s go together");
    d = good();
    d["version"] = 2;
    EXPECT_NE(whyBad(d).find("expected"), std::string::npos);
    d = good();
    d["rules"][0].erase("kind");
    EXPECT_EQ(whyBad(d), "rule fatal-mem: kind must be 'event', 'action', 'attestation' or 'facility'");
}
