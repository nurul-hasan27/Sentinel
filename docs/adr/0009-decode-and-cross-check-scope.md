# ADR 0009 · What is cross-checked against tshark, and what is not
Date: 2026-10-20 · Phase: P02 · Status: accepted

## Context
Leaders should trust our byte decoding. Wireshark/tshark has MCTP and PLDM dissectors but, verified here, no MCTP-serial framing and no PLDM CPER (class 0x07) decoding.
## Decision
- tshark (4.6.9 on the Mac) independently confirms MCTP header fields (src, dst, seq, tag, SOM/EOM) for every packet and PLDM type/instance for every reassembled message, on a capture written in LINKTYPE_LINUX_SLL: first on synthetic traffic in unit tests, then (`make verify P=02`) on 13,638 packets captured during the real runs of all lanes, including the BMC's own mctpd/pldmd requests (0 disagreements). Captures of the I²C/USB lanes hold the MCTP packets exchanged with the QEMU bridge devices, not I²C/USB transport framing.
- Serial framing is covered by the Linux driver's semantics (read as a public spec) and a pymctp FCS oracle.
- The CPER payload is covered by libcper (ADR 0008). tshark flags class 0x07 as "Invalid platform message type": documented as a verified limit, not hidden.
## Consequences
Claims in demos say exactly which decoder agrees on which layer. Possible later contribution: a CPER class in Wireshark's PLDM dissector.
## Evidence and links
emulators/accelerator/tests/test_wire_tshark.py, evidence/P02/tshark-crosscheck-tests.txt.
