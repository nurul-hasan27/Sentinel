SUMMARY = "Sentinel MCTP lane bring-up (serial A/B, I2C, USB) for the emulated bench"
DESCRIPTION = "Systemd units and a helper script that attach MCTP links and register endpoints with mctpd."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/Apache-2.0;md5=89aea4e17d99a7cacdbeed46a0096b10"

SRC_URI = " \
    file://sentinel-mctp-lane.sh \
    file://sentinel-mctp-serial@.service \
    file://sentinel-mctp-i2c.service \
    "
S = "${UNPACKDIR}"

inherit systemd
RDEPENDS:${PN} += "mctp mctpd"
SYSTEMD_PACKAGES = "${PN}"
FILES:${PN} += "${systemd_system_unitdir}/sentinel-mctp-serial@.service"
SYSTEMD_SERVICE:${PN} = "sentinel-mctp-serial@ttyS0.service sentinel-mctp-serial@ttyS1.service sentinel-mctp-i2c.service"

do_install() {
    install -d ${D}${bindir}
    install -m 0755 ${UNPACKDIR}/sentinel-mctp-lane.sh ${D}${bindir}/sentinel-mctp-lane
    install -d ${D}${systemd_system_unitdir}
    install -m 0644 ${UNPACKDIR}/sentinel-mctp-serial@.service ${D}${systemd_system_unitdir}/
    install -m 0644 ${UNPACKDIR}/sentinel-mctp-i2c.service ${D}${systemd_system_unitdir}/
}
