# bench — the emulated BMC workshop

**Plain words:** scripts that prepare a rented Linux machine, build our BMC image, and boot it in an emulator. Emulated, not real hardware.

| Script | What it does |
|---|---|
| `setup-host.sh` | Installs build tools, swap, cache folders, allows BitBake namespaces on the VM. Safe to re-run. |
| `build-image.sh prep\|build` | Configures (4 threads, shared caches) and builds `obmc-phosphor-image` for `evb-ast2600`. ~9 h first time. |
| `qemu.sh up\|down\|smoke` | Boots the image in `qemu-system-arm -M ast2600-evb`, ports 2222 (SSH) / 2443 (Redfish); smoke = ServiceRoot HTTP 200. |

**Engineering notes:** VM = Azure Standard_D4s_v4 (ADR 0003). Scripts live on the VM under `/srv/sentinel`; `make bench-up|smoke` copy `qemu.sh` there first. Never run `du` on the build dir (very slow). Always `az vm deallocate` when finished (docs/AZURE-SETUP.md).
