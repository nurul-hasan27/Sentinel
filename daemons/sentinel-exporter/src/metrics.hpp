// metrics.hpp — turns what the BMC knows (the evidence ledger, the cooling unit, the rack power model) into OpenMetrics text.
// Plain English: monitoring tools such as Prometheus read a plain-text page of numbers. This builds that page: how many decisions the Coordinator made and of
// which kind, which safety holds are open, how big the ledger is, whether the witness is happy, the pumps, the valve, and the rack's power and energy.
// It only reads (the ledger file is read, never written; the cooling unit and the power model are asked for readings). Format: OpenMetrics 1.0 text, ends with "# EOF".
// Limits: the ledger lines are read as they are, NOT verified here (the Coordinator and the witness verify); a number on this page is a report, not a proof.
// Docs: docs/adr/0042-metrics-exporter.md, blocks/observe/metrics-check/README.md.
#pragma once
#include <filesystem>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include "actuators.hpp"

namespace sentinel
{

/// What a pass over the ledger file found.
struct LedgerFacts
{
    size_t entries = 0, unreadable = 0;
    std::map<std::string, size_t> byType;                 // entry type -> count
    std::map<std::string, size_t> decisions;              // verdict -> count
    std::map<std::string, size_t> facilityReports;        // "kind|level|state" -> count
    std::map<std::string, size_t> actuations;             // "step|ok" -> count
    size_t escalations = 0, takeovers = 0, inherited = 0;
    std::vector<std::string> openHolds;
    std::string witnessState = "none";                    // none | ok | unreachable | alarm: from the last witness_* entry
    uint64_t lastIndex = 0;
};

LedgerFacts scanLedger(const std::filesystem::path& file);

struct FacilityReadings
{
    bool cduReachable = false;
    std::map<std::string, bool> pumpsOk;                  // pump id -> health OK
    std::optional<double> valveSetpoint;
    bool powerReachable = false;
    PowerReading power;
};

FacilityReadings readFacility(const FacilityConfig& cfg);

/// The whole page. `scrapeSeconds` is how long reading everything took.
std::string renderMetrics(const LedgerFacts& l, const FacilityReadings& f, double scrapeSeconds);

/// OpenMetrics label value escaping (backslash, double quote, newline).
std::string escapeLabel(const std::string& v);

} // namespace sentinel
