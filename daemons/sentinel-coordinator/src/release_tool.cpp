// release_tool.cpp — command line check of a package against the signed release list. Plain English: "would the BMC let this file be installed?"
// Usage: sentinel-release-tool <release.json> <release-public-key-hex> <device-class> <package-file> [version] [running-version] [now-unix]
// Prints "allow|<reason>|<detail>" (exit 0) or "refuse|<reason>|<detail>" (exit 1). Exit 2 = bad usage. Docs: docs/adr/0034 (P07a).
#include <ctime>
#include <fstream>
#include <iostream>
#include <iterator>

#include "release.hpp"

int main(int argc, char** argv)
{
    if (argc < 5 || argc > 8)
    {
        std::cerr << "usage: sentinel-release-tool <release.json> <release-public-key-hex> <device-class> <package-file> [version] [running-version] [now-unix]\n";
        return 2;
    }
    try
    {
        auto m = sentinel::loadReleaseManifest(argv[1], sentinel::fromHex(argv[2]));
        std::ifstream in(argv[4], std::ios::binary);
        if (!in) throw std::invalid_argument(std::string("package file not found: ") + argv[4]);
        sentinel::Bytes pkg((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
        std::string hash = sentinel::toHex(sentinel::sha256(pkg));
        int64_t now = argc > 7 ? std::stoll(argv[7]) : static_cast<int64_t>(std::time(nullptr));
        auto v = sentinel::checkRelease(m, argv[3], hash, argc > 5 ? argv[5] : "", argc > 6 ? argv[6] : "", now);
        std::cout << (v.allowed ? "allow" : "refuse") << "|" << v.reason << "|" << v.detail << "|sha256=" << hash << "|list=" << m.fileSha256 << "\n";
        return v.allowed ? 0 : 1;
    }
    catch (const std::exception& e)
    {
        std::string w = e.what();
        std::string reason = w.rfind("unsigned", 0) == 0 ? "unsigned" : w.rfind("bad-signature", 0) == 0 ? "bad-signature" : "bad-list";
        std::cout << "refuse|" << reason << "|" << w << "\n";
        return 1;
    }
}
