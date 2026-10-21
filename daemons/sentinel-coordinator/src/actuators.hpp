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
    static FacilityConfig load(const std::string& path); // missing file => defaults; a bad file throws std::invalid_argument
};

/// Reads each pump's Status.Health from the cooling unit: {"1": "OK", "2": "Critical"}. On failure `error` says why and the map is empty.
std::map<std::string, std::string> readPumps(const FacilityConfig& cfg, std::string& error);

/// PATCH SetPoint 0 then GET and check SetPoint == 0.
ActuationResult closeValve(const FacilityConfig& cfg);

} // namespace sentinel
