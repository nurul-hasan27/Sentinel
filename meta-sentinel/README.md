# meta-sentinel

Yocto layer holding Sentinel's additions to the OpenBMC `evb-ast2600` image.

| File | What it does |
|---|---|
| `recipes-kernel/linux/linux-aspeed_%.bbappend` | Applies `patches/linux/0001-…patch`: UART1/UART2 on (MCTP serial lanes A/B), MCTP-over-I2C controller on i2c9 |
| `recipes-phosphor/images/obmc-phosphor-image.bbappend` | Adds `pldm`, `pldmtool`, `mctpd` and `sentinel-mctp-lanes` to the image |
| `recipes-phosphor/mctp/sentinel-mctp-lanes.bb` | systemd units + helper script that attach each lane and register the endpoint with mctpd |

Rules: no upstream edits (patches in `patches/<repo>/`), no DISTRO_FEATURES changes (they force a near-full rebuild).
Status: written in P02 task 1; NOT yet built (build is task 7). Unit/script details for USB and endpoint registration are refined while booting on the Mac (task 9+).
