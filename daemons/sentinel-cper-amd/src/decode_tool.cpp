// decode_tool.cpp — sentinel-amd-decode <record.cper>: prints the decoded AMD fields as JSON (used by tests and demos).
#include <fstream>
#include <iostream>
#include <iterator>
#include <vector>

#include "amd_decode.hpp"

int main(int argc, char** argv)
{
    if (argc != 2)
    {
        std::cerr << "usage: sentinel-amd-decode <record.cper>\n";
        return 2;
    }
    std::ifstream in(argv[1], std::ios::binary);
    std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(in)), {});
    try
    {
        std::cout << sentinel::amd::decodeRecord(bytes).dump(2) << "\n";
    }
    catch (const std::exception& e)
    {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
