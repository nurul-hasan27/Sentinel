# Sentinel: give mctpd CAP_NET_RAW and order it after the serial lane units (drop-in, no change to the upstream unit).
FILESEXTRAPATHS:prepend := "${THISDIR}/mctpd:"
SRC_URI:append = " file://sentinel-mctpd.conf"

do_install:append() {
    install -d ${D}${systemd_system_unitdir}/mctpd.service.d
    install -m 0644 ${UNPACKDIR}/sentinel-mctpd.conf ${D}${systemd_system_unitdir}/mctpd.service.d/sentinel.conf
}
FILES:${PN} += "${systemd_system_unitdir}/mctpd.service.d/sentinel.conf"
