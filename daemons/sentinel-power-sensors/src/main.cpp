// main.cpp — sentinel-power-sensors: publish the rack power model as OpenBMC D-Bus sensors (P09).
// Plain English: the BMC reads the model rack's power over HTTP (as the Coordinator does) and shows it the standard way: one chassis, one total-power
// sensor and one power-cap object. bmcweb then fills Redfish EnvironmentMetrics (PowerWatts, PowerLimitWatts) from them. Read-only: the cap is still set
// by the Coordinator through the model. MODEL power, emulated BMC, not real hardware. Linux only (needs sdbusplus).
// Docs: docs/adr/0047-power-on-dbus.md · block observe/metrics-vs-redfish
#include <boost/asio/io_context.hpp>
#include <boost/asio/steady_timer.hpp>
#include <sdbusplus/asio/connection.hpp>
#include <sdbusplus/asio/object_server.hpp>

#include <chrono>
#include <iostream>
#include <memory>
#include <string>
#include <tuple>
#include <vector>

#include "actuators.hpp"
#include "sensors.hpp"

using namespace sentinel;

namespace
{
constexpr const char* kService = "xyz.openbmc_project.Sentinel.PowerSensors";
constexpr const char* kChassis = "/xyz/openbmc_project/inventory/system/chassis";
constexpr const char* kSensor = "/xyz/openbmc_project/sensors/power/total_power";
constexpr const char* kCap = "/xyz/openbmc_project/control/power_cap";
using Assoc = std::vector<std::tuple<std::string, std::string, std::string>>;
} // namespace

int main(int argc, char** argv)
{
    std::string facilityPath = "/etc/sentinel/facility.json";
    for (int i = 1; i < argc; ++i)
        if (std::string(argv[i]) == "--facility" && i + 1 < argc) facilityPath = argv[++i];
    try
    {
        FacilityConfig facility = FacilityConfig::load(facilityPath);
        boost::asio::io_context io;
        auto conn = std::make_shared<sdbusplus::asio::connection>(io);
        conn->request_name(kService);
        auto server = sdbusplus::asio::object_server(conn);

        // the chassis the sensors belong to: bmcweb lists Redfish Chassis from Inventory.Item.Chassis objects
        auto item = server.add_interface(kChassis, "xyz.openbmc_project.Inventory.Item");
        item->register_property("PrettyName", std::string("Sentinel emulated chassis"));
        item->register_property("Present", true);
        item->initialize();
        auto chassis = server.add_interface(kChassis, "xyz.openbmc_project.Inventory.Item.Chassis");
        chassis->initialize();

        auto sensor = server.add_interface(kSensor, "xyz.openbmc_project.Sensor.Value");
        sensor->register_property("Value", 0.0);
        sensor->register_property("MaxValue", 0.0);
        sensor->register_property("MinValue", 0.0);
        sensor->register_property("Unit", std::string("xyz.openbmc_project.Sensor.Value.Unit.Watts"));
        sensor->initialize();
        auto purpose = server.add_interface(kSensor, "xyz.openbmc_project.Sensor.Purpose");
        purpose->register_property("Purpose", std::vector<std::string>{"xyz.openbmc_project.Sensor.Purpose.SensorPurpose.TotalPower"});
        purpose->initialize();
        auto status = server.add_interface(kSensor, "xyz.openbmc_project.State.Decorator.OperationalStatus");
        status->register_property("Functional", false);
        status->initialize();
        auto sensorAssoc = server.add_interface(kSensor, "xyz.openbmc_project.Association.Definitions");
        sensorAssoc->register_property("Associations", Assoc{{"chassis", "all_sensors", kChassis}});
        sensorAssoc->initialize();

        auto cap = server.add_interface(kCap, "xyz.openbmc_project.Control.Power.Cap");
        cap->register_property("PowerCap", kCapInvalid);
        cap->register_property("PowerCapEnable", false);
        cap->register_property("MinPowerCapValue", uint32_t(0));
        cap->register_property("MaxPowerCapValue", uint32_t(0));
        cap->register_property("DefaultPowerCap", kCapInvalid);
        cap->initialize();
        auto capAssoc = server.add_interface(kCap, "xyz.openbmc_project.Association.Definitions");
        capAssoc->register_property("Associations", Assoc{{"controls", "controlled_by", kChassis}});
        capAssoc->initialize();

        auto timer = std::make_shared<boost::asio::steady_timer>(io);
        std::function<void()> tick = [&]() {
            std::string err;
            PowerReading r = readPower(facility, err);
            SensorValues v = makeSensorValues(err.empty(), r.powerW, r.budgetW, r.capW);
            status->set_property("Functional", v.functional);
            if (v.functional) // a failed read keeps the last values but marks the sensor not functional
            {
                sensor->set_property("Value", v.valueW);
                sensor->set_property("MaxValue", v.maxW);
                sensor->set_property("MinValue", v.minW);
                cap->set_property("PowerCap", v.capW);
                cap->set_property("PowerCapEnable", v.capEnabled);
                cap->set_property("MinPowerCapValue", v.capMinW);
                cap->set_property("MaxPowerCapValue", v.capMaxW);
            }
            timer->expires_after(std::chrono::seconds(1));
            timer->async_wait([&](const boost::system::error_code& ec) { if (!ec) tick(); });
        };
        tick();
        io.run();
    }
    catch (const std::exception& e)
    {
        std::cerr << "sentinel-power-sensors: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
