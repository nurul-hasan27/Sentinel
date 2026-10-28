# lifecycle.sh — shared helpers for the Sentinel firmware-update units (sourced, not run).
# Plain English: small functions that talk to the Safety Coordinator and the PLDM update agent, so each unit stays short.
# Docs: docs/phases/P07-lifecycle/PLAN.md, docs/adr/0030-health-window-and-rollback.md
# shellcheck shell=sh
CONF=${SENTINEL_LIFECYCLE_CONF:-/etc/sentinel/lifecycle.conf}
# shellcheck disable=SC1090
[ -r "$CONF" ] && . "$CONF"
DEVICE_CLASS=${DEVICE_CLASS:-sentinel-sample-accelerator}   # device class named in the signed release list
DEVICE=${DEVICE:-1_9}                 # name the SPDM daemon and the Coordinator use for the device (network_endpoint)
EID=${EID:-9}                         # its MCTP endpoint id
STORE=${STORE:-/var/lib/sentinel/packages}
RUN=${RUN:-/run/sentinel}
WINDOW_S=${WINDOW_S:-30}              # health window after an activation
POLL_S=${POLL_S:-3}
ATTEST_WAIT_S=${ATTEST_WAIT_S:-90}
SPDM_UNIT=${SPDM_UNIT:-spdmd.service}
RESET_CHIP=${RESET_CHIP:-gpiochip0}
RESET_GRACE_S=${RESET_GRACE_S:-60}   # after a reset the device must run the awaited firmware within this time
RESET_LINE=${RESET_LINE:-175}         # output line that holds the device in reset while high (BMC-controlled; the bench watches it)
COORD_DEST=xyz.openbmc_project.Sentinel.Coordinator
COORD_PATH=/xyz/openbmc_project/sentinel/coordinator
COORD_IFACE=xyz.openbmc_project.Sentinel.Coordinator1
PLDM_DEST=xyz.openbmc_project.PLDM
mkdir -p "$RUN" 2>/dev/null
# P09 (finding F4): a staged update waits for its activation. The marker lives with the stored packages (it survives a BMC reboot, /run does not),
# so a boot-time unit can start the waiter again. Written atomically; removed when the waiting ends for a decided reason.
PENDING=${PENDING:-$STORE/pending-activation.json}
pending_set() {   # $1 = version awaited
    mkdir -p "$STORE" 2>/dev/null
    printf '{"device":"%s","version":"%s","since":%s}\n' "$DEVICE" "$1" "$(now)" > "$PENDING.tmp" && mv "$PENDING.tmp" "$PENDING"
}
pending_clear() { rm -f "$PENDING" "$PENDING.tmp" 2>/dev/null; }
pending_version() { sed -n 's/.*"version":"\([^"]*\)".*/\1/p' "$PENDING" 2>/dev/null; }

log() { logger -t "${LOG_TAG:-sentinel-lifecycle}" -- "$*"; }
now() { date +%s; }

coord() { busctl call "$COORD_DEST" "$COORD_PATH" "$COORD_IFACE" "$@"; }
# first quoted string of a busctl reply (the verdict / the version / ...)
q1() { sed -n 's/^[^"]*"\([^"]*\)".*/\1/p'; }
# n-th quoted string of a busctl reply (the reply starts with its signature, e.g. "(ssst)" or "s")
qn() { sed -n 's/^[^ ]* //p' | awk -v n="$1" 'BEGIN{FS="\""} {print $(2*n)}'; }

# decide <action> <json-context> -> prints "<verdict>|<rule>" ; text goes to the log
decide() {
    out=$(coord Decide ss "$1" "$2" 2>&1) || { log "Decide failed: $out"; echo "error|none"; return 1; }
    v=$(printf '%s' "$out" | qn 1); r=$(printf '%s' "$out" | qn 2); t=$(printf '%s' "$out" | qn 3)
    log "Coordinator: $1 -> $v ($r): $t"
    echo "$v|$r"
}

