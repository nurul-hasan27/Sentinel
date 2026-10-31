// ledger_helper.hpp — test helper: all entries of a ledger as a vector (the Ledger itself no longer keeps them in memory; P09 amendment 1).
// Plain English: lets a test look at every line of the ledger at once, by reading the file back through the same checks the daemon uses.
#pragma once
#include <vector>

#include "ledger.hpp"

inline std::vector<sentinel::LedgerEntry> allEntries(const sentinel::Ledger& l) { return l.read(0, l.size()); }
