// blindwindow.hpp — getting ready for the minutes when the BMC restarts, and catching up afterwards.
// Plain English: while the BMC restarts nobody is watching the rack. Before the restart the Coordinator (1) asks its own rules whether a restart is allowed now,
// (2) tells the rack "hold the safe fan duty and raise an alarm if I am silent for 30 s" (thermal plant + host watchdog), and (3) notes how far the cooling unit's
// event log has got. After the restart it reads the log from that note on and responds to everything that happened in the gap as if it had been live.
// Emulated: the thermal plant and the cooling unit are simulators of ours. Docs: docs/adr/0039 (P07a, H1), blocks/lifecycle/bmc-self-update/README.md.
#pragma once
#include <cstdint>
#include <functional>
#include <string>
#include <vector>

#include "actuators.hpp"
#include "coordinator.hpp"
#include "http_client.hpp"

namespace sentinel
{

struct BlindWindowConfig
{
    std::string thermalAddress = "10.0.2.2:8072"; // thermal plant + host watchdog (bench host seen from the emulated BMC)
    int safeDuty = 100;                            // percent fan duty to hold during the window
    int watchdogS = 30;                            // host watchdog silence limit
    int timeoutMs = 3000;
    std::string cursorPath = "/var/lib/sentinel/blind-window.cursor";
    static BlindWindowConfig load(const std::string& path); // missing file => defaults; a bad file throws std::invalid_argument
};

using HttpFn = std::function<HttpResponse(const std::string&, const std::string&, const std::string&, const std::string&, int)>;

struct PrepareResult
{
    std::string verdict;      // the Coordinator's decision for bmc.restart: allow | defer | deny
    std::string ruleId;
    std::string text;
    bool thermalArmed = false; // the rack acknowledged the safe state and the watchdog
    bool cursorSaved = false;
    int64_t cursor = -1;      // cooling-unit event sequence number noted before the restart (-1 = could not be read)
    std::string detail;       // plain sentence about anything that did not work
    uint64_t ledgerIndex = 0;
};

/// Decides `bmc.restart` (holds and rules apply). Only on "allow": arms the rack, reads and stores the event cursor. Writes `blind_window_prepared` to the ledger.
PrepareResult prepareBlindWindow(Coordinator& c, Ledger& ledger, const BlindWindowConfig& cfg, const FacilityConfig& fac, const std::string& reason,
                                 const HttpFn& http = httpRequest);

struct CatchUpResult
{
    bool attempted = false; // a cursor file existed
    bool ok = false;        // events were read and every one was handled
    int64_t from = -1, to = -1;
    unsigned events = 0, handled = 0;
    std::string detail;
    std::vector<FacilityResult> responses;
    uint64_t ledgerIndex = 0;
};

/// After a restart: if a cursor is stored, read the cooling unit's events since then, hand each leak/pump change to `onFacility`, disarm the host watchdog,
/// write `blind_window_caught_up`, and remove the cursor. If the unit cannot be read the cursor is kept so the next start tries again. Never throws.
CatchUpResult catchUpAfterRestart(Coordinator& c, Ledger& ledger, const BlindWindowConfig& cfg, const FacilityConfig& fac, const HttpFn& http = httpRequest);

/// A cooling-unit log entry as a facility report {kind,name,level,state}, or null when it is not a leak or pump change.
nlohmann::json cduEventToReport(const nlohmann::json& ev);

} // namespace sentinel
