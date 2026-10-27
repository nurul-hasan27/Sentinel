# Sentinel P08: mctp 2.7 (tag v2.7, 2026-09-18) over the layer's 2.6 recipe: mctpd 2.7 adds CAP_NET_RAW to its unit and, since 2.6, Endpoint1.Recover and Connectivity exist.
# The layer's mctp.inc fetches tag v${PV}; only the commit is pinned here. Upstream-Status: not needed (version bump of an existing recipe).
require recipes-support/mctp/mctp.inc

SUMMARY = "Management Component Transport Protocol (MCTP) utilities"

SRCREV = "eca0e9a7f87ed478be206e4f52bcd51561da18aa"

# 2.7 installs more utilities (mctp-req and others) than 2.6 did; naming only two targets made `meson install` fail with "File mctp-req could not be found" (P08 build s11, 2026-10-27),
# so every default target is built.
