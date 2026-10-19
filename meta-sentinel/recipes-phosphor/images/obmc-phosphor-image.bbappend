# Sentinel: add the PLDM daemon/tool and mctpd (not in the stock evb-ast2600 image) and our lane bring-up.
# Deliberately NOT changing DISTRO_FEATURES (that would rebuild nearly everything).
IMAGE_INSTALL:append = " pldm pldmtool mctpd sentinel-mctp-lanes"
