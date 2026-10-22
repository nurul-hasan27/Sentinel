// approvals_tool.cpp — test helper: would the Coordinator accept these approvals? Plain English: lets the Python tests check approvals that Python signed with the
// C++ checker. Usage: sentinel-approvals-tool <roster.json> <provisioning-public-key-hex> <hold> <set-at> <approvals.json> <now-epoch> [bmc-id]. Prints "ok|<approvers>" or
// "<reason>|<detail>". Not installed on the BMC. Docs: docs/adr/0036-two-person-hold-release.md.
#include <fstream>
#include <iostream>

#include "approvals.hpp"

int main(int argc, char** argv)
{
    if (argc != 7 && argc != 8)
    {
        std::cerr << "usage: sentinel-approvals-tool <roster.json> <provisioning-pub-hex> <hold> <set-at> <approvals.json> <now> [bmc-id]\n";
        return 2;
    }
    try
    {
        auto roster = sentinel::loadRoster(argv[1], sentinel::fromHex(argv[2]));
        std::ifstream in(argv[5]);
        auto approvals = nlohmann::json::parse(in);
        auto r = sentinel::checkApprovals(roster, argv[3], std::stoull(argv[4]), approvals, std::stoll(argv[6]), {}, argc == 8 ? argv[7] : "");
        if (r.ok)
        {
            std::cout << "ok|";
            for (size_t i = 0; i < r.approvers.size(); ++i) std::cout << (i ? "," : "") << r.approvers[i];
            std::cout << "\n";
            return 0;
        }
        std::cout << r.reason << "|" << r.detail << "\n";
        return 1;
    }
    catch (const std::exception& e)
    {
        std::cout << "bad-roster|" << e.what() << "\n";
        return 1;
    }
}
