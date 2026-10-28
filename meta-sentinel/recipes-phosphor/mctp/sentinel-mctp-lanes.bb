SUMMARY = "Sentinel MCTP lane bring-up (serial A/B, I2C, USB) for the emulated bench"
DESCRIPTION = "Systemd units and a helper script that attach MCTP links and register endpoints with mctpd."
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/Apache-2.0;md5=89aea4e17d99a7cacdbeed46a0096b10"

SRC_URI = " \
    file://sentinel-mctp-lane.sh \
    file://sentinel-mctp-serial@.service \
    file://sentinel-mctp-serial-b-order.conf \
    file://sentinel-mctp-auto.sh \
    file://sentinel-mctp-auto.service \
    file://sentinel-lane-watch.sh \
    file://sentinel-lane-watch.service \
    "
S = "${UNPACKDIR}"

inherit systemd
RDEPENDS:${PN} += "mctp mctpd"
SYSTEMD_PACKAGES = "${PN}"
FILES:${PN} += "${systemd_system_unitdir}/sentinel-mctp-serial@.service ${systemd_system_unitdir}/sentinel-mctp-auto.service ${systemd_system_unitdir}/sentinel-lane-watch.service ${systemd_system_unitdir}/sentinel-mctp-serial@ttyS1.service.d/order.conf"
# I2C and USB lanes are brought up on demand by the bench (an always-on I2C probe blocks mctpd while no device is attached).
SYSTEMD_SERVICE:${PN} = "sentinel-mctp-serial@ttyS0.service sentinel-mctp-serial@ttyS1.service sentinel-mctp-auto.service sentinel-lane-watch.service"

do_install() {
    install -d ${D}${bindir}
    install -m 0755 ${UNPACKDIR}/sentinel-mctp-lane.sh ${D}${bindir}/sentinel-mctp-lane
    install -m 0755 ${UNPACKDIR}/sentinel-mctp-auto.sh ${D}${bindir}/sentinel-mctp-auto
    install -m 0755 ${UNPACKDIR}/sentinel-lane-watch.sh ${D}${bindir}/sentinel-lane-watch
    install -d ${D}${systemd_system_unitdir}
    install -m 0644 ${UNPACKDIR}/sentinel-mctp-auto.service ${D}${systemd_system_unitdir}/
    install -m 0644 ${UNPACKDIR}/sentinel-lane-watch.service ${D}${systemd_system_unitdir}/
    install -m 0644 ${UNPACKDIR}/sentinel-mctp-serial@.service ${D}${systemd_system_unitdir}/
    install -d ${D}${systemd_system_unitdir}/sentinel-mctp-serial@ttyS1.service.d
    install -m 0644 ${UNPACKDIR}/sentinel-mctp-serial-b-order.conf ${D}${systemd_system_unitdir}/sentinel-mctp-serial@ttyS1.service.d/order.conf
}
