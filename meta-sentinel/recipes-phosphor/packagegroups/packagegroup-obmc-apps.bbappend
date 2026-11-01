# packagegroup-obmc-apps.bbappend — drops lrzsz (serial file transfer) from the devtools group.
# Plain English: lrzsz is not used by any Sentinel feature and has two open advisories (evidence/P09/vex/triage.csv), so the image leaves it out.
# Reuse: same pattern as meta-ibm/meta-romulus packagegroup-obmc-apps.bbappend (RDEPENDS:${PN}-devtools:remove). P09 DEVIATIONS 34.
RDEPENDS:${PN}-devtools:remove = " lrzsz"
