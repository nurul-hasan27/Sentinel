// release.cpp — signed release list check. Plain English: see release.hpp. Docs: docs/adr/0034 (P07a), docs/phases/P07a-closure-and-bmc-update/PLAN.md.
#include "release.hpp"

#include <nlohmann/json.hpp>

#include <algorithm>
#include <fstream>
#include <sstream>
#include <stdexcept>

#include "ledger.hpp"

namespace sentinel
{

using nlohmann::json;

namespace
{
Bytes fromB64(const std::string& s)
{
    static const std::string tbl = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    Bytes out;
    unsigned buf = 0;
    int bits = 0;
    for (char c : s)
    {
        if (c == '=') break;
        auto p = tbl.find(c);
        if (p == std::string::npos) throw std::invalid_argument("bad-signature: signature is not valid base64");
        buf = (buf << 6) | static_cast<unsigned>(p);
        bits += 6;
        if (bits >= 8)
        {
            bits -= 8;
            out.push_back(static_cast<uint8_t>((buf >> bits) & 0xFF));
        }
    }
    return out;
}

bool isHex64(const std::string& s)
{
    return s.size() == 64 && std::all_of(s.begin(), s.end(), [](char c) { return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'); });
}

std::vector<unsigned long> parseVersion(const std::string& v)
{
    if (v.empty() || v.size() > 64) throw std::invalid_argument("bad version: '" + v + "'");
    std::vector<unsigned long> parts;
    std::string cur;
    for (size_t i = 0; i <= v.size(); ++i)
    {
        if (i == v.size() || v[i] == '.')
        {
            if (cur.empty() || cur.size() > 9) throw std::invalid_argument("bad version: '" + v + "'");
            parts.push_back(std::stoul(cur));
            cur.clear();
        }
        else if (v[i] >= '0' && v[i] <= '9') cur += v[i];
        else throw std::invalid_argument("bad version: '" + v + "'");
    }
    return parts;
}
} // namespace

int compareVersions(const std::string& a, const std::string& b)
{
    auto pa = parseVersion(a), pb = parseVersion(b);
    size_t n = std::max(pa.size(), pb.size());
    pa.resize(n, 0);
    pb.resize(n, 0);
    for (size_t i = 0; i < n; ++i)
        if (pa[i] != pb[i]) return pa[i] < pb[i] ? -1 : 1;
    return 0;
}

static ReleaseManifest loadReleaseManifestImpl(const std::string& path, const Bytes& pub)
{
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::invalid_argument("release list not found: " + path);
    std::stringstream ss;
    ss << in.rdbuf();
    std::string text = ss.str();
    if (text.size() > 1024 * 1024) throw std::invalid_argument("release list is too large");
    json doc;
    try { doc = json::parse(text); }
    catch (const json::parse_error& e) { throw std::invalid_argument(std::string("release list is not valid JSON: ") + e.what()); }
    if (!doc.is_object() || doc.value("format", "") != "sentinel.release/v1") throw std::invalid_argument("release list: expected format sentinel.release/v1");
    if (!doc.contains("signature") || !doc["signature"].is_string()) throw std::invalid_argument("unsigned: the release list carries no signature");
    json body = doc;
    body.erase("signature");
    Bytes sig = fromB64(doc["signature"].get<std::string>());
    std::string canon = canonicalJson(body);
    if (!Ed25519Key::verify(pub, Bytes(canon.begin(), canon.end()), sig))
        throw std::invalid_argument("bad-signature: the release list was changed or signed by someone other than the release signer");

    ReleaseManifest m;
    auto str = [&](const char* k) {
        if (!doc.contains(k) || !doc[k].is_string()) throw std::invalid_argument(std::string("release list: '") + k + "' must be a string");
        return doc[k].get<std::string>();
    };
    auto num = [&](const char* k) {
        if (!doc.contains(k) || !doc[k].is_number_integer()) throw std::invalid_argument(std::string("release list: '") + k + "' must be an integer");
        return doc[k].get<int64_t>();
    };
    m.deviceClass = str("device_class");
    m.minVersion = str("min_version");
    parseVersion(m.minVersion);
    m.issued = num("issued");
    m.expires = num("expires");
    if (m.expires <= m.issued) throw std::invalid_argument("release list: expires must be after issued");
    if (!doc.contains("releases") || !doc["releases"].is_array() || doc["releases"].size() > 1000) throw std::invalid_argument("release list: 'releases' must be a list (at most 1000)");
    for (auto& r : doc["releases"])
    {
        if (!r.is_object() || !r.contains("version") || !r["version"].is_string() || !r.contains("sha256") || !r["sha256"].is_string())
            throw std::invalid_argument("release list: every release needs a version and a sha256");
        ReleaseEntry e{r["version"].get<std::string>(), r["sha256"].get<std::string>(), r.value("rollback_of", ""), r.value("image_sha256", "")};
        parseVersion(e.version);
        if (!e.rollbackOf.empty()) parseVersion(e.rollbackOf);
        if (!isHex64(e.sha256)) throw std::invalid_argument("release list: sha256 must be 64 lower-case hex characters");
        if (!e.imageSha256.empty() && !isHex64(e.imageSha256)) throw std::invalid_argument("release list: image_sha256 must be 64 lower-case hex characters");
        for (auto& other : m.releases)
            if (other.sha256 == e.sha256) throw std::invalid_argument("release list: the same sha256 is listed twice");
        m.releases.push_back(std::move(e));
    }
    if (doc.contains("revoked"))
    {
        if (!doc["revoked"].is_array() || doc["revoked"].size() > 10000) throw std::invalid_argument("release list: 'revoked' must be a list");
        for (auto& h : doc["revoked"])
        {
            if (!h.is_string() || !isHex64(h.get<std::string>())) throw std::invalid_argument("release list: revoked entries must be sha256 hex");
            m.revoked.push_back(h.get<std::string>());
        }
    }
    Bytes raw(text.begin(), text.end());
    m.fileSha256 = toHex(sha256(raw));
    return m;
}

// Found by the fuzzer (P07a): a field of the wrong JSON type (for example "format": 1) made nlohmann throw its own type_error, which is not an
// invalid_argument. Every error from the reader is now an invalid_argument with a plain message, as the header promises.
ReleaseManifest loadReleaseManifest(const std::string& path, const Bytes& pub)
{
    try { return loadReleaseManifestImpl(path, pub); }
    catch (const nlohmann::json::exception& e) { throw std::invalid_argument(std::string("release list has a field of the wrong type: ") + e.what()); }
}

const ReleaseEntry* findRelease(const ReleaseManifest& m, const std::string& packageSha256)
{
    for (auto& e : m.releases)
        if (e.sha256 == packageSha256) return &e;
    return nullptr;
}

ReleaseVerdict checkRelease(const ReleaseManifest& m, const std::string& deviceClass, const std::string& packageSha256, const std::string& packageVersion,
                            const std::string& runningVersion, int64_t now)
{
    auto no = [](const char* reason, std::string detail) { return ReleaseVerdict{false, reason, std::move(detail)}; };
    if (m.deviceClass != deviceClass) return no("wrong-device-class", "the release list is for '" + m.deviceClass + "', not '" + deviceClass + "'");
    if (now < m.issued) return no("not-yet-valid", "the release list is dated in the future");
    if (now > m.expires) return no("expired", "the release list has expired; a new signed list is needed");
    if (std::find(m.revoked.begin(), m.revoked.end(), packageSha256) != m.revoked.end()) return no("revoked", "this exact package was withdrawn by the release signer");
    const ReleaseEntry* hit = nullptr;
    for (auto& e : m.releases)
        if (e.sha256 == packageSha256) hit = &e;
    if (!hit) return no("unlisted", "this package is not on the signed release list (unknown, changed or unsigned by the release signer)");
    if (!packageVersion.empty() && packageVersion != hit->version) return no("unlisted", "the package says version " + packageVersion + " but the list says " + hit->version + " for this file");
    try
    {
        bool belowMin = compareVersions(hit->version, m.minVersion) < 0;
        bool signedWayBack = !hit->rollbackOf.empty() && !runningVersion.empty() && compareVersions(hit->rollbackOf, runningVersion) == 0;
        if (belowMin && !signedWayBack) return no("below-minimum", "version " + hit->version + " is older than the signed minimum " + m.minVersion + " and is not a signed way back from the running version");
        return {true, signedWayBack && belowMin ? "ok-rollback" : "ok", "on the signed release list"};
    }
    catch (const std::invalid_argument& e)
    {
        return no("bad-version", e.what());
    }
}

} // namespace sentinel
