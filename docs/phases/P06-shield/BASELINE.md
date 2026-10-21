# P06 · Baseline of the default (P05) image — measured 2026-10-21 (task 2)
Emulated, not real hardware. Raw output: `evidence/P06/baseline.txt`. This is "before"; the hardened image is compared with it.

| Question | Measured on the P05 image | Meaning |
|---|---|---|
| Listening TCP | 53 (name-service stub, loopback), 5900 (remote console / VNC, obmc-ikvm, **loopback only**), 22 (ssh), 443 (HTTPS), 2200 (host-console ssh) | all external doors are on the documented list. (Correction: the first reading listed 5900 as open to the network; the socket table shows it bound to 127.0.0.1.) |
| Listening UDP | 53 (loopback), 5353 (mDNS / avahi, **not on the documented list**), **623 (IPMI over LAN)** | IPMI-over-LAN is on; mDNS is the one undocumented external door |
| Redfish NetworkProtocol | IPMI `ProtocolEnabled: true`, SSH true, HTTPS true | the switch exists and is on |
| root account | `PasswordChangeRequired: false`, password never expires, last change 2011-04-05 (the build's reference date) | factory password `0penBmc` is never forced to change |
| Anonymous Redfish | `/redfish/v1/` 200 (allowed), `/Systems` 401, `/AccountService/Accounts` 401 | as expected |
| Image signature check | `phosphor-software-manager` binary contains `MANIFEST` strings but **no `publickey`, `.sig` or signature strings**; no `/etc/activationdata` | signature verification is **not compiled in** (consistent with the recipe default `PACKAGECONFIG` leaving `verify-signature` off). To be proven by a bad-image upload in task 10 |
| UpdateService | `HttpPushUri /redfish/v1/UpdateService/update`, `MultipartHttpPushUri …/update-multipart`, ServiceEnabled true | the door a package comes through |
| Dropbear host keys | generated at first boot (files dated at boot), not baked | good |
| Running security-relevant services | avahi-daemon, obmc-ikvm, phosphor-ipmi-host, phosphor-ipmi-net@eth0, Software.Manager/Download, bmcweb, dropbear | – |
