// Fuzz harness: the PLDM firmware update package parser of pldm (fw-update/package_parser.cpp at the image's pin 71b1b2b675).
// Plain English: feeds random and mutated "firmware package" bytes to the BMC's package reader and lets the sanitizers report any memory error.
// The same two calls pldmd makes: parsePkgHeader() on the header, then parse() on the whole header area. Exceptions are the parser's normal
// way to say "malformed" and are not failures. Built by bench/fuzz/build-fuzz.sh; crashes are kept in docs/private (see ADR 0026).
#include "fw-update/package_parser.hpp"

#include <cstddef>
#include <cstdint>
#include <vector>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t* data, size_t size)
{
    std::vector<uint8_t> pkg(data, data + size);
    try
    {
        auto parser = pldm::fw_update::parsePkgHeader(pkg);
        if (parser)
        {
            parser->parse(pkg);
        }
    }
    catch (...)
    {
    }
    return 0;
}
