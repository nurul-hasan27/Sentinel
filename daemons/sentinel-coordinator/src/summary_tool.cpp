// summary_tool.cpp — sentinel-cper-summary <record.cper>: prints the event summary the Coordinator would see (JSON).
#include <fstream>
#include <iostream>
#include <iterator>
#include <vector>

#include "cper_summary.hpp"

int main(int argc, char** argv)
{
    if (argc != 2)
    {
        std::cerr << "usage: sentinel-cper-summary <record.cper>\n";
        return 2;
    }
    std::ifstream in(argv[1], std::ios::binary);
    std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(in)), {});
    try
    {
        std::cout << sentinel::summariseCper(bytes).dump(2) << "\n";
    }
    catch (const std::exception& e)
    {
        std::cerr << "error: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
