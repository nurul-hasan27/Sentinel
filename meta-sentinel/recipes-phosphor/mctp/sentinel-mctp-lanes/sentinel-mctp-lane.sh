#!/bin/sh
# sentinel-mctp-lane — bring up one MCTP lane and register the far end with mctpd.
# Plain English: after the cable (UART/I2C/USB) is attached, give our side an address and
# ask the management service (mctpd) to find the accelerator, so pldmd can talk to it.
# Usage: sentinel-mctp-lane serial <if> <local-eid> | i2c <if> <local-eid> <i2c-addr> | usb <if> <local-eid>
# Logs go to the journal (logger) so the demo's journal probe can show each step.
set -u
KIND="$1"; IFACE="$2"; LOCAL_EID="${3:-8}"; PHYS="${4:-}"
log() { logger -t sentinel-mctp-lane "$KIND/$IFACE: $*"; echo "$*"; }

n=0
until [ -e "/sys/class/net/$IFACE" ] || [ $n -ge 60 ]; do n=$((n+1)); sleep 1; done
[ -e "/sys/class/net/$IFACE" ] || { log "interface did not appear"; exit 1; }
log "interface present"
mctp link set "$IFACE" up 2>/dev/null
mctp addr add "$LOCAL_EID" dev "$IFACE" 2>/dev/null
log "local EID $LOCAL_EID assigned, link up"

# Ask mctpd (bus owner) to set up the remote endpoint on this interface.
n=0
while [ $n -lt 30 ]; do
  if [ -n "$PHYS" ]; then
    OUT=$(busctl call au.com.codeconstruct.MCTP1 "/au/com/codeconstruct/mctp1/interfaces/$IFACE" \
          au.com.codeconstruct.MCTP.BusOwner1 SetupEndpoint ay 1 "$PHYS" 2>&1)
  else
    OUT=$(busctl call au.com.codeconstruct.MCTP1 "/au/com/codeconstruct/mctp1/interfaces/$IFACE" \
          au.com.codeconstruct.MCTP.BusOwner1 SetupEndpoint ay 0 2>&1)
  fi
  RC=$?
  log "SetupEndpoint rc=$RC: $OUT"
  [ $RC -eq 0 ] && exit 0
  n=$((n+1)); sleep 2
done
exit 1
