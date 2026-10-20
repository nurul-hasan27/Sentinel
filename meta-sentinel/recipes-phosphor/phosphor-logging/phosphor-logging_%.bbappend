# Sentinel P03: the CPER processor daemon and OEM plugin API (Gerrit 94825, 94826, 94827, 94828, 94911; unmerged).
# Upstream-Status: Submitted. Drop the patches (and these options) as the SRCREV picks them up.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/phosphor-logging:"
SRC_URI:append = " \
    file://0001-cper-94825.patch \
    file://0002-cper-94826.patch \
    file://0003-cper-94827.patch \
    file://0004-cper-94828.patch \
    file://0005-cper-94911.patch \
    "
DEPENDS += "libcper"
EXTRA_OEMESON += "-Dcper-processor=enabled"
SYSTEMD_SERVICE:${PN}-base += "xyz.openbmc_project.Logging.CPER.Processor.service"
FILES:${PN}-base += " \
    ${libexecdir}/phosphor-logging/phosphor-cper-processor \
    ${systemd_system_unitdir}/xyz.openbmc_project.Logging.CPER.Processor.service \
    "
# the decoder plugin directory is created by our plugin package; make sure it exists for the processor
do_install:append() {
    install -d ${D}${libdir}/phosphor-logging/cper-decoders
}
FILES:${PN}-base += "${libdir}/phosphor-logging/cper-decoders"
