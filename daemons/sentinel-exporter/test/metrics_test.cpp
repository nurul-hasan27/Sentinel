#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>
#include <sstream>

#include "http_client.hpp"
#include "http_server.hpp"
#include "ledger.hpp"
#include "metrics.hpp"

using namespace sentinel;
using nlohmann::json;
namespace fs = std::filesystem;

namespace
{
struct LedgerFile
{
    fs::path file = fs::temp_directory_path() / "sentinel-exporter-test.jsonl";
    Ed25519Key key = Ed25519Key::generate();
    std::unique_ptr<Ledger> ledger;
    LedgerFile()
    {
        fs::remove(file);
        ledger = std::make_unique<Ledger>(file, &key, "o", [] { return std::string("2026-10-27T10:00:00Z"); });
    }
};
bool has(const std::string& text, const std::string& line) { return text.find(line + "\n") != std::string::npos; }
} // namespace

TEST(Exporter, CountsDecisionsHoldsFacilityReportsAndActuations)
{
    LedgerFile l;
    l.ledger->append("decision", {{"verdict", "allow"}});
    l.ledger->append("decision", {{"verdict", "defer"}});
    l.ledger->append("decision", {{"verdict", "defer"}});
    l.ledger->append("facility_received", {{"kind", "leak"}, {"level", "critical"}, {"state", "asserted"}});
    l.ledger->append("hold_set", {{"hold", "leak-critical"}, {"text", "x"}});
    l.ledger->append("hold_set", {{"hold", "other"}, {"text", "y"}});
    l.ledger->append("hold_released", {{"hold", "other"}});
    l.ledger->append("actuation", {{"step", "close_valve"}, {"ok", false}});
    l.ledger->append("escalation", {{"failed_step", "close_valve"}});
    auto f = scanLedger(l.file);
    EXPECT_EQ(f.entries, 9u);
    EXPECT_EQ(f.decisions["defer"], 2u);
    ASSERT_EQ(f.openHolds.size(), 1u);
    EXPECT_EQ(f.openHolds[0], "leak-critical");
    std::string text = renderMetrics(f, FacilityReadings{}, 0.01);
    EXPECT_TRUE(has(text, "sentinel_ledger_entries 9"));
    EXPECT_TRUE(has(text, "sentinel_decisions_total{verdict=\"defer\"} 2"));
    EXPECT_TRUE(has(text, "sentinel_holds_open 1"));
    EXPECT_TRUE(has(text, "sentinel_hold_open{hold=\"leak-critical\"} 1"));
    EXPECT_TRUE(has(text, "sentinel_facility_reports_total{kind=\"leak\",level=\"critical\",state=\"asserted\"} 1"));
    EXPECT_TRUE(has(text, "sentinel_actuations_total{step=\"close_valve\",ok=\"false\"} 1"));
    EXPECT_TRUE(has(text, "sentinel_escalations_total 1"));
}

TEST(Exporter, TheLastWitnessEntryDecidesTheWitnessState)
{
    LedgerFile l;
    EXPECT_TRUE(has(renderMetrics(scanLedger(l.file), {}, 0), "sentinel_witness_state{state=\"none\"} 1"));
    l.ledger->append("witness_reachable", {{"witness", "w"}});
    l.ledger->append("witness_alarm", {{"witness", "w"}, {"detail", "tamper"}});
    std::string t = renderMetrics(scanLedger(l.file), {}, 0);
    EXPECT_TRUE(has(t, "sentinel_witness_state{state=\"alarm\"} 1"));
    EXPECT_TRUE(has(t, "sentinel_witness_state{state=\"ok\"} 0"));
}

TEST(Exporter, UnreadableLinesAreCountedNotFatalAndAMissingFileIsEmpty)
{
    LedgerFile l;
    l.ledger->append("decision", {{"verdict", "allow"}});
    { std::ofstream(l.file, std::ios::app) << "this is not json\n{\"type\": 5}\n"; }
    auto f = scanLedger(l.file);
    EXPECT_EQ(f.entries, 1u);
    EXPECT_EQ(f.unreadable, 2u);
    EXPECT_EQ(scanLedger("/nonexistent/ledger").entries, 0u);
}

