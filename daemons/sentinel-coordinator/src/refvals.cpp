#include "refvals.hpp"

#include <nlohmann/json.hpp>

#include <fstream>
#include <sstream>
#include <stdexcept>

#include "ledger.hpp"

namespace sentinel
{

using nlohmann::json;

static Bytes fromB64(const std::string& s)
{
    static const std::string tbl = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    Bytes out;
    unsigned buf = 0;
    int bits = 0;
    for (char c : s)
    {
        if (c == '=') break;
        auto p = tbl.find(c);
        if (p == std::string::npos) throw std::invalid_argument("signature is not valid base64");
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

RefValues loadRefValues(const std::string& path, const Bytes& pub)
{
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::invalid_argument("reference values file not found: " + path);
    std::stringstream ss;
    ss << in.rdbuf();
    std::string text = ss.str();
    json doc;
    try { doc = json::parse(text); }
    catch (const json::parse_error& e) { throw std::invalid_argument(std::string("reference values are not valid JSON: ") + e.what()); }
    if (!doc.is_object() || doc.value("format", "") != "sentinel.refvals/v1")
        throw std::invalid_argument("reference values: expected format sentinel.refvals/v1");
    if (!doc.contains("signature") || !doc["signature"].is_string())
        throw std::invalid_argument("reference values are not signed");
    json body = doc;
    body.erase("signature");
    Bytes sig = fromB64(doc["signature"].get<std::string>());
    std::string canon = canonicalJson(body);
    if (!Ed25519Key::verify(pub, Bytes(canon.begin(), canon.end()), sig))
        throw std::invalid_argument("reference values: signature does not verify with the provisioning key (file changed or signed by someone else)");
    RefValues rv;
    rv.deviceClass = doc.value("device_class", "");
    rv.source = doc.value("source", "");
    rv.firmwareVersion = doc.value("firmware_version", "");
    if (!doc.contains("measurements") || !doc["measurements"].is_object() || doc["measurements"].empty())
        throw std::invalid_argument("reference values: no measurements");
    for (auto it = doc["measurements"].begin(); it != doc["measurements"].end(); ++it)
    {
        if (!it.value().is_string()) throw std::invalid_argument("reference values: measurement values must be hex strings");
        rv.value[static_cast<unsigned>(std::stoul(it.key()))] = it.value().get<std::string>();
    }
    Bytes raw(text.begin(), text.end());
    rv.bundleSha256 = toHex(sha256(raw));
    return rv;
}

std::vector<MeasurementBlock> parseMeasurementBlocks(const Bytes& b)
{
    std::vector<MeasurementBlock> out;
    size_t i = 0;
    while (i < b.size())
    {
        if (b.size() - i < 4) throw std::invalid_argument("measurement data is truncated (block header)");
        MeasurementBlock m;
        m.index = b[i];
        size_t size = b[i + 2] | (b[i + 3] << 8);
        i += 4;
        if (size < 3 || b.size() - i < size) throw std::invalid_argument("measurement data is truncated (block body)");
        m.valueType = b[i];
        size_t vsize = b[i + 1] | (b[i + 2] << 8);
        if (vsize + 3 != size) throw std::invalid_argument("measurement block sizes disagree");
        m.value.assign(b.begin() + i + 3, b.begin() + i + 3 + vsize);
        i += size;
        out.push_back(std::move(m));
    }
    return out;
}

} // namespace sentinel
