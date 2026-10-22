# patches

Our changes to upstream code. Rule: upstream clones are never edited; patches are applied by `meta-sentinel` (Linux) or `bench/build-qemu-openbmc.sh` (QEMU).

| Patch | Applies to | What it does | Upstream status |
|---|---|---|---|
| linux/0001-ast2600-evb-sentinel-mctp-lanes.patch | openbmc/linux dev-6.18 @ 9da7a3f | UART1/UART2 on, MCTP-over-I2C controller on i2c9 | not proposed (bench configuration) |
| qemu/0001-mctp-i2c-bridge.patch | openbmc/qemu master (bd40975) | `mctp-i2c-bridge` device + async push in the MCTP I2C responder | candidate to propose to the OpenBMC QEMU fork authors |
| qemu/0002-usb-mctp-device.patch | openbmc/qemu master | `usb-mctp` device (DSP0283) bridged to a socket | candidate to propose |
| pldm/0001-platform-mc-reject-short-pdr-records.patch | openbmc/pldm 71b1b2b675 | bounds checks so a malformed PDR record cannot crash pldmd | local (P02) |
| pldm/0002-cper-submit-events-94552.patch | openbmc/pldm 71b1b2b675 | hands received CPER events to the CPER processor | Gerrit 94552 (unmerged), carried |
| pldm/0003-fw-update-wait-for-manual-activation-93800.patch | openbmc/pldm 71b1b2b675 | reports firmware as Staged when it needs a manual activation; Update.1.2.AwaitToActivate event (author: Abhist Chauhan, Intel; three hunks moved by hand to our pin) | Gerrit 93800 (unmerged), carried; not posted by us. Checked by `bench/check-pldm-patches.sh` |

