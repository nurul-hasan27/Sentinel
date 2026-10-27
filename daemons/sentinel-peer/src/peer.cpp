#include "peer.hpp"

#include <fstream>
#include <stdexcept>

#include "ledger.hpp"

namespace sentinel
{

using nlohmann::json;

const char* roleName(Role r) { return r == Role::Active ? "active" : "passive"; }

Role parseRole(const std::string& s)
{
    if (s == "active") return Role::Active;
    if (s == "passive") return Role::Passive;
    throw std::invalid_argument("role must be active or passive, got '" + s + "'");
}

json Heartbeat::toJson() const { return json{{"id", id}, {"role", roleName(role)}, {"epoch", epoch}, {"ledger_size", ledgerSize}}; }

Heartbeat Heartbeat::fromJson(const json& j)
{
    Heartbeat h;
    h.id = j.at("id").get<std::string>();
    h.role = parseRole(j.at("role").get<std::string>());
    h.epoch = j.at("epoch").get<uint64_t>();
    h.ledgerSize = j.at("ledger_size").get<uint64_t>();
    return h;
}

PeerMachine::PeerMachine(std::string id, Role initial, uint64_t epoch, PeerTimes t, int64_t nowMs)
    : id_(std::move(id)), role_(initial), epoch_(epoch), t_(t), startedAt_(nowMs)
{
}

PeerOutput PeerMachine::onHeartbeat(int64_t nowMs, const Heartbeat& peer)
{
    PeerOutput out;
    lastHeard_ = nowMs;
    partnerId_ = peer.id;
    partnerKnownPassive_ = peer.role == Role::Passive;
    if (peer.role == Role::Active) lastActiveSeen_ = nowMs;
    if (role_ == Role::Active && peer.role == Role::Active)
    {
        // Split brain: two Actives. The one with the higher epoch (the one that took over) wins; equal epochs: the smaller id keeps the role.
        bool iLose = peer.epoch > epoch_ || (peer.epoch == epoch_ && peer.id < id_);
        if (iLose)
        {
            role_ = Role::Passive;
            epoch_ = peer.epoch;
            out.demoted = true;
        }
    }
    else if (role_ == Role::Passive && peer.role == Role::Active)
    {
        epoch_ = std::max(epoch_, peer.epoch);
        imminent_ = false; // the Active is back (or was only slow): no takeover
    }
    return out;
}

bool PeerMachine::forceTakeover()
{
    if (role_ == Role::Active) return false;
    role_ = Role::Active;
    epoch_ += 1;
    imminent_ = false;
    return true;
}

PeerOutput PeerMachine::tick(int64_t nowMs)
{
    PeerOutput out;
    if (role_ != Role::Passive) return out;
    // "No Active": the partner has not said Active for missedMs. Before the first contact the Passive waits startupWaitMs.
    int64_t reference = lastActiveSeen_ >= 0 ? lastActiveSeen_ : startedAt_;
    int64_t silence = nowMs - reference;
    int64_t limit = lastActiveSeen_ >= 0 ? t_.missedMs : t_.startupWaitMs;
    // A reachable partner that is itself Passive: only the smaller id may step up, so two Passives do not both take over.
    bool mayStep = !(lastHeard_ >= 0 && partnerKnownPassive_ && nowMs - lastHeard_ < t_.missedMs && partnerId_ < id_);
    if (silence < limit || !mayStep)
    {
        imminent_ = false;
        return out;
    }
    if (!imminent_)
    {
        imminent_ = true;
        imminentSince_ = nowMs;
    }
    if (nowMs - imminentSince_ >= t_.imminentMs)
    {
        role_ = Role::Active;
        epoch_ += 1;
        imminent_ = false;
        out.tookOver = true;
    }
    return out;
}

PeerLedgerCopy::PeerLedgerCopy(std::filesystem::path file) : file_(std::move(file))
{
    std::ifstream in(file_);
    if (!in) return;
    try
    {
        std::string line;
        json arr = json::array();
        while (std::getline(in, line))
            if (!line.empty()) arr.push_back(json::parse(line));
        entries_ = check(arr); // the whole file must be an intact chain from index 0
    }
    catch (const std::exception&)
    {
        in.close();
        entries_.clear();
        std::error_code ec;
        std::filesystem::rename(file_, file_.string() + ".bad", ec); // keep the broken copy for a look, start again from empty
    }
}

std::vector<json> PeerLedgerCopy::check(const json& entries) const
{
    if (!entries.is_array()) throw std::runtime_error("entries must be an array");
    std::vector<json> taken;
    std::string prev = headHash();
    uint64_t next = entries_.size();
    for (const auto& j : entries)
    {
        LedgerEntry e;
        try
        {
            e.index = j.at("index");
            e.ts = j.at("ts");
            e.type = j.at("type");
            e.body = j.at("body");
            e.prevHash = j.at("prev_hash");
            e.hash = j.at("hash");
        }
        catch (const std::exception& ex)
        {
            throw std::runtime_error(std::string("malformed ledger line: ") + ex.what());
        }
        if (e.index != next) throw std::runtime_error("gap or repeat at index " + std::to_string(e.index) + " (expected " + std::to_string(next) + ")");
        if (e.prevHash != prev) throw std::runtime_error("chain broken at index " + std::to_string(e.index));
        if (computeEntryHash(e) != e.hash) throw std::runtime_error("hash mismatch at index " + std::to_string(e.index));
        prev = e.hash;
        ++next;
        taken.push_back(j);
    }
    return taken;
}

size_t PeerLedgerCopy::append(const json& entries)
{
    std::vector<json> taken = check(entries);
    if (!file_.empty() && !taken.empty())
    {
        std::ofstream out(file_, std::ios::app);
        for (const auto& j : taken) out << canonicalJson(j) << "\n";
        out.flush();
        if (!out) throw std::runtime_error("cannot write the ledger copy " + file_.string());
    }
    size_t n = taken.size();
    for (auto& j : taken) entries_.push_back(std::move(j));
    return n;
}

std::vector<OpenHold> PeerLedgerCopy::openHolds() const
{
    std::vector<OpenHold> open;
    for (const auto& e : entries_)
    {
        const std::string type = e.value("type", "");
        const json& body = e.at("body");
        if (type == "hold_set" || type == "hold_inherited")
        {
            std::string name = body.value("hold", "");
            bool known = false;
            for (auto& h : open)
                if (h.hold == name) known = true;
            if (!known) open.push_back(OpenHold{name, body.value("text", ""), e.value("index", static_cast<uint64_t>(0))});
        }
        else if (type == "hold_released")
        {
            std::string name = body.value("hold", "");
            for (size_t i = 0; i < open.size(); ++i)
                if (open[i].hold == name)
                {
                    open.erase(open.begin() + i);
                    break;
                }
        }
    }
    return open;
}

json readLedgerLines(const std::filesystem::path& file, size_t from, size_t max)
{
    json arr = json::array();
    size_t total = 0;
    std::ifstream in(file);
    std::string line;
    while (std::getline(in, line))
    {
        if (line.empty()) continue;
        if (total >= from && arr.size() < max)
        {
            try
            {
                arr.push_back(json::parse(line));
            }
            catch (const std::exception&)
            {
                break; // a half-written last line: serve what is complete
            }
        }
        ++total;
    }
    return json{{"entries", arr}, {"size", total}};
}

} // namespace sentinel
