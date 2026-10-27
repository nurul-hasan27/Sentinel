// main.cpp — sentinel-exporter: serves /metrics (OpenMetrics text) from the BMC. No D-Bus: it reads the ledger file and asks the facility models.
// Plain English: a small web page of numbers for monitoring tools. By default it listens only on the BMC itself (127.0.0.1:9101), so nothing outside can read it;
// opening it to the network is a setting (bind=) and makes it a documented network door that the exposure check must list.
// Docs: docs/adr/0042-metrics-exporter.md.
#include <chrono>
#include <fstream>
#include <iostream>
#include <thread>

#include "http_server.hpp"
#include "metrics.hpp"

using namespace sentinel;

int main(int argc, char** argv)
{
    std::string conf = "/etc/sentinel/exporter.conf", ledger = "/var/lib/sentinel/ledger.jsonl", facilityPath = "/etc/sentinel/facility.json", bind = "127.0.0.1";
    int port = 9101;
    for (int i = 1; i + 1 < argc; i += 2)
    {
        std::string a = argv[i];
        if (a == "--config") conf = argv[i + 1];
        else if (a == "--ledger") ledger = argv[i + 1];
        else if (a == "--facility") facilityPath = argv[i + 1];
        else if (a == "--bind") bind = argv[i + 1];
        else if (a == "--port") port = std::stoi(argv[i + 1]);
    }
    try
    {
        std::ifstream in(conf);
        std::string line;
        while (std::getline(in, line))
        {
            auto eq = line.find('=');
            if (eq == std::string::npos || line[0] == '#') continue;
            std::string k = line.substr(0, eq), v = line.substr(eq + 1);
            if (k == "bind") bind = v;
            else if (k == "port") port = std::stoi(v);
        }
        FacilityConfig facility = FacilityConfig::load(facilityPath);
        HttpServer server;
        server.setContentType("application/openmetrics-text; version=1.0.0; charset=utf-8");
        server.start(bind, port, [&](const std::string& target) -> std::pair<int, std::string> {
            if (target != "/metrics") return {404, "# not found; the page is /metrics\n# EOF\n"};
            auto t0 = std::chrono::steady_clock::now();
            LedgerFacts l = scanLedger(ledger);
            FacilityReadings f = readFacility(facility);
            double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            return {200, renderMetrics(l, f, secs)};
        });
        std::cerr << "sentinel-exporter: serving /metrics on " << bind << ":" << server.port() << (bind == "127.0.0.1" ? " (loopback only)" : " (NETWORK BIND: listed as a documented door)") << std::endl;
        for (;;) std::this_thread::sleep_for(std::chrono::hours(24));
    }
    catch (const std::exception& e)
    {
        std::cerr << "sentinel-exporter: " << e.what() << std::endl;
        return 1;
    }
}
