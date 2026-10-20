# patches

Our changes to upstream code. Rule: upstream clones are never edited; patches are applied by `meta-sentinel` (Linux) or `bench/build-qemu-openbmc.sh` (QEMU).

| Patch | Applies to | What it does | Upstream status |
|---|---|---|---|
| linux/0001-ast2600-evb-sentinel-mctp-lanes.patch | openbmc/linux dev-6.18 @ 9da7a3f | UART1/UART2 on, MCTP-over-I2C controller on i2c9 | not proposed (bench configuration) |
| qemu/0001-mctp-i2c-bridge.patch | openbmc/qemu master (bd40975) | `mctp-i2c-bridge` device + async push in the MCTP I2C responder | candidate to propose to the OpenBMC QEMU fork authors |
| qemu/0002-usb-mctp-device.patch | openbmc/qemu master | `usb-mctp` device (DSP0283) bridged to a socket | candidate to propose |
