// permit_tool.cpp — test helper: make an activation permit with a key file, the same bytes the Coordinator makes. Plain English: lets the Python tests of the
// pretend device check a permit that C++ signed. Usage: sentinel-permit-tool <key-file> <kind 1|2> <issued-epoch> <ttl-s> <image-sha256-hex> (prints the token as hex).
// Not installed on the BMC. Docs: docs/adr/0035-activation-permit.md.
#include <iostream>

#include "crypto.hpp"

int main(int argc, char** argv)
{
    if (argc != 6)
    {
        std::cerr << "usage: sentinel-permit-tool <key-file> <kind 1|2> <issued-epoch> <ttl-s> <image-sha256-hex>\n";
        return 2;
    }
    try
    {
        auto key = sentinel::Ed25519Key::loadOrCreate(argv[1]);
        sentinel::Bytes head = {static_cast<uint8_t>(std::stoi(argv[2]))};
        sentinel::Bytes nonce = sentinel::randomBytes(8);
        head.insert(head.end(), nonce.begin(), nonce.end());
        uint64_t issued = std::stoull(argv[3]);
        for (int i = 7; i >= 0; --i) head.push_back(static_cast<uint8_t>((issued >> (8 * i)) & 0xFF));
        int ttl = std::stoi(argv[4]);
        head.push_back(static_cast<uint8_t>(ttl >> 8));
        head.push_back(static_cast<uint8_t>(ttl & 0xFF));
        sentinel::Bytes image = sentinel::fromHex(argv[5]);
        head.insert(head.end(), image.begin(), image.end());
        static const std::string domain("sentinel-permit/v2\0", 19);
        sentinel::Bytes msg(domain.begin(), domain.end());
        msg.insert(msg.end(), head.begin(), head.end());
        sentinel::Bytes token = head, sig = key.sign(msg);
        token.insert(token.end(), sig.begin(), sig.end());
        std::cout << sentinel::toHex(token) << "\n";
        return 0;
    }
    catch (const std::exception& e)
    {
        std::cerr << e.what() << "\n";
        return 1;
    }
}
