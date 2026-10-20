// ledger_tool.cpp — small command line helper: append test entries, make a checkpoint, print the public key.
// Plain English: lets us drive the ledger from scripts and tests without the D-Bus daemon.
// Usage: sentinel-ledger-tool <ledger-file> <key-file> append <type> '<json body>' | checkpoint | pubkey
#include <iostream>

#include "ledger.hpp"

using namespace sentinel;

int main(int argc, char** argv)
{
    if (argc < 4)
    {
        std::cerr << "usage: sentinel-ledger-tool <ledger-file> <key-file> append <type> '<json>' | checkpoint | pubkey\n";
        return 2;
    }
    try
    {
        auto key = Ed25519Key::loadOrCreate(argv[2]);
        auto clock = [] {
            char buf[32];
            std::time_t t = std::time(nullptr);
            std::strftime(buf, sizeof buf, "%Y-%m-%dT%H:%M:%SZ", std::gmtime(&t));
            return std::string(buf);
        };
        Ledger l(argv[1], &key, "sentinel-ledger", clock);
        std::string cmd = argv[3];
        if (cmd == "append" && argc >= 6)
        {
            auto e = l.append(argv[4], nlohmann::json::parse(argv[5]));
            std::cout << e.index << " " << e.hash << "\n";
        }
        else if (cmd == "checkpoint")
        {
            std::cout << l.checkpoint();
        }
        else if (cmd == "pubkey")
        {
            std::cout << toHex(key.publicKey()) << "\n";
        }
        else
        {
            std::cerr << "unknown command\n";
            return 2;
        }
    }
    catch (const std::exception& e)
    {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
