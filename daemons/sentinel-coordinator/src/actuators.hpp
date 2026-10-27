// actuators.hpp — the real-world steps of the graded facility response.
// Plain English: "close the valve" means: ask the cooling unit over its Redfish interface, then read the valve back to
// make sure it really is closed. A step is only reported ok when the read-back confirms it.
// The power-off request is done in main.cpp (it needs the BMC's message bus).
#pragma once
#include <map>
#include <string>

#include "coordinator.hpp"

namespace sentinel
{

struct FacilityConfig
{
    std::string cduAddress = "10.0.2.2:8070"; // host:port of the cooling unit (the bench host seen from the emulated BMC)
    std::string valvePath = "/redfish/v1/Chassis/CDU/Controls/PrimaryValve";
    std::string pumpsPath = "/redfish/v1/ThermalEquipment/CDUs/1/Pumps";
    int timeoutMs = 3000;
    int pollTimeoutMs = 500; // the pump poll must never hold the Coordinator for long
    // P08 (F6): the emulated rack power model, read like the cooling unit. Redfish Power shape: PowerControl[0].{PowerConsumedWatts, PowerAllocatedWatts, PowerLimit.LimitInWatts, Oem.Sentinel.{DemandWatts, EnergyJoules}}
    std::string powerAddress = "10.0.2.2:8072";
    std::string powerPath = "/redfish/v1/Chassis/Rack/Power";
    int powerCapPct = 95;        // the cap is set to this share of the budget when the rack goes over it
    int powerReleasePct = 85;    // the cap is removed when the load that wants to run is below this share of the budget ...
    int powerReleaseHoldS = 20;  // ... for this many seconds
    static FacilityConfig load(const std::string& path); // missing file => defaults; a bad file throws std::invalid_argument
};

/// Reads each pump's Status.Health from the cooling unit: {"1": "OK", "2": "Critical"}. On failure `error` says why and the map is empty.
std::map<std::string, std::string> readPumps(const FacilityConfig& cfg, std::string& error);

struct PowerReading
{
    double powerW = 0, demandW = 0, budgetW = 0, energyJ = 0;
    double capW = -1; // -1: no cap set
};

/// One read of the rack power model; on failure `error` says why.
PowerReading readPower(const FacilityConfig& cfg, std::string& error);

/// PATCH PowerControl[0].PowerLimit.LimitInWatts (watts <= 0 removes the cap) and read it back; ok only when the read-back shows the new limit.
ActuationResult setPowerCap(const FacilityConfig& cfg, double watts);

/// PATCH SetPoint 0 then GET and check SetPoint == 0.
ActuationResult closeValve(const FacilityConfig& cfg);

} // namespace sentinel
