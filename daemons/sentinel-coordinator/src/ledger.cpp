#include "ledger.hpp"

#include <fcntl.h>
#include <unistd.h>

#include <fstream>
#include <stdexcept>

namespace sentinel
{

using nlohmann::json;

std::string canonicalJson(const json& j)
{
    // nlohmann::json keeps object keys sorted (std::map); dump() is compact; third arg false keeps UTF-8 unescaped.
    return j.dump(-1, ' ', false, json::error_handler_t::strict);
}

static Bytes concat(std::initializer_list<const Bytes*> parts, uint8_t prefix)
{
    Bytes out{prefix};
    for (auto* p : parts)
    {
        out.insert(out.end(), p->begin(), p->end());
    }
    return out;
}

static Bytes mth(const std::vector<Bytes>& leaves, size_t lo, size_t hi)
{
    size_t n = hi - lo;
    if (n == 1)
    {
        return leaves[lo];
    }
    size_t k = 1;
    while (k * 2 < n)
    {
        k *= 2; // largest power of two strictly less than n
    }
    Bytes l = mth(leaves, lo, lo + k);
    Bytes r = mth(leaves, lo + k, hi);
    return sha256(concat({&l, &r}, 0x01));
}

Bytes merkleRoot(const std::vector<Bytes>& leaves)
{
    if (leaves.empty())
    {
        return sha256({});
    }
    return mth(leaves, 0, leaves.size());
}

json LedgerEntry::toJson() const
{
    return json{{"index", index}, {"ts", ts}, {"type", type}, {"body", body}, {"prev_hash", prevHash}, {"hash", hash}};
}

std::string computeEntryHash(const LedgerEntry& e)
{
    json j = e.toJson();
    j.erase("hash");
    std::string c = canonicalJson(j);
    Bytes data{0x00};
    data.insert(data.end(), c.begin(), c.end());
    return toHex(sha256(data));
}

static const std::string kZeroHash(64, '0');

Ledger::Ledger(std::filesystem::path file, const Ed25519Key* key, std::string origin, Clock clock)
    : file_(std::move(file)), key_(key), origin_(std::move(origin)), clock_(std::move(clock))
{
    if (!std::filesystem::exists(file_))
    {
        if (file_.has_parent_path())
        {
            std::filesystem::create_directories(file_.parent_path());
        }
        std::ofstream(file_).flush();
        return;
    }
    std::ifstream in(file_);
    std::string line;
    while (std::getline(in, line))
    {
        if (line.empty())
        {
            continue;
        }
        json j = json::parse(line);
        LedgerEntry e;
        e.index = j.at("index");
        e.ts = j.at("ts");
        e.type = j.at("type");
        e.body = j.at("body");
        e.prevHash = j.at("prev_hash");
        e.hash = j.at("hash");
        std::string expectPrev = entries_.empty() ? kZeroHash : entries_.back().hash;
        if (e.index != entries_.size() || e.prevHash != expectPrev || computeEntryHash(e) != e.hash)
        {
            throw std::runtime_error("ledger file is not an intact chain at index " + std::to_string(e.index));
        }
        leaves_.push_back(fromHex(e.hash));
        entries_.push_back(std::move(e));
    }
}

void Ledger::write(const LedgerEntry& e)
{
    std::ofstream out(file_, std::ios::app);
    out << canonicalJson(e.toJson()) << "\n";
    out.flush();
    out.close();
    // Best effort durability: reopen and fsync.
    int fd = ::open(file_.c_str(), 0);
    if (fd >= 0)
    {
        ::fsync(fd);
        ::close(fd);
    }
}

LedgerEntry Ledger::append(const std::string& type, const json& body)
{
    LedgerEntry e;
    e.index = entries_.size();
    e.ts = clock_();
    e.type = type;
    e.body = body;
    e.prevHash = entries_.empty() ? kZeroHash : entries_.back().hash;
    e.hash = computeEntryHash(e);
    write(e);
    leaves_.push_back(fromHex(e.hash));
    entries_.push_back(e);
    return e;
}

Bytes Ledger::root(size_t n) const
{
    if (n > leaves_.size())
    {
        throw std::out_of_range("root(n): n larger than ledger");
    }
    return merkleRoot(std::vector<Bytes>(leaves_.begin(), leaves_.begin() + static_cast<long>(n)));
}

std::string Ledger::noteText(size_t n) const
{
    return origin_ + "\n" + std::to_string(n) + "\n" + base64(root(n)) + "\n";
}

std::string Ledger::signedNoteFor(size_t n) const
{
    if (!key_) throw std::runtime_error("no signing key configured");
    if (n > entries_.size()) throw std::out_of_range("the ledger has fewer entries than asked for");
    return signNote(noteText(n), origin_, *key_);
}

std::string signNote(const std::string& text, const std::string& name, const Ed25519Key& key)
{
    Bytes msg(text.begin(), text.end());
    Bytes sig = key.sign(msg);
    // key id = first 4 bytes of SHA-256(name || "\n" || 0x01 || public key)
    Bytes idIn(name.begin(), name.end());
    idIn.push_back('\n');
    idIn.push_back(0x01);
    Bytes pub = key.publicKey();
    idIn.insert(idIn.end(), pub.begin(), pub.end());
    Bytes id = sha256(idIn);
    Bytes blob(id.begin(), id.begin() + 4);
    blob.insert(blob.end(), sig.begin(), sig.end());
    return text + "\n\xE2\x80\x94 " + name + " " + base64(blob) + "\n";
}

std::string Ledger::checkpoint()
{
    if (!key_)
    {
        throw std::runtime_error("no signing key configured");
    }
    size_t n = entries_.size();
    std::string text = noteText(n);
    std::string note = signNote(text, origin_, *key_);
    append("checkpoint", json{{"size", n}, {"root", toHex(root(n))}, {"note", note}});
    std::ofstream(file_.string() + ".checkpoint") << note;
    return note;
}

} // namespace sentinel
