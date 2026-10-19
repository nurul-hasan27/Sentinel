# P02 · LOG (newest at the bottom)

## 2026-10-20 · T1 image changes written (not built)
Type: discovery + decision
- Read the evb DTS at the EXACT kernel SRCREV (9da7a3f, identical to dev-6.18): the EVB already enables all I²C buses (0–15), `ehci1`, `uhci` and `vhub`. So **no DTS change is needed for the USB lane** (mctp-usb is already `=y`); only UART1/UART2 and an `mctp-i2c-controller` node were missing.
- Patch `patches/linux/0001-ast2600-evb-sentinel-mctp-lanes.patch`: UART1+UART2 okay; `i2c9` gets `mctp-controller` and `mctp@30` (local EID address 0x30, `I2C_OWN_SLAVE_ADDRESS`), plus the i2c.h include. Dry-run `patch -p1` against the real file: applies cleanly.
- meta-sentinel layer written: layer.conf (wrynose), linux-aspeed bbappend using the repo's patches/linux (single source of truth), image bbappend (pldm pldmtool mctpd sentinel-mctp-lanes), recipe with systemd units + helper script. No DISTRO_FEATURES change.
- `build-image.sh` gained `parse` mode (adds the layer, dry-runs, lists recipes) so package-name mistakes surface in minutes before the long build.
- Risks noted: package names (`pldmtool`) and mctpd D-Bus calls in the helper script are UNVERIFIED until the parse step and the Mac boot test; script can be edited live over ssh on the Mac bench without a rebuild.
Worth showing in "What it took"? yes (USB needed no DTS; reading the real file saved a rebuild)
