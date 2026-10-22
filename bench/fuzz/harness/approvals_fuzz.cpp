// approvals_fuzz.cpp — libFuzzer target for the approver roster reader and the approval checker (P07a task 5).
// Plain English: random bytes become (a) a roster file, signed with a test key half of the time so the checks behind the signature are reached, and (b) a list
// of approvals. A crash or sanitizer report would mean a file or a request could break the Coordinator.
#include <nlohmann/json.hpp>

#include <cstdint>
#include <filesystem>
#include <fstream>
#include <string>

#include <unistd.h>

#include "approvals.hpp"
#include "ledger.hpp"

using namespace sentinel;

extern "C" int LLVMFuzzerTestOneInput(const uint8_t* data, size_t size)
{
    static Ed25519Key key = Ed25519Key::generate();
    static const std::filesystem::path file = std::filesystem::temp_directory_path() / ("fuzz-roster-" + std::to_string(getpid()) + ".json");
    if (size < 2) return 0;
    std::string text(reinterpret_cast<const char*>(data) + 1, size - 1);
    nlohmann::json doc = nlohmann::json::parse(text, nullptr, false);
    std::string fileText = text;
    if ((data[0] & 1) && doc.is_object())
    {
        doc.erase("signature");
        std::string canon = canonicalJson(doc);
        doc["signature"] = base64(key.sign(Bytes(canon.begin(), canon.end())));
        fileText = doc.dump();
    }
    std::ofstream(file, std::ios::binary) << fileText;
    try
    {
        Roster r = loadRoster(file.string(), key.publicKey());
        nlohmann::json approvals = doc.is_object() && doc.contains("approvals") ? doc["approvals"] : nlohmann::json::array();
        checkApprovals(r, "leak-critical", 7, approvals, 1700000000, {});
        checkApprovals(r, "device-untrusted:1_9", 3, doc, 1700000000, {"00"});
    }
    catch (const std::invalid_argument&) {}
    return 0;
}
