// sensors.cpp — see sensors.hpp.
#include "sensors.hpp"

#include <cmath>

namespace sentinel
{

SensorValues makeSensorValues(bool ok, double powerW, double budgetW, double capW)
{
    SensorValues v;
    v.functional = ok;
    if (!ok) return v;
    v.valueW = powerW;
    v.maxW = budgetW * 1.5; // headroom above the budget so a surge fits inside the sensor's range (fixed model number)
    v.minW = 0;
    v.capMinW = static_cast<uint32_t>(std::floor(budgetW * 0.5));
    v.capMaxW = static_cast<uint32_t>(std::floor(budgetW));
    v.capDefaultW = kCapInvalid;
    if (capW > 0)
    {
        v.capW = static_cast<uint32_t>(std::floor(capW));
        v.capEnabled = true;
    }
    return v;
}

} // namespace sentinel
