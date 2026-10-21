// Stand-in for pldm common/utils.hpp: only utils::toString(variable_field) is used by the package parser (copied behaviour: printable bytes only).
#pragma once
#include <libpldm/base.h>
#include <string>
namespace pldm::utils { inline std::string toString(const struct variable_field& var) {
    if (var.ptr == nullptr || !var.length) return "";
    std::string s(reinterpret_cast<const char*>(var.ptr), var.length);
    for (auto& c : s) if (c < 32 || c > 126) c = ' ';
    return s; } }
