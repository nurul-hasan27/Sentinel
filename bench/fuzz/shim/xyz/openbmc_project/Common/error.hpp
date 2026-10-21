// Stand-in: the parser throws InternalFailure on malformed packages.
#pragma once
#include <exception>
namespace sdbusplus::xyz::openbmc_project::Common::Error { struct InternalFailure : std::exception { const char* what() const noexcept override { return "InternalFailure"; } }; }
