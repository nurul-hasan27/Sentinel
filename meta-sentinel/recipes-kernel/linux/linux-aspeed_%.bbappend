# Sentinel: enable UART1/UART2 (MCTP serial lanes) and an MCTP-over-I2C controller on i2c9.
# The patch lives in the repo's patches/linux/ (rule: never edit upstream; patches applied here).
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/linux:"
SRC_URI:append = " file://0001-ast2600-evb-sentinel-mctp-lanes.patch file://0002-ast2600-evb-sentinel-leak-lines.patch"
