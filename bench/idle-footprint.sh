#!/usr/bin/env bash
# idle-footprint.sh <image.mtd> <out_dir> — boot an image in QEMU (on the VM) and record idle RAM and CPU of the BMC.
# Plain English: starts the emulated BMC, waits 10 minutes with nothing happening, then reads memory (MemAvailable, per-daemon PSS)
# and CPU (two readings of /proc/stat one minute apart, three times). Emulated, not real hardware: the CPU number is emulator
# time, useful to compare the default and the hardened image, not as a hardware figure. Links: P09 deviation 23.
set -euo pipefail
IMG="${1:?image}"; OUT="${2:?out dir}"; IDLE_S="${IDLE_S:-600}"
mkdir -p "$OUT"; RUN=/srv/sentinel/run
SSHO="-p 2222 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR"
PW=0penBmc
bmc() { sshpass -p "$PW" ssh $SSHO root@127.0.0.1 "$@"; }
IMG="$IMG" /srv/sentinel/sentinel/bench/qemu.sh down >/dev/null 2>&1 || true
IMG="$IMG" /srv/sentinel/sentinel/bench/qemu.sh up | tee "$OUT/qemu-up.txt"
/srv/sentinel/sentinel/bench/qemu.sh smoke > "$OUT/smoke.txt" 2>&1 || true; head -n 1 "$OUT/smoke.txt"
case "$IMG" in *hardened*)   # the hardened image expires the factory password: set a throwaway test one through the only open page (as shield/first-login does)
  PW=Idle-Footprint-1x; curl -sk -u root:0penBmc -X PATCH -H "Content-Type: application/json" -d "{\"Password\":\"$PW\"}" -o /dev/null -w "password change HTTP %{http_code}\n" https://127.0.0.1:2443/redfish/v1/AccountService/Accounts/root | tee "$OUT/first-login.txt";; esac
for i in $(seq 1 30); do bmc true 2>/dev/null && break; sleep 10; done
echo "image=$IMG sha256=$(sha256sum "$IMG" | cut -c1-64) idle_wait_s=$IDLE_S started=$(date -u +%FT%TZ)" | tee "$OUT/method.txt"
sleep "$IDLE_S"
{
  echo "--- /proc/meminfo (MemTotal, MemAvailable)"; bmc "grep -E 'MemTotal|MemAvailable' /proc/meminfo"
  echo "--- PSS kB per process (Sentinel and key daemons)"
  bmc 'for p in /proc/[0-9]*; do n=$(cat $p/comm 2>/dev/null); case "$n" in sentinel*|spdmd|bmcweb|pldmd|mctpd|*Logging*|phosphor-log*|systemd-journal|rsyslogd|dbus-broker*) a=$(grep -E "^Pss:" $p/smaps_rollup 2>/dev/null | head -n 1 | tr -s " " | cut -d" " -f2); echo "$n $(basename $p) $a";; esac; done'
  echo "--- units"; bmc 'systemctl is-active sentinel-coordinator spdmd bmcweb; systemctl --failed --no-legend | wc -l'
} > "$OUT/ram.txt" 2>&1
for n in 1 2 3; do
  a=$(bmc "head -n 1 /proc/stat"); sleep 60; b=$(bmc "head -n 1 /proc/stat")
  python3 - "$n" "$a" "$b" >> "$OUT/cpu.txt" <<'PY'
import sys
n, a, b = sys.argv[1], sys.argv[2].split()[1:], sys.argv[3].split()[1:]
da = [int(y) - int(x) for x, y in zip(a, b)]; tot = sum(da); idle = da[3] + (da[4] if len(da) > 4 else 0)
print(f"read {n}: window jiffies={tot} busy={tot-idle} idle={idle} busy_percent={100*(tot-idle)/tot:.2f}")
PY
done
IMG="$IMG" /srv/sentinel/sentinel/bench/qemu.sh down | tee -a "$OUT/qemu-up.txt"
echo "finished=$(date -u +%FT%TZ)" >> "$OUT/method.txt"
