// main.cpp — the Sentinel Coordinator daemon (BMC only; built with -Ddaemon=enabled).
// Plain English: starts the decision-maker on the BMC's message bus. It watches for new CPER log entries, lets the
// Coordinator judge each one, and answers "may I do this?" questions from other services. Everything it does is
// recorded in the evidence ledger. Not run on the Mac: its logic is unit-tested there; this file is the thin glue.
#include <boost/asio/io_context.hpp>
#include <boost/asio/steady_timer.hpp>
#include <sdbusplus/asio/connection.hpp>
#include <sdbusplus/asio/object_server.hpp>
#include <sdbusplus/bus/match.hpp>

#include <systemd/sd-journal.h>
#include <unistd.h>

#include <array>
#include <cmath>
#include <functional>
#include <map>
#include <memory>
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <random>
#include <set>
#include <sstream>
#include <chrono>
#include <ctime>
#include <iostream>
#include <string>
#include <variant>

#include "actuators.hpp"
#include "blindwindow.hpp"
#include "coordinator.hpp"
#include "cper_summary.hpp"
#include "keystore.hpp"
#include "refvals.hpp"
#include "witness.hpp"

using namespace sentinel;
using nlohmann::json;

namespace
{
std::string nowIso()
{
    char buf[32];
    std::time_t t = std::time(nullptr);
    std::strftime(buf, sizeof buf, "%Y-%m-%dT%H:%M:%SZ", std::gmtime(&t));
    return buf;
}

using Variant = std::variant<bool, uint8_t, int32_t, uint32_t, int64_t, uint64_t, double, std::string, std::vector<uint8_t>, std::vector<std::string>,
                             std::map<std::string, std::string>, sdbusplus::object_path>;
using Props = std::map<std::string, Variant>;
using Interfaces = std::map<std::string, Props>;

constexpr const char* kProcessed = "xyz.openbmc_project.Logging.Extension.CPER.Processed";
constexpr const char* kRawIface = "xyz.openbmc_project.Logging.CPER.Raw";
constexpr const char* kLogging = "xyz.openbmc_project.Logging";
constexpr const char* kService = "xyz.openbmc_project.Sentinel.Coordinator";
constexpr const char* kPath = "/xyz/openbmc_project/sentinel/coordinator";
constexpr const char* kIface = "xyz.openbmc_project.Sentinel.Coordinator1";
constexpr const char* kIdent = "xyz.openbmc_project.Attestation.IdentityAuthentication";
constexpr const char* kMeasSet = "xyz.openbmc_project.Attestation.MeasurementSet";
constexpr const char* kCiRoot = "/xyz/openbmc_project/component_integrity";
constexpr const char* kChassisService = "xyz.openbmc_project.State.Chassis0";
constexpr const char* kChassisPath = "/xyz/openbmc_project/state/chassis0";
constexpr const char* kChassisIface = "xyz.openbmc_project.State.Chassis";
constexpr const char* kPowerOff = "xyz.openbmc_project.State.Chassis.Transition.Off";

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
        if (p == std::string::npos) throw std::invalid_argument("not base64");
        buf = (buf << 6) | static_cast<unsigned>(p);
        bits += 6;
        if (bits >= 8) { bits -= 8; out.push_back(static_cast<uint8_t>((buf >> bits) & 0xFF)); }
    }
    return out;
}

std::string randomNonceHex()   // 32 random bytes, fresh for every request, so a recorded answer cannot be replayed
{
    std::random_device rd;
    Bytes b(32);
    for (auto& x : b) x = static_cast<uint8_t>(rd());
    return toHex(b);
}

// Asks the real chassis state manager to power off. This is a REQUEST: on the evb image there is no host, so we only claim
// that the request was accepted by the state manager, not any effect on hardware. A separate bus connection is used so the
// blocking call cannot re-enter the daemon's own message handling.
ActuationResult requestPowerOff()
{
    try
    {
        auto bus = sdbusplus::bus::new_default();
        auto m = bus.new_method_call(kChassisService, kChassisPath, "org.freedesktop.DBus.Properties", "Set");
        m.append(kChassisIface, "RequestedPowerTransition", std::variant<std::string>(kPowerOff));
        bus.call(m, 5'000'000);
        return {true, std::string("chassis power-off requested from the state manager (") + kChassisService + "); effect on the emulated host not claimed"};
    }
    catch (const std::exception& e)
    {
        // The evb image has no host power units. The state manager receives and logs the request ("Change to Chassis Requested
        // Power State: Off"), then fails because systemd has no phosphor-wait-power-off unit. That is "request delivered, nothing
        // to execute it on this board": recorded as such, with the raw error, never as a power-off having happened.
        std::string w = e.what();
        if (w.find("NoSuchUnit") != std::string::npos && w.find("phosphor-wait-power-off") != std::string::npos)
        {
            return {true, "power-off REQUEST delivered to the state manager; this emulated board has no power-off unit, so nothing was switched (raw: " + w + ")"};
        }
        return {false, std::string("power-off request failed: ") + w};
    }
}