TEST(Exporter, FacilityAndPowerFamiliesAppearOnlyWhenTheSourceAnswered)
{
    FacilityReadings none;
    std::string off = renderMetrics(LedgerFacts{}, none, 0);
    EXPECT_TRUE(has(off, "sentinel_cdu_reachable 0"));
    EXPECT_TRUE(has(off, "sentinel_power_model_reachable 0"));
    EXPECT_EQ(off.find("sentinel_power_watts "), std::string::npos);
    FacilityReadings on;
    on.cduReachable = true; on.pumpsOk = {{"1", true}, {"2", false}}; on.valveSetpoint = 0;
    on.powerReachable = true; on.power.powerW = 950; on.power.demandW = 1300; on.power.budgetW = 1000; on.power.capW = 950; on.power.energyJ = 5000;
    std::string t = renderMetrics(LedgerFacts{}, on, 0);
    EXPECT_TRUE(has(t, "sentinel_pump_ok{pump=\"2\"} 0"));
    EXPECT_TRUE(has(t, "sentinel_valve_setpoint_percent 0"));
    EXPECT_TRUE(has(t, "sentinel_power_cap_watts 950"));
    EXPECT_TRUE(has(t, "sentinel_power_energy_joules_total 5000"));
    on.power.capW = -1;
    EXPECT_EQ(renderMetrics(LedgerFacts{}, on, 0).find("sentinel_power_cap_watts "), std::string::npos);
}

TEST(Exporter, ThePageEndsWithEofAndLabelValuesAreEscaped)
{
    std::string t = renderMetrics(LedgerFacts{}, FacilityReadings{}, 0);
    ASSERT_GE(t.size(), 6u);
    EXPECT_EQ(t.substr(t.size() - 6), "# EOF\n");
    EXPECT_EQ(escapeLabel("a\"b\\c\nd"), "a\\\"b\\\\c\\nd");
    LedgerFacts l;
    l.openHolds = {"we\"ird"};
    EXPECT_TRUE(has(renderMetrics(l, {}, 0), "sentinel_hold_open{hold=\"we\\\"ird\"} 1"));
}

TEST(Exporter, ServedOverHttpWithTheOpenMetricsContentType)
{
    HttpServer s;
    s.setContentType("application/openmetrics-text; version=1.0.0; charset=utf-8");
    s.start("127.0.0.1", 0, [](const std::string& t) { return t == "/metrics" ? std::make_pair(200, renderMetrics({}, {}, 0)) : std::make_pair(404, std::string("# EOF\n")); });
    auto r = httpRequest("127.0.0.1:" + std::to_string(s.port()), "GET", "/metrics", "", 2000);
    EXPECT_EQ(r.status, 200);
    EXPECT_NE(r.body.find("# EOF"), std::string::npos);
    EXPECT_EQ(httpRequest("127.0.0.1:" + std::to_string(s.port()), "GET", "/other", "", 2000).status, 404);
}

// P09 DEVIATIONS 14: no family without samples (the prometheus/OpenMetrics validator refuses an empty family followed by another one);
// the decisions family keeps all three verdicts so metrics-check always finds it.
TEST(Exporter, NoEmptyFamiliesAndDecisionsAlwaysListTheThreeVerdicts)
{
    std::string t = renderMetrics({}, {}, 0);
    EXPECT_FALSE(has(t, "# TYPE sentinel_hold_open "));
    EXPECT_FALSE(has(t, "# TYPE sentinel_facility_reports "));
    EXPECT_FALSE(has(t, "# TYPE sentinel_actuations "));
    EXPECT_FALSE(has(t, "# TYPE sentinel_ledger_entry "));
    for (const char* v : {"allow", "defer", "deny"}) EXPECT_TRUE(has(t, std::string("sentinel_decisions_total{verdict=\"") + v + "\"} 0"));
    // every family header is followed by at least one sample before the next header or # EOF
    std::istringstream in(t);
    std::string line, open;
    bool sample = true;
    while (std::getline(in, line))
    {
        if (line.rfind("# TYPE ", 0) == 0) { EXPECT_TRUE(sample) << "empty family " << open; open = line; sample = false; }
        else if (!line.empty() && line[0] != '#') sample = true;
        else if (line == "# EOF") EXPECT_TRUE(sample) << "empty family " << open;
    }
}
