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
static constexpr size_t kMarkEvery = 64;

void MerkleFrontier::push(const Bytes& leaf)
{
    stack_.push_back({leaf, 0});
    ++count_;
    while (stack_.size() >= 2 && stack_[stack_.size() - 1].height == stack_[stack_.size() - 2].height)
    {
        Node r = std::move(stack_.back());
        stack_.pop_back();
        Node& l = stack_.back();
        l.hash = sha256(concat({&l.hash, &r.hash}, 0x01));
        ++l.height;
    }
}

Bytes MerkleFrontier::root() const
{
    if (stack_.empty())
    {
        return sha256({});
    }
    Bytes r = stack_.back().hash;
    for (size_t i = stack_.size() - 1; i-- > 0;)
    {
        r = sha256(concat({&stack_[i].hash, &r}, 0x01));
    }
    return r;
}

static LedgerEntry parseEntry(const std::string& line)
{
    json j = json::parse(line);
    LedgerEntry e;
    e.index = j.at("index");
    e.ts = j.at("ts");
    e.type = j.at("type");
    e.body = j.at("body");
    e.prevHash = j.at("prev_hash");
    e.hash = j.at("hash");
    return e;
}

Ledger::Ledger(std::filesystem::path file, const Ed25519Key* key, std::string origin, Clock clock)
    : file_(std::move(file)), key_(key), origin_(std::move(origin)), clock_(std::move(clock)), head_(kZeroHash)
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
    // Verify the whole chain line by line, keeping only the summary (length, head, frontier, marks): memory does not grow with the file.
    std::ifstream in(file_);
    std::string line;
    uint64_t pos = 0;
    while (std::getline(in, line))
    {
        const uint64_t len = line.size() + 1;
        if (line.empty())
        {
            pos += len;
            continue;
        }
        LedgerEntry e = parseEntry(line);
        if (e.index != size_ || e.prevHash != head_ || computeEntryHash(e) != e.hash)
        {
            throw std::runtime_error("ledger file is not an intact chain at index " + std::to_string(e.index));
        }
        if (size_ % kMarkEvery == 0)
        {
            marks_.push_back(pos);
        }
        frontier_.push(fromHex(e.hash));
        head_ = e.hash;
        ++size_;
        pos += len;
    }
    fileEnd_ = pos;
}

void Ledger::write(const LedgerEntry& e)
{
    const std::string line = canonicalJson(e.toJson()) + "\n";
    std::ofstream out(file_, std::ios::app);
    out << line;
    out.flush();
    out.close();
    // Best effort durability: reopen and fsync.
    int fd = ::open(file_.c_str(), 0);
    if (fd >= 0)
    {
        ::fsync(fd);
        ::close(fd);
    }
    fileEnd_ += line.size();
}

LedgerEntry Ledger::append(const std::string& type, const json& body)
{
    LedgerEntry e;
    e.index = size_;
    e.ts = clock_();
    e.type = type;
    e.body = body;
    e.prevHash = head_;
    e.hash = computeEntryHash(e);
    if (size_ % kMarkEvery == 0)
    {
        marks_.push_back(fileEnd_);
    }
    write(e);
    frontier_.push(fromHex(e.hash));
    head_ = e.hash;
    ++size_;
    return e;
}

void Ledger::readRange(size_t from, size_t to, const std::function<void(const LedgerEntry&)>& visit) const
{
    if (from > to || to > size_)
    {
        throw std::out_of_range("ledger read: range is outside the ledger");
    }
    if (from == to)
    {
        return;
    }
    // Start at the nearest mark at or before `from`; the chain is checked from there on.
    size_t idx = (from / kMarkEvery) * kMarkEvery;
    std::ifstream in(file_);
    in.seekg(static_cast<std::streamoff>(marks_.at(from / kMarkEvery)));
    std::string line;
    std::string prev = idx == 0 ? kZeroHash : std::string();
    while (idx < to && std::getline(in, line))
    {
        if (line.empty())
        {
            continue;
        }
        LedgerEntry e;
        try
        {
            e = parseEntry(line);
        }
        catch (const std::exception& ex)
        {
            throw std::runtime_error(std::string("ledger file changed since it was verified (entry ") + std::to_string(idx) + " unreadable: " + ex.what() + ")");
        }
        if (e.index != idx || (!prev.empty() && e.prevHash != prev) || computeEntryHash(e) != e.hash || (idx + 1 == size_ && e.hash != head_))
        {
            throw std::runtime_error("ledger file changed since it was verified (entry " + std::to_string(idx) + " does not match)");
        }
        prev = e.hash;
        if (idx >= from)
        {
            visit(e);
        }
        ++idx;
    }
    if (idx < to)
    {
        throw std::runtime_error("ledger file is shorter than what was verified (stops at entry " + std::to_string(idx) + ")");
    }
}

std::vector<LedgerEntry> Ledger::read(size_t from, size_t to) const
{
    std::vector<LedgerEntry> out;
    readRange(from, to, [&](const LedgerEntry& e) { out.push_back(e); });
    return out;
}

void Ledger::forEach(const std::function<void(const LedgerEntry&)>& visit) const
{
    readRange(0, size_, visit);
}

Bytes Ledger::root(size_t n) const
{
    if (n > size_)
    {
        throw std::out_of_range("root(n): n larger than ledger");
    }
    if (n == size_)
    {
        return frontier_.root();
    }
    MerkleFrontier f;
    readRange(0, n, [&](const LedgerEntry& e) { f.push(fromHex(e.hash)); });
    return f.root();
}

std::string Ledger::noteText(size_t n) const
{
    return origin_ + "\n" + std::to_string(n) + "\n" + base64(root(n)) + "\n";
}

std::string Ledger::signedNoteFor(size_t n) const
{
    if (!key_) throw std::runtime_error("no signing key configured");
    if (n > size_) throw std::out_of_range("the ledger has fewer entries than asked for");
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
    size_t n = size_;
    std::string text = noteText(n);
    std::string note = signNote(text, origin_, *key_);
    append("checkpoint", json{{"size", n}, {"root", toHex(root(n))}, {"note", note}});
    std::ofstream(file_.string() + ".checkpoint") << note;
    return note;
}

} // namespace sentinel