// Writes a journal entry that carries a registered Redfish message id (ResourceEvent.1.3.ResourceStatusChanged*), so rsyslog
// copies it to /var/log/redfish and bmcweb pushes it to EventService subscribers (SSE). `resource` must not contain commas.
void emitRedfishEvent(const std::string& severity, std::string resource, const std::string& text)
{
    for (auto& c : resource)
        if (c == ',' || c == '\n') c = ';';
    std::string id = "ResourceEvent.1.3.ResourceStatusChanged" + severity;
    std::string args = resource + "," + severity;
    sd_journal_send("MESSAGE=%s", text.c_str(), "PRIORITY=%i", severity == "Critical" ? 2 : (severity == "Warning" ? 4 : 6), "SYSLOG_IDENTIFIER=sentinel-coordinator",
                    "REDFISH_MESSAGE_ID=%s", id.c_str(), "REDFISH_MESSAGE_ARGS=%s", args.c_str(), NULL);
}

// Same, for a message id other than ResourceStatusChanged* (e.g. Environmental.1.1.PumpFailed with the pump name as its one argument).
void emitRedfishEvent2(const std::string& id, const std::string& severity, std::string arg, const std::string& text)
{
    for (auto& c : arg)
        if (c == ',' || c == '\n') c = ';';
    sd_journal_send("MESSAGE=%s", text.c_str(), "PRIORITY=%i", severity == "Critical" ? 2 : 4, "SYSLOG_IDENTIFIER=sentinel-coordinator",
                    "REDFISH_MESSAGE_ID=%s", id.c_str(), "REDFISH_MESSAGE_ARGS=%s", arg.c_str(), NULL);
}

std::string eventSeverity(const std::string& recommendation)
{
    if (recommendation == "drain" || recommendation == "isolate-and-power-off") return "Critical";
    if (recommendation == "watch" || recommendation == "inspect" || recommendation == "reduce-load") return "Warning";
    return "OK";
}

std::string lastToken(const std::string& s) { return s.substr(s.find_last_of('.') + 1); }
} // namespace

