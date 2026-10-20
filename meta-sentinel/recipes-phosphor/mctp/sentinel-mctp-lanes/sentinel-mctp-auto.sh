#!/bin/sh
# sentinel-mctp-auto — hands-free start-up of the serial MCTP lanes (P04).
# Plain English: when the BMC boots it gives every serial cable an address and keeps asking "is anyone there?"
# until the device on the other end answers, so nobody has to log in over SSH to set the lanes up.
# The I2C and USB lanes stay bench-driven on purpose (an always-on I2C probe blocks mctpd while no device is attached; ADR 0018).
set -u
log() { logger -t sentinel-mctp-auto "$*"; echo "$*"; }

# wait (up to 90 s) for the serial interfaces the line-discipline units create
n=0
while [ $n -lt 45 ]; do
  IFS_LIST=$(mctp link 2>/dev/null | sed -n 's/.*dev \(mctpserial[0-9]*\).*/\1/p')
  [ -n "$IFS_LIST" ] && break
  n=$((n+1)); sleep 2
done
[ -n "${IFS_LIST:-}" ] || { log "no serial MCTP interface appeared"; exit 0; }

for IFACE in $IFS_LIST; do
  mctp link set "$IFACE" up 2>/dev/null
  mctp addr add 8 dev "$IFACE" 2>/dev/null
  log "$IFACE: link up, local EID 8"
done

# Ask mctpd to set up the far end on each interface; retry until it answers (the device may attach later).
DONE=""
tries=0
while [ $tries -lt 40 ]; do
  ALL=1
  for IFACE in $IFS_LIST; do
    case " $DONE " in *" $IFACE "*) continue;; esac
    OUT=$(busctl call au.com.codeconstruct.MCTP1 "/au/com/codeconstruct/mctp1/interfaces/$IFACE" \
          au.com.codeconstruct.MCTP.BusOwner1 SetupEndpoint ay 0 2>&1)
    if [ $? -eq 0 ]; then DONE="$DONE $IFACE"; log "$IFACE: endpoint set up ($OUT)"; else ALL=0; fi
  done
  [ $ALL -eq 1 ] && exit 0
  tries=$((tries+1))
  # back off: every 5 s for the first minute, then every 30 s (each failed SetupEndpoint keeps mctpd busy for seconds)
  if [ $tries -lt 12 ]; then sleep 5; else sleep 30; fi
done
log "gave up waiting for a device on:$IFS_LIST (done:$DONE)"
exit 0
