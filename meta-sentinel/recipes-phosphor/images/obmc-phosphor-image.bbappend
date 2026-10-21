# Sentinel: add the PLDM daemon/tool and mctpd (not in the stock evb-ast2600 image), our lane bring-up (P02),
# and (P03) the Safety Coordinator, evidence ledger and AMD CPER decoder plugin.
# Deliberately NOT changing DISTRO_FEATURES (that would rebuild nearly everything).
IMAGE_INSTALL:append = " pldm pldmtool mctpd sentinel-mctp-lanes sentinel-daemons sentinel-trust spdm sentinel-facility entity-manager dbus-sensors"
