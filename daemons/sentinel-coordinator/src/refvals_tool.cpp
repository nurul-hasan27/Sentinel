// refvals_tool.cpp — command line check of a signed reference-values file. Plain English: "would the BMC accept this file?"
// Usage: sentinel-refvals-tool <file> <provisioning-public-key-hex>   (prints one line per value; exit 1 + message if refused)
#include <iostream>

#include "refvals.hpp"

int main(int argc, char** argv)
{
    if (argc != 3)
    {
        std::cerr << "usage: sentinel-refvals-tool <file> <provisioning-public-key-hex>\n";
        return 2;
    }
    try
    {
        auto rv = sentinel::loadRefValues(argv[1], sentinel::fromHex(argv[2]));
        std::cout << "device_class " << rv.deviceClass << "\nsource " << rv.source << "\nsha256 " << rv.bundleSha256 << "\n";
        for (auto& [i, v] : rv.value) std::cout << i << " " << v << "\n";
        return 0;
    }
    catch (const std::exception& e)
    {
        std::cerr << "REFUSED: " << e.what() << "\n";
        return 1;
    }
}
