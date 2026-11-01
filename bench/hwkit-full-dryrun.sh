#!/usr/bin/env bash
# hwkit-full-dryrun.sh <out-dir> — run every hardware-kit step against the emulated BMC, including the paths the first dry run could not reach (P09 deviation 37).
# Plain English: boots the emulator, puts the pretend rack power meter next to it and switches on the BMC's power sensors so the kit's power comparison has
# two real readings to compare, then runs the kit with the DMTF Redfish validator installed. EMULATOR DRY RUN: power is a MODEL; nothing here is hardware.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
OUT="${1:?out dir}"; mkdir -p "$OUT"
bench/qemu-local.sh down >/dev/null 2>&1 || true
.venv/bin/python emulators/power/power.py --port 8072 > "$OUT/power-model.log" 2>&1 &
PM=$!; trap 'kill $PM 2>/dev/null || true; bench/qemu-local.sh down >/dev/null 2>&1 || true' EXIT
bench/qemu-local.sh up
bench/qemu-local.sh smoke | tee "$OUT/smoke.txt"
# switch on the BMC's power sensors (same as observe/metrics-vs-redfish does in E40b)
.venv/bin/python - <<'PY' | tee "$OUT/power-sensors.txt"
import asyncio, asyncssh
async def main():
    async with asyncssh.connect("127.0.0.1", port=2222, username="root", password="0penBmc", known_hosts=None) as c:
        r = await c.run("touch /etc/sentinel/power-sensors.conf && systemctl restart sentinel-power-sensors && sleep 5 && systemctl is-active sentinel-power-sensors sentinel-exporter", check=False)
        print(r.stdout + r.stderr)
asyncio.run(main())
PY
HWKIT_PASSWORD=0penBmc .venv/bin/python hwkit/sentinel_hwkit.py all --target 127.0.0.1 --ssh-port 2222 --https-port 2443 --out "$OUT" \
  --dry-run --minutes 2 --cycles 2 --off-cmd "bench/qemu-local.sh down" --on-cmd "bench/qemu-local.sh up" \
  --validator "$ROOT/.venv/bin/rf_service_validator" 2>&1 | tee "$OUT/kit.log"
