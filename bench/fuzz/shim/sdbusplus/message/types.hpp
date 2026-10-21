// Stand-in for sdbusplus on the Mac fuzz build: the PLDM package parser only needs the name object_path.
#pragma once
#include <string>
namespace sdbusplus { using object_path = std::string; }
