# Sentinel P03: libcper C++ bindings (Gerrit 94085, unmerged) needed by the CPER processor.
# Upstream-Status: Submitted. Drop this file when the libcper SRCREV contains the change.
FILESEXTRAPATHS:prepend := "${THISDIR}/../../../patches/libcper:"
SRC_URI:append = " file://0001-bindings-cxx-94085.patch"
DEPENDS += "nlohmann-json"
# json-c headers trip -Werror=unused-function in the C++ binding, so warnings are not errors here
EXTRA_OEMESON += "-Dbindings-cxx=enabled -Dwerror=false"