# permit_for <action> <context-json>: for firmware.activate and firmware.rollback. Asks the Coordinator (a decision first: holds and rules apply), and only on
# "allow" gets a signed single-use permit and hands it to the device (PLDM OEM type 0x3f, command 1). Prints "allow|<rule>" or "<verdict>|<rule or reason>".
# The device starts a stored firmware image at its next restart only if such a permit is waiting (emulated device policy, docs/adr/0035-activation-permit.md).
permit_for() {
    out=$(coord IssuePermit ss "$1" "$2" 2>&1) || { log "IssuePermit failed: $out"; echo "error|none"; return 1; }
    v=$(printf '%s' "$out" | qn 1); r=$(printf '%s' "$out" | qn 2); tok=$(printf '%s' "$out" | qn 3)
    log "Coordinator: $1 -> $v ($r) [permit]"
    if [ "$v" != allow ] || [ -z "$tok" ]; then echo "${v:-error}|${r:-none}"; return 1; fi
    bytes=$(printf '%s' "$tok" | sed 's/../0x& /g')
    # shellcheck disable=SC2086
    rc=$(pldmtool raw -m "$EID" -d 0x80 0x3f 0x01 $bytes 2>&1 | awk '/Rx:/ {print $6}')
    if [ "$rc" != "00" ]; then log "the device did not accept the permit (completion code ${rc:-none})"; echo "error|device-refused-permit"; return 1; fi
    echo "allow|$r"
}

# record <type> <json>  -> one ledger entry (the Coordinator only accepts its fixed list of update types)
record() { coord Record ss "$1" "$2" >/dev/null 2>&1 || log "Record $1 failed"; }
# record_failed <json>: an update_failed entry, and a marker so the task watcher does not write a second one for the same failure
record_failed() { record update_failed "$1"; : > "$RUN/failed.marker"; }

# device_alive: does the device answer a PLDM base command?
device_alive() { pldmtool base GetTID -m "$EID" >/dev/null 2>&1; }

# device_version: the firmware version the device reports now (image-set version string), empty on failure
device_version() { pldmtool fw_update GetFirmwareParameters -m "$EID" 2>/dev/null | sed -n 's/.*"ActiveComponentImageSetVersionString": *"\([^"]*\)".*/\1/p' | head -n 1; }

# last_attestation -> "<verdict> <measurements> <matched-version> <epoch>"  (verdict "none" if never attested)
last_attestation() {
    out=$(coord LastAttestation s "$DEVICE" 2>/dev/null) || { echo "none - - 0"; return; }
    v=$(printf '%s' "$out" | qn 1); m=$(printf '%s' "$out" | qn 2); ver=$(printf '%s' "$out" | qn 3)
    at=$(printf '%s' "$out" | awk '{print $NF}')
    echo "${v:--} ${m:--} ${ver:--} ${at:-0}"
}

# holds: names of the open holds, one per line
holds() { coord Holds 2>/dev/null | sed 's/^as *[0-9]*//' | tr -d '"' | tr ' ' '\n' | sed '/^$/d'; }

# component_object: the update agent's D-Bus object that can update the device's firmware (newest one that reports the running version)
component_object() {
    want=$(device_version)
    for p in $(busctl tree "$PLDM_DEST" --list 2>/dev/null | grep 'software/PLDM_Device_.*_Component_'); do
        v=$(busctl get-property "$PLDM_DEST" "$p" xyz.openbmc_project.Software.Version Version 2>/dev/null | q1)
        [ "$v" = "$want" ] && found=$p
    done
    [ -n "$found" ] && echo "$found" && return 0
    busctl tree "$PLDM_DEST" --list 2>/dev/null | grep 'software/PLDM_Device_.*_Component_' | tail -n 1
}

# start_update <package-file> <Immediate|OnReset>: hand a package to the update agent
start_update() {
    rm -f "$RUN/failed.marker"
    # Right after a device reset the update agent needs a little while to publish the update interface again ("Unknown method StartUpdate" / "Unknown object", seen
    # in P07a regression on the rollback re-update): look the object up again and retry for up to about 40 s. Any other answer is final.
    tries=0
    while :; do
        obj=$(component_object)
        if [ -n "$obj" ]; then
            out=$(sh -c "busctl call $PLDM_DEST $obj xyz.openbmc_project.Software.Update StartUpdate hs 3 xyz.openbmc_project.Software.ApplyTime.RequestedApplyTimes.$2 3<'$1'" 2>&1); rc=$?
            [ $rc -eq 0 ] && break
            case "$out" in *"Unknown method"*|*"Unknown object"*|*"does not exist"*|*"not found"*) ;; *) break;; esac
        else
            out="no update object for the device"; rc=1
        fi
        tries=$((tries + 1)); [ $tries -ge 8 ] && break
        log "update interface not ready yet (try $tries of 8)"; sleep 5
    done
    [ -n "$obj" ] || { log "no update object for the device"; return 1; }
    echo "$out"
    task=$(printf '%s' "$out" | q1)
    # a watcher follows the update agent's task object to its end and writes the ledger entry if the agent itself reports a failure
    [ $rc -eq 0 ] && [ -n "$task" ] && systemd-run --no-block --unit="sentinel-update-task-$(now)" --description="Sentinel update task watcher" /usr/bin/sentinel-update-task-watch "$task" >/dev/null 2>&1
    return $rc
}