int main(int argc, char** argv)
{
    std::string rulesPath = "/etc/sentinel/rules.json", ledgerPath = "/var/lib/sentinel/ledger.jsonl", keyPath = "/var/lib/sentinel/ledger.key";
    bool debugSubmit = false;
    for (int i = 1; i < argc; ++i)
    {
        std::string a = argv[i];
        if (a == "--rules" && i + 1 < argc) rulesPath = argv[++i];
        else if (a == "--ledger" && i + 1 < argc) ledgerPath = argv[++i];
        else if (a == "--key" && i + 1 < argc) keyPath = argv[++i];
        else if (a == "--debug-submit") debugSubmit = true; // test/demo only: lets a developer inject an event
        else
        {
            std::cerr << "unknown argument " << a << "\n";
            return 2;
        }
    }
    try
    {
        // P09: the key may be sealed in a TPM. If it cannot be opened the Coordinator runs WITHOUT a key (the leak response and the chained ledger keep
        // working; no permit, checkpoint or hold release is possible), records why, and keeps a hold open. It never makes a new key by itself.
        const KeyStoreConfig keyCfg = KeyStoreConfig::load("/etc/sentinel/keystore.conf");
        ShellKeyHelper keyHelper(keyCfg.helper);
        std::error_code fsec;
        const bool ledgerHasEntries = std::filesystem::exists(ledgerPath, fsec) && std::filesystem::file_size(ledgerPath, fsec) > 0;
        KeyOutcome keyOutcome = obtainLedgerKey(keyCfg, keyPath, ledgerHasEntries, keyHelper);
        const Ed25519Key* keyPtr = keyOutcome.key ? &*keyOutcome.key : nullptr;
        Ledger ledger(ledgerPath, keyPtr, "sentinel-ledger", nowIso);
        if (!keyPtr)
        {
            ledger.append("ledger_key_unavailable", {{"mode", keyCfg.mode}, {"reason", keyOutcome.problem}});
            bool open = false;
            ledger.forEach([&](const LedgerEntry& e)
            {
                if ((e.type == "hold_set" || e.type == "hold_inherited") && e.body.value("hold", "") == "ledger-key-unavailable") open = true;
                else if (e.type == "hold_released" && e.body.value("hold", "") == "ledger-key-unavailable") open = false;
            });
            if (!open)
                ledger.append("hold_set", {{"hold", "ledger-key-unavailable"}, {"text", "the ledger signing key cannot be opened (" + keyOutcome.problem + "): no update, permit or hold release until a person has looked"}, {"rule", "key-unavailable"}, {"about", ledger.size() - 1}});
        }
        else if (!keyOutcome.problem.empty())
            ledger.append("ledger_key_warning", {{"source", keyOutcome.source}, {"reason", keyOutcome.problem}});
        Coordinator coord(RuleSet::load(rulesPath), ledger, [] { return static_cast<int64_t>(std::time(nullptr)); });
        const std::string facilityPath = "/etc/sentinel/facility.json";
        FacilityConfig facility = FacilityConfig::load(facilityPath);
        coord.setActuator([facility](const std::string& step, const json&) -> ActuationResult {
            if (step == "close_valve") return closeValve(facility);
            if (step == "request_power_off") return requestPowerOff();
            if (step == "set_power_cap" || step == "release_power_cap")
            {
                if (step == "release_power_cap") return setPowerCap(facility, 0);
                std::string err;
                auto now = readPower(facility, err);
                if (!err.empty()) return {false, "cannot read the power model to size the cap: " + err};
                return setPowerCap(facility, std::floor(now.budgetW * facility.powerCapPct / 100.0));
            }
            return {false, "unknown step " + step};
        });
        // The public half is not secret: keep it beside the ledger so a Coordinator without a key (TPM cleared) can still tell a checker which key signed the ledger.
        const std::string pubPath = std::filesystem::path(ledgerPath).parent_path().string() + "/ledger.pub";
        if (keyPtr)
        {
            std::ofstream pf(pubPath, std::ios::trunc);
            pf << toHex(keyPtr->publicKey()) << "\n";
        }
        ledger.append("daemon_started", {{"rules", rulesPath}, {"entries_on_start", ledger.size()}, {"key", keyPtr ? toHex(keyPtr->publicKey()) : std::string("unavailable")}, {"key_source", keyOutcome.source}});

        boost::asio::io_context io;
        auto conn = std::make_shared<sdbusplus::asio::connection>(io);
        conn->request_name(kService);
        auto server = sdbusplus::asio::object_server(conn);
        std::set<std::string> attested; // "<path>|<status>" already handled (ForgetAttestation clears a device's entries so it can be attested again)
        if (keyPtr) coord.setPermitSigner([keyPtr](const Bytes& m) { return keyPtr->sign(m); });
        auto iface = server.add_interface(kPath, kIface);

        iface->register_method("Decide", [&](const std::string& action, const std::string& context) {
            json ctx = json::object();
            try { ctx = json::parse(context); } catch (...) { ctx = {{"raw", context}}; }
            auto d = coord.decide(action, ctx);
            return std::make_tuple(d.verdict, d.ruleId, d.text, d.ledgerIndex);
        });
        // Facility reports (leak detector handler units, pump monitor): kind leak|pump, name, level warning|critical|normal,
        // state asserted|deasserted. Runs the graded response (see rules.json) and returns what was concluded.
        iface->register_method("ReportFacility", [&](const std::string& kind, const std::string& name, const std::string& level, const std::string& state) {
            json in = {{"kind", kind}, {"name", name}, {"level", level}, {"state", state}};
            try
            {
                // The leak detector's own phosphor event has no Redfish message id in the journal on this image, so the
                // registered Environmental event is announced here, first (before the slower valve and power steps).
                if (kind == "leak")
                {
                    const char* key = state == "deasserted" ? "LeakDetectedNormal" : (level == "critical" ? "LeakDetectedCritical" : "LeakDetectedWarning");
                    const char* sev = state == "deasserted" ? "OK" : (level == "critical" ? "Critical" : "Warning");
                    emitRedfishEvent2(std::string("Environmental.1.1.") + key, sev, name, "Leak detector " + name + " reports " + key);
                }
                auto r = coord.onFacility(in);
                emitRedfishEvent(eventSeverity(r.recommendation), "Sentinel facility response " + r.ruleId + " (" + name + ")", r.text);
                return std::make_tuple(r.recommendation, r.ruleId, r.text, r.holdName, r.ledgerVerdict, static_cast<int32_t>(r.grade));
            }
            catch (const std::exception& e)
            {
                ledger.append("facility_rejected", {{"reason", e.what()}, {"report", in}});
                return std::make_tuple(std::string("rejected"), std::string("none"), std::string(e.what()), std::string(), uint64_t(0), int32_t(0));
            }
        });
        // P08: a peer BMC took over: InheritHolds(meta-json, holds-json) -> number of holds opened here. Root only (system bus policy).
        iface->register_method("InheritHolds", [&](const std::string& metaJson, const std::string& holdsJson) {
            try
            {
                return static_cast<uint64_t>(coord.inheritHolds(json::parse(holdsJson), json::parse(metaJson)));
            }
            catch (const std::exception& e)
            {
                ledger.append("peer_takeover_rejected", {{"reason", e.what()}});
                return uint64_t(0);
            }
        });
        iface->register_method("Holds", [&] {
            std::vector<std::string> names;
            for (auto& h : coord.holds()) names.push_back(h.name);
            return names;
        });
        // P07a: ReleaseHold(hold, approvals-json) -> (released, reason, detail, ledger index). Needs signed approvals from different people in the roles the signed
        // roster requires; a typed-in name releases nothing (the old Release(hold, who) method is gone).
        iface->register_method("ReleaseHold", [&](const std::string& hold, const std::string& approvalsJson) {
            try
            {
                auto r = coord.releaseHold(hold, json::parse(approvalsJson));
                return std::make_tuple(r.released, r.reason, r.detail, r.ledgerIndex);
            }
            catch (const std::exception& e)
            {
                return std::make_tuple(false, std::string("bad-form"), std::string(e.what()), uint64_t(0));
            }
        });
        // P09: ApproveHoldRelease(hold, user, role) -> (released, reason, detail, ledger index, users). Called by bmcweb for a logged-in Redfish user; the caller's
        // systemd unit is looked up from its process id (the cgroup file), so a root shell on the BMC is refused even though it is root too.
        iface->register_method("ApproveHoldRelease", [&](sdbusplus::message_t& m, const std::string& hold, const std::string& user, const std::string& role) {
            std::string unit;
            try
            {
                auto q = conn->new_method_call("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "GetConnectionUnixProcessID");
                q.append(std::string(m.get_sender() ? m.get_sender() : ""));
                auto reply = conn->call(q);
                uint32_t pid = 0;
                reply.read(pid);
                std::ifstream cg("/proc/" + std::to_string(pid) + "/cgroup");
                std::stringstream ss;
                ss << cg.rdbuf();
                unit = unitFromCgroup(ss.str());
            }
            catch (const std::exception&) {}
            auto r = coord.approveHoldRelease(hold, user, role, unit);
            return std::make_tuple(r.released, r.reason, r.detail, r.ledgerIndex, r.users);
        });
        // P07: update lifecycle. Record(type, json): the update units and the health window report what happened (whitelisted types only).
        iface->register_method("Record", [&](const std::string& type, const std::string& bodyJson) {
            try
            {
                json body = json::parse(bodyJson);
                return coord.onUpdateRecord(type, body);
            }
            catch (const std::exception& e)
            {
                ledger.append("update_record_rejected", {{"type", type}, {"reason", e.what()}});
                return uint64_t(0);
            }
        });
        // LastAttestation(device) -> (verdict, measurements, matched firmware version, ledger index of the verdict, epoch seconds); verdict "none" if never attested.
        iface->register_method("LastAttestation", [&](const std::string& device) {
            auto a = coord.lastAttestation(device);
            if (!a) return std::make_tuple(std::string("none"), std::string(), std::string(), uint64_t(0), int64_t(0));
            return std::make_tuple(a->verdict, a->measurements, a->firmwareVersion, a->ledgerVerdict, a->at);
        });
        // ForgetAttestation(device): the device restarted with other firmware; the next status change of its identity object is attested again.
        iface->register_method("ForgetAttestation", [&](const std::string& device) {
            size_t n = 0;
            for (auto it = attested.begin(); it != attested.end();)
            {
                auto bar = it->find('|');
                std::string path = it->substr(0, bar);
                if (path.substr(path.find_last_of('/') + 1) == device) { it = attested.erase(it); ++n; } else ++it;
            }
            return static_cast<uint32_t>(n);
        });
        // P07a: CheckRelease(json) -> (allowed, reason, detail, ledger index): is this package on the signed release list? Fail closed.
        iface->register_method("CheckRelease", [&](const std::string& inJson) {
            try
            {
                auto r = coord.checkRelease(json::parse(inJson));
                return std::make_tuple(r.allowed, r.reason, r.detail, r.ledgerIndex);
            }
            catch (const std::exception& e)
            {
                return std::make_tuple(false, std::string("bad-request"), std::string(e.what()), uint64_t(0));
            }
        });
        // P07a: IssuePermit(action, json) -> (verdict, rule, token hex, ledger index). The decision comes first; only "allow" returns a signed single-use permit
        // that the device needs before it will start a stored firmware image (emulated device, design demonstration).
        iface->register_method("IssuePermit", [&](const std::string& action, const std::string& context) {
            try
            {
                json ctx = json::object();
                try { ctx = json::parse(context); } catch (...) { ctx = {{"raw", context}}; }
                auto r = coord.issuePermit(action, ctx);
                return std::make_tuple(r.verdict, r.ruleId, r.tokenHex, r.ledgerIndex);
            }
            catch (const std::exception& e)
            {
                return std::make_tuple(std::string("error"), std::string("none"), std::string(), uint64_t(0));
            }
        });
        iface->register_method("Checkpoint", [&] { return ledger.checkpoint(); });
        // P07a H1: PrepareBlindWindow(reason) -> (verdict, rule, text, cursor, rack armed, detail, ledger index). Asks bmc.restart first; only on "allow" does it arm the
        // rack (safe fan duty + host watchdog) and store the cooling-unit event cursor. The update unit restarts the BMC only after an "allow" and a confirmed arming.
        const BlindWindowConfig blindCfg = BlindWindowConfig::load("/etc/sentinel/blind-window.conf");
        iface->register_method("PrepareBlindWindow", [&, blindCfg](const std::string& reason) {
            auto r = prepareBlindWindow(coord, ledger, blindCfg, facility, reason);
            return std::make_tuple(r.verdict, r.ruleId, r.text, r.cursor, r.thermalArmed && r.cursorSaved, r.detail, r.ledgerIndex);
        });
        iface->register_method("PublicKey", [&] {
            if (keyPtr) return toHex(keyPtr->publicKey());
            std::ifstream pf(pubPath);        // no key right now: report the key the ledger was signed with (public data), KeySource still says none
            std::string hex;
            pf >> hex;
            return hex;
        });
        iface->register_method("KeySource", [&] { return keyOutcome.source; });
        iface->register_method("LedgerPath", [&] { return ledgerPath; });
        if (debugSubmit)
        {
            iface->register_method("ReportAttestation", [&](const std::string& inJson) {
                auto r = coord.onAttestation(json::parse(inJson));
                return std::make_tuple(r.verdict, r.ruleId, r.text, r.holdName, r.ledgerVerdict);
            });
            iface->register_method("SubmitEvent", [&](const std::string& eventJson) {
                auto r = coord.onCperEvent(json::parse(eventJson));
                return std::make_tuple(r.recommendation, r.ruleId, r.text, r.holdName, r.ledgerVerdict);
            });
        }
        iface->initialize();

        // Trust material provisioned on the BMC: the key that signs reference values, and the reference values themselves.
        {
            const std::string trustDir = "/etc/sentinel/trust";
            std::ifstream pubf(trustDir + "/provisioning.pub");
            std::string pubHex;
            if (pubf >> pubHex)
            {
                try
                {
                    auto rv = loadRefValues(trustDir + "/refvals.json", fromHex(pubHex));
                    ledger.append("refvals_loaded", {{"sha256", rv.bundleSha256}, {"source", rv.source}, {"device_class", rv.deviceClass}, {"count", rv.value.size()}});
                    coord.setRefValues(std::move(rv));
                }
                catch (const std::exception& e)
                {
                    ledger.append("refvals_rejected", {{"reason", e.what()}});   // fail closed: no reference values => nothing is trusted
                }
            }
            else
            {
                ledger.append("refvals_rejected", {{"reason", "no provisioning key at " + trustDir + "/provisioning.pub"}});
            }
            // P07a: the release signer's public key and the signed list of installable packages (read again at every CheckRelease)
            {
                std::ifstream rp(trustDir + "/release.pub");
                std::string releaseHex;
                if (rp >> releaseHex) coord.setReleasePolicy(trustDir + "/release.json", releaseHex);
                else ledger.append("release_policy_missing", {{"reason", "no release key at " + trustDir + "/release.pub: every package will be refused"}});
            }
            // P07a: who may release a hold: the roster is signed by the provisioning key and is read again at every ReleaseHold
            if (!keyPtr) ledger.append("approval_policy_missing", {{"reason", "the ledger key is unavailable: no hold can be released by a person"}});
            else if (!pubHex.empty()) coord.setApprovalPolicy(trustDir + "/approvers.json", pubHex, toHex(keyPtr->publicKey()));
            else ledger.append("approval_policy_missing", {{"reason", "no provisioning key: no hold can be released by a person"}});
            // P07: known-good values for other firmware versions, each signed by the same provisioning key (refvals.d/<version>.json)
            if (!pubHex.empty())
            {
                std::error_code ec;
                std::vector<std::string> files;
                for (const auto& f : std::filesystem::directory_iterator(trustDir + "/refvals.d", ec))
                    if (f.path().extension() == ".json") files.push_back(f.path().string());
                std::sort(files.begin(), files.end());
                for (const auto& f : files)
                {
                    try
                    {
                        auto rv = loadRefValues(f, fromHex(pubHex));
                        ledger.append("refvals_loaded", {{"sha256", rv.bundleSha256}, {"source", rv.source}, {"device_class", rv.deviceClass}, {"count", rv.value.size()}, {"firmware_version", rv.firmwareVersion}});
                        coord.addRefValues(std::move(rv));
                    }
                    catch (const std::exception& e) { ledger.append("refvals_rejected", {{"reason", e.what()}, {"file", f}}); }
                }
            }
        }

        // Attestation: the SPDM daemon publishes one ComponentIntegrity object per device with IdentityAuthentication.
        // When its ResponderVerificationStatus turns to Success or Failed we (for Success) fetch the measurements with a fresh
        // nonce, then let the Coordinator compare them with the reference values and apply the attestation rules.
        auto handleStatus = [&, conn](const std::string& service, const std::string& path, const std::string& status) {
            if (status != "Success" && status != "Failed") return;
            if (!attested.insert(path + "|" + status).second) return;
            std::string device = path.substr(path.find_last_of('/') + 1);
            auto finish = [&, device, path, status](const std::string& measurementsHex, const std::string& note) {
                try
                {
                    json in = {{"device", device}, {"endpoint", path}, {"identity", status == "Success" ? "success" : "failed"}};
                    if (!measurementsHex.empty()) in["measurements_hex"] = measurementsHex;
                    if (!note.empty()) in["measurements_note"] = note;
                    coord.onAttestation(in);
                }
                catch (const std::exception& e)
                {
                    ledger.append("attestation_rejected", {{"device", device}, {"reason", e.what()}});
                }
            };
            if (status == "Failed")
            {
                finish("", "identity failed: measurements not requested");
                return;
            }
            // Raw call and manual reply parsing, so a failure says exactly why (error name or signature) instead of just EINVAL.
            auto call = conn->new_method_call(service.c_str(), path.c_str(), kMeasSet, "SPDMGetSignedMeasurements");
            call.append(std::vector<size_t>{255}, randomNonceHex(), size_t{0}); // D-Bus "size" is size_t: u on 32-bit ARM
            conn->async_send(
                call,
                [&, finish](boost::system::error_code ec, sdbusplus::message_t& reply) {
                    if (ec)
                    {
                        finish("", "SPDMGetSignedMeasurements failed: " + ec.message());
                        return;
                    }
                    try
                    {
                        if (reply.is_method_error())
                        {
                            const sd_bus_error* err = reply.get_error();
                            finish("", std::string("SPDMGetSignedMeasurements returned ") + (err && err->name ? err->name : "an error") + ": " +
                                           (err && err->message ? err->message : ""));
                            return;
                        }
                        sdbusplus::object_path cert;
                        std::string hashAlg, pubKey, signedMeas, signAlg, version;
                        std::vector<uint8_t> opaque;
                        reply.read(cert, hashAlg, pubKey, signedMeas, signAlg, version, opaque);
                        finish(toHex(fromB64(signedMeas)), "");
                    }
                    catch (const std::exception& e)
                    {
                        finish("", std::string("measurements could not be read (reply signature ") + (reply.get_signature() ? reply.get_signature() : "?") + "): " + e.what());
                    }
                },
                30'000'000);
        };
        auto attMatch = std::make_unique<sdbusplus::bus::match_t>(
            static_cast<sdbusplus::bus_t&>(*conn),
            std::string("type='signal',interface='org.freedesktop.DBus.Properties',member='PropertiesChanged',path_namespace='") + kCiRoot + "',arg0='" + kIdent + "'",
            [&, conn](sdbusplus::message_t& m) {
                try
                {
                    std::string iface;
                    Props changed;
                    m.read(iface, changed);
                    auto it = changed.find("ResponderVerificationStatus");
                    if (it != changed.end()) handleStatus(m.get_sender(), m.get_path(), lastToken(std::get<std::string>(it->second)));
                }
                catch (const std::exception& e) { ledger.append("attestation_rejected", {{"reason", e.what()}}); }
            });
        auto attAdded = std::make_unique<sdbusplus::bus::match_t>(
            static_cast<sdbusplus::bus_t&>(*conn), sdbusplus::bus::match::rules::interfacesAdded(kCiRoot),
            [&, conn](sdbusplus::message_t& m) {
                try
                {
                    sdbusplus::object_path path;
                    Interfaces ifs;
                    m.read(path, ifs);
                    auto it = ifs.find(kIdent);
                    if (it == ifs.end()) return;
                    auto p = it->second.find("ResponderVerificationStatus");
                    if (p != it->second.end()) handleStatus(m.get_sender(), path.str, lastToken(std::get<std::string>(p->second)));
                }
                catch (const std::exception& e) { ledger.append("attestation_rejected", {{"reason", e.what()}}); }
            });

        // New CPER log entries: the logging service announces each one with InterfacesAdded. The processed extension carries
        // the processor's own decoding (and our AMD plugin's fields) in its Oem property; the raw bytes are fetched with
        // GetFileHandle so the ledger can record their SHA-256 (the link to the exact bytes the Redfish attachment serves).
        auto judge = [&](json ev) {
            try
            {
                auto r = coord.onCperEvent(ev);
                emitRedfishEvent(eventSeverity(r.recommendation), "Sentinel verdict " + r.ruleId, r.text);
            }
            catch (const std::exception& e)
            {
                ledger.append("cper_rejected", {{"reason", e.what()}, {"log_entry", ev.value("log_entry", "")}});
            }
        };
        auto match = std::make_unique<sdbusplus::bus::match_t>(
            static_cast<sdbusplus::bus_t&>(*conn), sdbusplus::bus::match::rules::interfacesAdded("/xyz/openbmc_project/logging"),
            [&, conn](sdbusplus::message_t& m) {
                try
                {
                    sdbusplus::object_path path;
                    Interfaces ifs;
                    m.read(path, ifs);
                    auto it = ifs.find(kProcessed);
                    if (it == ifs.end()) return;
                    auto o = it->second.find("Oem");
                    if (o == it->second.end()) return;
                    json ev = summariseOem(std::get<std::map<std::string, std::string>>(o->second));
                    std::string id = path.filename();
                    ev["log_entry"] = path.str;
                    ev["redfish_event_uri"] = "/redfish/v1/Systems/system/LogServices/EventLog/Entries/" + id;
                    ev["redfish_raw_uri"] = "/redfish/v1/Systems/system/LogServices/CPERRawLog/Entries/" + id;
                    bool hasRaw = ifs.count(kRawIface) > 0;
                    if (!hasRaw)
                    {
                        ev["raw_note"] = "entry has no raw CPER interface";
                        judge(std::move(ev));
                        return;
                    }
                    conn->async_method_call(
                        [&, ev](boost::system::error_code ec, sdbusplus::message::unix_fd fd) mutable {
                            if (ec)
                            {
                                ev["raw_note"] = "could not fetch raw bytes: " + ec.message();
                            }
                            else
                            {
                                Bytes raw;
                                std::array<uint8_t, 4096> chunk{};
                                ::lseek(fd.fd, 0, SEEK_SET);
                                for (;;)
                                {
                                    ssize_t n = ::read(fd.fd, chunk.data(), chunk.size());
                                    if (n <= 0) break;
                                    raw.insert(raw.end(), chunk.begin(), chunk.begin() + n);
                                    if (raw.size() > (1u << 20)) break; // never hold more than 1 MiB
                                }
                                ev["raw_sha256"] = toHex(sha256(raw));
                                ev["raw_bytes"] = raw.size();
                            }
                            judge(std::move(ev));
                        },
                        kLogging, path.str, kRawIface, "GetFileHandle");
                }
                catch (const std::exception& e)
                {
                    // A malformed or unexpected record must never take the Coordinator down; record the refusal.
                    ledger.append("cper_rejected", {{"reason", e.what()}});
                }
            });

        // P07a: off-box witness. Every few seconds send the new ledger lines and a signed checkpoint to the witness named in /etc/sentinel/witness.conf (re-read
        // every round, so a bench can switch it on at run time). Only changes of state are written to the ledger (it must not grow by itself every few seconds).
        {
            auto wTimer = std::make_shared<boost::asio::steady_timer>(io);
            auto client = std::make_shared<std::unique_ptr<WitnessClient>>();
            auto lastState = std::make_shared<std::string>("none");
            auto wTick = std::make_shared<std::function<void()>>();
            *wTick = [&, wTimer, client, lastState, wTick]() {
                auto cfg = loadWitnessConfig("/etc/sentinel/witness.conf");
                unsigned next = static_cast<unsigned>(cfg.intervalSeconds);
                if (!cfg.hostPort.empty())
                {
                    if (!*client || (*client)->config().hostPort != cfg.hostPort) *client = std::make_unique<WitnessClient>(cfg);
                    auto r = (*client)->tick(ledger);
                    std::string state = r.status == WitnessStatus::Ok ? "ok" : r.status == WitnessStatus::Tamper ? "tamper:" + r.detail : r.status == WitnessStatus::Need ? "ok" : "unreachable";
                    if (state == "unreachable") next = std::max(next, 30u);     // do not spend the safety loop's time on a witness that is not there
                    if (state != *lastState)
                    {
                        if (state == "ok") ledger.append("witness_reachable", {{"witness", cfg.hostPort}, {"witness_size", r.witnessSize}});
                        else if (state == "unreachable") ledger.append("witness_unreachable", {{"witness", cfg.hostPort}, {"reason", r.detail}});
                        else ledger.append("witness_alarm", {{"witness", cfg.hostPort}, {"detail", r.detail}});
                        *lastState = state;
                    }
                }
                wTimer->expires_after(std::chrono::seconds(next));
                wTimer->async_wait([wTick](const boost::system::error_code& ec) { if (!ec) (*wTick)(); });
            };
            wTimer->expires_after(std::chrono::seconds(5));
            wTimer->async_wait([wTick](const boost::system::error_code& ec) { if (!ec) (*wTick)(); });
        }

        // Cooling-unit pump watch: poll the unit's pumps over Redfish; a change in a pump's health is a facility report.
        // First poll only sets the baseline (a pump that is already failed is reported). While the unit cannot be reached we
        // back off to 30 s and record that once; a pump we cannot read is never reported as working.
        {
            auto pumpTimer = std::make_shared<boost::asio::steady_timer>(io);
            auto lastPumps = std::make_shared<std::map<std::string, std::string>>();
            auto baseline = std::make_shared<bool>(false);
            auto unreachable = std::make_shared<bool>(false);
            auto tick = std::make_shared<std::function<void()>>();
            *tick = [&, pumpTimer, lastPumps, baseline, unreachable, tick, facility]() {
                std::string err;
                auto now = readPumps(facility, err);
                unsigned next = 3;
                if (!err.empty())
                {
                    if (!*unreachable) ledger.append("cdu_unreachable", {{"address", facility.cduAddress}, {"reason", err}});
                    *unreachable = true;
                    next = 30;
                }
                else
                {
                    if (*unreachable) ledger.append("cdu_reachable", {{"address", facility.cduAddress}});
                    *unreachable = false;
                    for (const auto& [id, health] : now)
                    {
                        auto it = lastPumps->find(id);
                        bool was = it != lastPumps->end() && it->second == "OK";
                        bool isOk = health == "OK";
                        if ((it == lastPumps->end() && !isOk) || (it != lastPumps->end() && was != isOk))
                        {
                            json in = {{"kind", "pump"}, {"name", id}, {"level", isOk ? "normal" : "critical"}, {"state", isOk ? "deasserted" : "asserted"}};
                            try
                            {
                                if (!isOk) emitRedfishEvent2("Environmental.1.1.PumpFailed", "Critical", id, "Cooling pump " + id + " failed");
                                auto r = coord.onFacility(in);
                                emitRedfishEvent(eventSeverity(r.recommendation), "Sentinel facility response " + r.ruleId + " (pump " + id + ")", r.text);
                            }
                            catch (const std::exception& e) { ledger.append("facility_rejected", {{"reason", e.what()}, {"report", in}}); }
                        }
                    }
                    *lastPumps = now;
                    *baseline = true;
                }
                pumpTimer->expires_after(std::chrono::seconds(next));
                pumpTimer->async_wait([tick](const boost::system::error_code& ec) { if (!ec) (*tick)(); });
            };
            pumpTimer->expires_after(std::chrono::seconds(5));
            pumpTimer->async_wait([tick](const boost::system::error_code& ec) { if (!ec) (*tick)(); });
        }

        // P08 (F6): rack power. Every second the Coordinator reads the (emulated) rack power model. Over the budget: report kind power, critical, asserted
        // (the rule sets a cap, read back). When the load that WANTS to run (demand, not the capped power) is below the release share for the hold time: report
        // deasserted (the rule removes the cap). A model that cannot be read is recorded once and retried every 5 s (a refused connection costs almost nothing); nothing is guessed.
        {
            auto powerTimer = std::make_shared<boost::asio::steady_timer>(io);
            auto surge = std::make_shared<bool>(false);
            auto belowSince = std::make_shared<int64_t>(-1);
            auto unreachable = std::make_shared<bool>(false);
            auto tick = std::make_shared<std::function<void()>>();
            *tick = [&, powerTimer, surge, belowSince, unreachable, tick, facility]() {
                std::string err;
                auto r = readPower(facility, err);
                unsigned next = 1;
                if (!err.empty())
                {
                    if (!*unreachable) ledger.append("power_unreachable", {{"address", facility.powerAddress}, {"reason", err}});
                    *unreachable = true;
                    next = 5;
                }
                else
                {
                    if (*unreachable) ledger.append("power_reachable", {{"address", facility.powerAddress}});
                    *unreachable = false;
                    auto report = [&](const char* level, const char* state) {
                        json in = {{"kind", "power"}, {"name", "rack"}, {"level", level}, {"state", state}};
                        try
                        {
                            auto fr = coord.onFacility(in);
                            emitRedfishEvent(eventSeverity(fr.recommendation), "Sentinel facility response " + fr.ruleId + " (rack power)", fr.text);
                        }
                        catch (const std::exception& e) { ledger.append("facility_rejected", {{"reason", e.what()}, {"report", in}}); }
                    };
                    const int64_t nowS = static_cast<int64_t>(std::time(nullptr));
                    if (!*surge && r.powerW > r.budgetW)
                    {
                        *surge = true;
                        *belowSince = -1;
                        report("critical", "asserted");
                    }
                    else if (*surge)
                    {
                        if (r.demandW <= r.budgetW * facility.powerReleasePct / 100.0)
                        {
                            if (*belowSince < 0) *belowSince = nowS;
                            if (nowS - *belowSince >= facility.powerReleaseHoldS)
                            {
                                *surge = false;
                                *belowSince = -1;
                                report("normal", "deasserted");
                            }
                        }
                        else
                            *belowSince = -1;
                    }
                }
                powerTimer->expires_after(std::chrono::seconds(next));
                powerTimer->async_wait([tick](const boost::system::error_code& ec) { if (!ec) (*tick)(); });
            };
            powerTimer->expires_after(std::chrono::seconds(6));
            powerTimer->async_wait([tick](const boost::system::error_code& ec) { if (!ec) (*tick)(); });
        }

        // P07a H1: catch-up after a prepared BMC restart. If a cursor file exists, read what the cooling unit logged since, respond as if live, and disarm the host
        // watchdog. If the unit cannot be read the cursor is kept and we try again every 10 s (at most 30 times); each attempt is in the ledger.
        {
            auto cuTimer = std::make_shared<boost::asio::steady_timer>(io);
            auto tries = std::make_shared<int>(0);
            auto cuTick = std::make_shared<std::function<void()>>();
            *cuTick = [&, cuTimer, tries, cuTick, facility]() {
                auto r = catchUpAfterRestart(coord, ledger, blindCfg, facility);
                for (const auto& f : r.responses)
                {
                    emitRedfishEvent(eventSeverity(f.recommendation), "Sentinel facility response " + f.ruleId + " (caught up after BMC restart: " + f.name + ")", f.text);
                    // Right after a restart the chassis state manager may not be on the bus yet, so the power-off request can fail (seen in P07a: ServiceUnknown, Timeout).
                    // The valve and the hold were already done first; the request is repeated every 10 s (at most 12 times) and every attempt is a ledger entry.
                    for (const auto& st : f.steps)
                    {
                        if (st.step != "request_power_off" || st.ok) continue;
                        auto attempts = std::make_shared<int>(0);
                        auto retryTimer = std::make_shared<boost::asio::steady_timer>(io);
                        auto retry = std::make_shared<std::function<void()>>();
                        std::string rule = f.ruleId;
                        uint64_t firstIdx = st.ledgerIndex;
                        *retry = [&, retryTimer, attempts, retry, rule, firstIdx]() {
                            auto pr = requestPowerOff();
                            ++*attempts;
                            ledger.append("actuation", {{"rule", rule}, {"step", "request_power_off"}, {"ok", pr.ok}, {"detail", pr.detail}, {"retry_of", firstIdx}, {"attempt", *attempts}});
                            if (!pr.ok && *attempts < 12)
                            {
                                retryTimer->expires_after(std::chrono::seconds(10));
                                retryTimer->async_wait([retry](const boost::system::error_code& ec) { if (!ec) (*retry)(); });
                            }
                        };
                        retryTimer->expires_after(std::chrono::seconds(10));
                        retryTimer->async_wait([retry](const boost::system::error_code& ec) { if (!ec) (*retry)(); });
                    }
                }
                if (r.attempted && !r.ok && ++*tries < 30)
                {
                    cuTimer->expires_after(std::chrono::seconds(10));
                    cuTimer->async_wait([cuTick](const boost::system::error_code& ec) { if (!ec) (*cuTick)(); });
                }
            };
            cuTimer->expires_after(std::chrono::seconds(2));
            cuTimer->async_wait([cuTick](const boost::system::error_code& ec) { if (!ec) (*cuTick)(); });
        }

        io.run();
    }
    catch (const std::exception& e)
    {
        std::cerr << "sentinel-coordinator: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
