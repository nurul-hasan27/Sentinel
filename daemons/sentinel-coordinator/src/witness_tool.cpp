// witness_tool.cpp — test helper: do what the Coordinator does every few seconds, once, for a ledger file. Plain English: lets the Python tests run the real C++
// witness client against the real Python witness. Usage: sentinel-witness-send <ledger.jsonl> <key-file> <host:port> [append-N-events]
// Prints ok|tamper|unreachable|need|error and the witness size. Not installed on the BMC. Docs: docs/adr/0037-ledger-witness-and-checkpoints.md.
#include <iostream>

#include "witness.hpp"

int main(int argc, char** argv)
{
    if (argc < 4 || argc > 5)
    {
        std::cerr << "usage: sentinel-witness-send <ledger.jsonl> <key-file> <host:port> [append-N-events]\n";
        return 2;
    }
    try
    {
        auto key = sentinel::Ed25519Key::loadOrCreate(argv[2]);
        sentinel::Ledger ledger(argv[1], &key, "sentinel-ledger", [] { return std::string("2026-10-22T10:00:00Z"); });
        if (argc == 5)
            for (int i = 0, n = std::stoi(argv[4]); i < n; ++i) ledger.append("event", {{"n", i}});
        sentinel::WitnessClient c(sentinel::WitnessConfig{argv[3], 10, 3000});
        sentinel::WitnessResult r;
        for (int round = 0; round < 50; ++round)
        {
            r = c.tick(ledger);
            if (r.status != sentinel::WitnessStatus::Ok || r.witnessSize >= ledger.size()) break;
        }
        const char* names[] = {"disabled", "ok", "need", "tamper", "unreachable", "error"};
        std::cout << names[static_cast<int>(r.status)] << " " << r.witnessSize << " " << ledger.size() << " " << r.detail << "\n";
        return r.status == sentinel::WitnessStatus::Ok ? 0 : 1;
    }
    catch (const std::exception& e)
    {
        std::cout << "error 0 0 " << e.what() << "\n";
        return 1;
    }
}
