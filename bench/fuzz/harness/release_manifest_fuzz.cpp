// release_manifest_fuzz.cpp — libFuzzer target for the signed release list parser (P07a task 2).
// Plain English: throws random bytes at the release-list reader. Half of the inputs are used as they are (they fail the signature, which is the
// normal case); the other half are treated as the JSON body and signed with a test key first, so the checks behind the signature are reached too.
// A crash or sanitizer report here means a remote-controlled file could break the Coordinator. Docs: docs/phases/P07a-closure-and-bmc-update/PLAN.md section 7.
#include <nlohmann/json.hpp>

#include <cstdint>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>

#include <unistd.h>

#include "ledger.hpp"
#include "release.hpp"

using namespace sentinel;

extern "C" int LLVMFuzzerTestOneInput(const uint8_t* data, size_t size)
{
    static Ed25519Key key = Ed25519Key::generate();
    static const std::filesystem::path file = std::filesystem::temp_directory_path() / ("fuzz-release-" + std::to_string(getpid()) + ".json");
    std::string text(reinterpret_cast<const char*>(data), size);
    if (size > 0 && (data[0] & 1) && size > 1)
    {
        nlohmann::json doc = nlohmann::json::parse(text.substr(1), nullptr, false);
        if (doc.is_object())
        {
            doc.erase("signature");
            std::string canon = canonicalJson(doc);
            doc["signature"] = base64(key.sign(Bytes(canon.begin(), canon.end())));
            text = doc.dump();
        }
    }
    std::ofstream(file, std::ios::binary) << text;
    try
    {
        auto m = loadReleaseManifest(file.string(), key.publicKey());
        checkRelease(m, m.deviceClass, m.releases.empty() ? std::string(64, '0') : m.releases[0].sha256, "", "1.0.0", m.issued);
    }
    catch (const std::invalid_argument&) {}
    return 0;
}
