// sensors.hpp — what the power sensor service publishes, as plain data (P09). Plain English: turn one reading of the rack power model into the
// numbers for a standard OpenBMC power sensor and power-cap object, so Redfish EnvironmentMetrics can show them. MODEL power, not a real meter.
// Docs: docs/adr/0047-power-on-dbus.md
#pragma once
#include <cstdint>
#include <string>

namespace sentinel
{

constexpr uint32_t kCapInvalid = 0xFFFFFFFFu; // "no cap" in xyz.openbmc_project.Control.Power.Cap

struct SensorValues
{
    double valueW = 0, maxW = 0, minW = 0;
    bool functional = false;
    uint32_t capW = kCapInvalid, capMinW = 0, capMaxW = 0, capDefaultW = kCapInvalid;
    bool capEnabled = false;
};

/// From one model reading: power now, the budget (max), whether a cap is set. A failed read (`ok` false) gives a non-functional sensor with the last value kept by the caller.
SensorValues makeSensorValues(bool ok, double powerW, double budgetW, double capW);

} // namespace sentinel