# pulse_reset: raise the device's reset line for about 2 s, and note when. libgpiod v2 has --chip and holds the line until the process ends;
# v1 (what the image has) needs "-m time -s 2" because by default it releases the line as soon as it has set it (found in P07).
pulse_reset() {
    # make the line an output at a low level first: QEMU's AST2600 GPIO model ignores a data write while the pin is still an input, so the very
    # first pulse after a boot was lost (found in P07). A real board design sets its reset line to a defined level at start-up anyway.
    if gpioset --help 2>&1 | grep -q -- '--chip'; then gpioset -c "$RESET_CHIP" "$RESET_LINE=0" >/dev/null 2>&1 & sleep 1; kill $! 2>/dev/null; else gpioset "$RESET_CHIP" "$RESET_LINE=0" >/dev/null 2>&1; fi
    if gpioset --help 2>&1 | grep -q -- '--chip'; then
        gpioset -c "$RESET_CHIP" "$RESET_LINE=1" >/dev/null 2>&1 &
        pid=$!; sleep 2; kill "$pid" 2>/dev/null
        gpioset -c "$RESET_CHIP" "$RESET_LINE=0" >/dev/null 2>&1 &
        pid=$!; sleep 1; kill "$pid" 2>/dev/null
    else
        gpioset -m time -s 2 "$RESET_CHIP" "$RESET_LINE=1" >/dev/null 2>&1
        gpioset "$RESET_CHIP" "$RESET_LINE=0" >/dev/null 2>&1       # drive it low again: a released output keeps its last value in the GPIO data register
    fi
    now > "$RUN/reset-requested"
}

# check_release <sha256> <package-label>: ask the Coordinator whether this exact package is on the signed release list.
# Prints "allow|ok" or "refuse|<reason>"; anything unexpected is a refusal.
check_release() {
    # the package's own version string is free text (a label, "sentinel-accelerator-1.1.0"); the hash is what identifies the file, so only the label is passed on
    ctx=$(printf '{"device":"%s","device_class":"%s","sha256":"%s","package_label":"%s","running_version":"%s"}' "$DEVICE" "$DEVICE_CLASS" "$1" "$2" "$(device_version)")
    out=$(coord CheckRelease s "$ctx" 2>/dev/null) || { echo "refuse|coordinator-error"; return; }
    ok=$(printf '%s' "$out" | awk '{print $2}'); reason=$(printf '%s' "$out" | q1)   # busctl prints the signature (bsst) first, then true/false
    [ "$ok" = true ] && echo "allow|${reason:-ok}" || echo "refuse|${reason:-unknown}"
}

# rollback_pending: the window has announced a rollback and nothing has used the announcement yet (marker, the window's lock, marker younger than 15 min).
# The gate consumes it for exactly one update (consume_rollback), so a rollback cannot be used as a pass for some other update, and a stale marker
# cannot weaken the gate.
rollback_pending() {
    [ -d "$RUN/window.lock" ] && [ -e "$RUN/rollback" ] || return 1
    t=$(cat "$RUN/rollback" 2>/dev/null); [ -n "$t" ] || return 1
    [ $(( $(now) - t )) -lt 900 ]
}
consume_rollback() { mv "$RUN/rollback" "$RUN/rollback.running" 2>/dev/null; }
# rollback_active: a rollback is in progress (announced or already started); for the units that run after the gate
rollback_active() {
    [ -d "$RUN/window.lock" ] || return 1
    f="$RUN/rollback"; [ -e "$f" ] || f="$RUN/rollback.running"; [ -e "$f" ] || return 1
    t=$(cat "$f" 2>/dev/null); [ -n "$t" ] || return 1
    [ $(( $(now) - t )) -lt 900 ]
}

# wait_coordinator [seconds]: the Safety Coordinator may be restarting (crash, or the healer putting its files back); wait for it instead of deciding without it
wait_coordinator() {
    n=0
    until coord Holds >/dev/null 2>&1; do
        n=$((n+3)); [ $n -gt "${1:-90}" ] && return 1
        sleep 3
    done
}
