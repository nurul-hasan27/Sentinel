#!/bin/sh
# sentinel-lane-watch — the BMC notices a lane whose device stopped answering and sets the endpoint up again (P09, E41b).
# Plain English: every few seconds it asks each watched device "who are you?" (PLDM GetTID). A device that was reset, or put back after a cable was
# pulled, may have lost its address and then stays silent. After three silent checks the BMC forgets the endpoint and asks mctpd to set it up
# again, writes down that it did (outage length, old and new address) and keeps watching. This moves the workaround the bench used to run over SSH
# (forget, then set up again) onto the BMC. It never touches a lane that answers, and backs off while a device is really gone (a failed set-up keeps
# mctpd busy for seconds, which would slow the other lanes).
# Config /etc/sentinel/lane-watch.conf, one lane per line: <name> <interface> <physical-address-or-dash>   e.g.  i2c mctpi2c9 0x20
# Docs: docs/adr/0048-lane-watch.md
set -u
CONF=${LANE_WATCH_CONF:-/etc/sentinel/lane-watch.conf}
STATE=${LANE_WATCH_STATE:-/run/sentinel/lane-watch}
TICK=${LANE_WATCH_TICK:-5}
FAILS=${LANE_WATCH_FAILS:-3}
MCTP_BUS=au.com.codeconstruct.MCTP1
COORD="busctl call xyz.openbmc_project.Sentinel.Coordinator /xyz/openbmc_project/sentinel/coordinator xyz.openbmc_project.Sentinel.Coordinator1"
mkdir -p "$STATE"
log() { logger -t sentinel-lane-watch -- "$*"; }
now() { date +%s; }
record() { $COORD Record ss "$1" "$2" >/dev/null 2>&1 || log "Record $1 failed"; }

setup() {   # $1 iface $2 phys -> prints "<eid>" on success
    if [ "$2" = "-" ]; then args="ay 0"; else args="ay 1 $2"; fi
    out=$(busctl call $MCTP_BUS "/au/com/codeconstruct/mctp1/interfaces/$1" au.com.codeconstruct.MCTP.BusOwner1 SetupEndpoint $args 2>&1) || return 1
    echo "$out" | sed -n 's/^yisb \([0-9]*\) .*/\1/p'
}

while :; do
    [ -r "$CONF" ] || { sleep "$TICK"; continue; }
    while read -r name iface phys _; do
        case "$name" in ""|"#"*) continue;; esac
        f="$STATE/$name"
        eid=$(cat "$f.eid" 2>/dev/null)
        skip=$(cat "$f.skip" 2>/dev/null); skip=${skip:-0}
        if [ "$skip" -gt 0 ]; then echo $((skip-1)) > "$f.skip"; continue; fi
        if [ -z "$eid" ]; then
            # not set up yet: only act if the interface exists; a missing device backs off
            mctp link 2>/dev/null | grep -q "dev $iface " || continue
            new=$(setup "$iface" "$phys")
            if [ -n "$new" ]; then echo "$new" > "$f.eid"; echo 0 > "$f.fails"; log "$name: endpoint set up on $iface (EID $new)"
            else echo 6 > "$f.skip"; fi
            continue
        fi
        if pldmtool base GetTID -m "$eid" >/dev/null 2>&1; then
            echo 0 > "$f.fails"
            [ -e "$f.down" ] && rm -f "$f.down"
            continue
        fi
        fails=$(cat "$f.fails" 2>/dev/null); fails=$(( ${fails:-0} + 1 )); echo "$fails" > "$f.fails"
        [ -e "$f.down" ] || echo "$(now)" > "$f.down"
        [ "$fails" -ge "$FAILS" ] || continue
        down=$(cat "$f.down"); outage=$(( $(now) - down ))
        log "$name: no answer from EID $eid on $iface for $fails checks: forgetting the endpoint and setting it up again"
        busctl call $MCTP_BUS "/au/com/codeconstruct/mctp1/networks/1/endpoints/$eid" au.com.codeconstruct.MCTP.Endpoint1 Remove >/dev/null 2>&1
        new=$(setup "$iface" "$phys")
        if [ -n "$new" ] && pldmtool base GetTID -m "$new" >/dev/null 2>&1; then
            echo "$new" > "$f.eid"; echo 0 > "$f.fails"; rm -f "$f.down"
            record lane_recovered "$(printf '{"lane":"%s","interface":"%s","old_eid":%s,"new_eid":%s,"outage_s":%s}' "$name" "$iface" "$eid" "$new" "$outage")"
            log "$name: back (EID $new) after $outage s"
        else
            [ -n "$new" ] && echo "$new" > "$f.eid"
            echo 0 > "$f.fails"; echo 6 > "$f.skip"          # try again in about 30 s, not at once
            record lane_recovery_failed "$(printf '{"lane":"%s","interface":"%s","old_eid":%s,"outage_s":%s,"reason":"the device did not answer after the endpoint was set up again"}' "$name" "$iface" "$eid" "$outage")"
            log "$name: recovery did not work; trying again later"
        fi
    done < "$CONF"
    [ -n "${LANE_WATCH_ONCE:-}" ] && exit 0      # tests: one pass
    sleep "$TICK"
done
