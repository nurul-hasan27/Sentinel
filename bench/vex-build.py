"""bench/vex-build.py — turn the CVSS>=7 advisory list plus the on-image probe results into OpenVEX statements (P09 B5).
Plain English: for each serious public bug report, say whether our image is hit, and why, using only what the booted image showed.
Method: docs/adr/0051-vex-triage-method.md. Usage: python3 bench/vex-build.py [evidence/P09/vex]"""
import json, sys, pathlib, collections
D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "evidence/P09/vex")
adv = json.loads((D / "advisories-cvss7.json").read_text())
P = "pkg:generic/openbmc-s17@s17"
# what the probes on the booted s17 image showed (probe-links.out, probe-absent.out in this folder)
ABSENT = {"python3": "no python interpreter or library is in the image (/usr/bin/python3* absent; no python name in /usr/lib). The SBOM lists python3 3.14.7 as a build-time package; it is not installed in the image",
          "sqlite3": "neither the sqlite3 shell nor libsqlite3 is in the image, and no program links it",
          "libpcre2": "libpcre2 is not in the image (nothing in /usr/lib) and no program links it",
          "libvncserver": "the advisory is about LibVNCClient; the image has only the server library (libvncserver.so, used by obmc-ikvm), no libvncclient"}
CLI_ONLY = ("CVE-2026-86410", "CVE-2026-92390")      # curl command-line tool: no curl binary in the image
BACKEND = {"CVE-2026-107928": "GnuTLS", "CVE-2026-87866": "wolfSSL", "CVE-2026-87865": "libssh2"}
FIXED_OLD = {"CVE-2019-5436": "fixed in curl 7.65.0; the image has 8.22.0 (scanner range was empty, not a real match)",
             "CVE-2020-1752": "fixed in glibc 2.32; the image has 2.44",
             "CVE-2024-29039": "affects tpm2-tools before 5.7; the image has 5.7 (the scanner's range test was wrong at the boundary)",
             "CVE-2018-16864": "affects systemd up to v240; the image has 261.2", "CVE-2018-16865": "affects systemd up to v240; the image has 261.2"}
st, rows = [], []
def add(a, status, why, just=None, action=None, ev=""):
    s = {"vulnerability": {"name": a["id"]}, "products": [{"@id": P, "subcomponents": [{"@id": f"pkg:generic/{a['build']}@{a['ver']}"}]}], "status": status}
    if status == "not_affected": s["justification"] = just; s["impact_statement"] = why
    elif status == "affected": s["action_statement"] = action
    else: s["status_notes"] = why
    s["status_notes"] = why
    st.append(s); rows.append((a["id"], a["build"], a["score"], status, just or "", why, ev))
for a in adv:
    i, b = a["id"], a["build"]
    if i in FIXED_OLD: add(a, "fixed", FIXED_OLD[i], ev="advisory fix version vs image version")
    elif b == "openssl" and a["note"] == "no-version-ranges": add(a, "fixed", "advisory lists fixes only in OpenSSL 1.0.2 / 1.1.1 / 3.0.x; the image has 4.0.2", ev="advisory text")
    elif b in ABSENT: add(a, "not_affected", ABSENT[b], "component_not_present", ev="probe-absent / probe-links")
    elif b == "libcereal": add(a, "under_investigation", "Cereal is a header-only C++ library, only used when a program is compiled; which of our programs include it and whether they read untrusted input was not checked", ev="")
    elif i in CLI_ONLY: add(a, "not_affected", "the flaw is in the curl command-line tool; the image has libcurl but no curl program", "component_not_present", ev="probe-links: /usr/bin/curl absent")
    elif i in BACKEND and False: pass
    elif i in BACKEND: add(a, "not_affected", f"needs libcurl built with {BACKEND[i]}; the image has no such library and libcurl links libssl", "vulnerable_code_not_present", ev="probe-absent: no gnutls/wolfssl/libssh2 in /usr/lib")
    elif i == "CVE-2022-1292" or i == "CVE-2022-2068": add(a, "fixed", "c_rehash flaw fixed in OpenSSL 3.0.3/3.0.4; also /usr/bin/c_rehash is absent", ev="")
    elif i == "CVE-2026-92709": add(a, "under_investigation", "needs an omfile dynaFile rule; the grep for dynaFile found nothing, but its error output was discarded so it cannot show the config files were read; to be re-checked", ev="probe-absent.out (weak)")
    else:
        use = {"curl": "libcurl is linked by tpm2-tools and systemd-report (the probe list is cut at 40 entries, so this is not a full list)", "expat": "libexpat is linked by avahi-daemon and dbus-broker-launch (full list in probe)",
               "lrzsz": "lrz/lsz are installed and run by hand over the serial console", "busybox": "the applet is in the image", "openssl": "bmcweb, ipmid, pldmd and the Sentinel daemons link libcrypto; QUIC and DTLS are not used by our services (not proven)",
               "glibc": "every program uses it", "zlib": "libz is linked by dropbear, rsyslog, kmod, libcurl and others", "util-linux": "libuuid/libblkid/libmount are linked by systemd and mount tools", "util-linux-libuuid": "see util-linux",
               "systemd": "", "tpm2-tools": ""}.get(b, "")
        add(a, "affected", f"version {a['ver']} is inside the advisory's range ({'; '.join(a['aff'])}). {use}", action="Not fixed in s17. Take the vendor fix when the recipe is next refreshed; reachability from the BMC's network services was not tested." if b != "lrzsz" else "Not fixed in s17. lrzsz is not needed by any Sentinel feature: remove it from the image.", ev="probe-links")
doc = {"@context": "https://openvex.dev/ns/v0.2.0", "@id": "https://sentinel.local/vex/p09-s17", "author": "Sentinel Platform (generated by bench/vex-build.py)", "timestamp": "2026-10-31T00:00:00Z", "version": 1,
       "role": "Statements cover the CVSS>=7 findings of Bootlin sbom-cve-check on the s17 default image SBOM. Triage evidence is the booted image, not a code audit.", "statements": st}
(D / "sentinel-s17.openvex.json").write_text(json.dumps(doc, indent=1))
c = collections.Counter(r[3] for r in rows)
(D / "triage.csv").write_text("id,component,cvss,status,justification,reason,evidence\n" + "\n".join(",".join('"' + str(x).replace('"', "'") + '"' for x in r) for r in rows))
(D / "summary.json").write_text(json.dumps({"advisories_cvss7": len(rows), "by_status": dict(c), "all_findings": 175, "note": "SBOM is from the VM's last build; default-vs-hardened image not confirmed. Image is emulated, not real hardware.",
    "affected": sorted({(r[1]) for r in rows if r[3] == "affected"})}, indent=1))
print(dict(c))
