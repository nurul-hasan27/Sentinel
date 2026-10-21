# Sentinel P05: read the systemd journal and write entries that carry a Redfish message id to /var/log/redfish (see files/redfish.conf).
FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI:append = " file://redfish.conf"
PACKAGECONFIG:append = " imjournal"
do_install:append() {
    install -m 0644 -D ${UNPACKDIR}/redfish.conf ${D}${sysconfdir}/rsyslog.d/redfish.conf
}
