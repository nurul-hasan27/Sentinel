#!/usr/bin/env bash
# make-identities.sh — create one folder per test device identity for the SPDM responder (spdm_responder_emu reads its
# certificates and keys from the folder it is started in).
# Plain English: makes the five pretend devices — genuine, stolen certificate, tampered firmware, unknown maker,
# post-quantum. All certificates are TEST certificates from the libspdm sample generator or created here; none is real.
#   genuine      DMTF sample chain (CA -> intermediate -> device), its own key
#   stolen-cert  the genuine device certificate chain, but the device holds a DIFFERENT private key (it was copied, not the key)
#   tampered-fw  genuine certificates; the firmware measurements differ (responder started with SPDM_EMU_MEAS_XOR)
#   unknown      a chain from a different CA that the BMC has never been given
#   pqc          ML-DSA-65 chain (libspdm 4.0 sample), SPDM 1.4
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SK="$ROOT/bench/.cache/spdm/spdm-emu/libspdm/unit_test/sample_key"
OUT="${1:-$ROOT/bench/.cache/spdm/identities}"
[[ -d "$SK/ecp384" ]] || { echo "build the emulator first: bench/build-spdm-emu.sh" >&2; exit 1; }
OSSL="${OPENSSL:-/opt/homebrew/opt/openssl@3/bin/openssl}"
mkdir -p "$OUT"
fresh() { local d="$OUT/$1"; mkdir -p "$d"; find "$d" -mindepth 1 -delete 2>/dev/null || true; echo "$d"; }
copy_sample() { mkdir -p "$1/ecp384" "$1/mldsa65" "$1/rsa3072"; cp "$SK"/ecp384/* "$1/ecp384/"; cp "$SK"/mldsa65/* "$1/mldsa65/"; cp "$SK"/rsa3072/* "$1/rsa3072/"; cp "$SK/openssl.cnf" "$1/"; }

# genuine
d=$(fresh genuine); copy_sample "$d"
# tampered-fw: same files as genuine (the difference is in the measurements, set by the launcher)
d=$(fresh tampered-fw); copy_sample "$d"
# pqc
d=$(fresh pqc); copy_sample "$d"
# stolen-cert: genuine chain, different private key
d=$(fresh stolen-cert); copy_sample "$d"
( cd "$d/ecp384"
  "$OSSL" ecparam -name secp384r1 -genkey -noout -out end_responder.key
  "$OSSL" ec -inform PEM -outform DER -in end_responder.key -out end_responder.key.der 2>/dev/null
  "$OSSL" pkcs8 -in end_responder.key.der -inform DER -topk8 -nocrypt -outform DER > end_responder.key.p8
  "$OSSL" pkey -in end_responder.key -pubout -outform PEM -out end_responder.key.pub
  "$OSSL" pkey -in end_responder.key -pubout -outform DER -out end_responder.key.pub.der )
# unknown maker: a brand-new CA, intermediate and device certificate
d=$(fresh unknown); copy_sample "$d"
( cd "$d/ecp384"
  rm -f ca.* inter.* end_responder.* bundle_responder.* 
  "$OSSL" ecparam -name secp384r1 -genkey -noout -out ca.key
  "$OSSL" req -x509 -days 3650 -key ca.key -out ca.cert -sha384 -subj "/CN=Unknown Maker Test CA (not provisioned)"
  "$OSSL" pkey -in ca.key -outform der -out ca.key.der
  "$OSSL" ecparam -name secp384r1 -genkey -noout -out inter.key
  "$OSSL" req -new -key inter.key -out inter.req -sha384 -batch -subj "/CN=Unknown Maker intermediate"
  "$OSSL" ecparam -name secp384r1 -genkey -noout -out end_responder.key
  "$OSSL" req -new -key end_responder.key -out end_responder.req -sha384 -batch -subj "/CN=Unknown Maker device"
  "$OSSL" x509 -req -in inter.req -out inter.cert -CA ca.cert -CAkey ca.key -sha384 -days 3650 -set_serial 1 -extensions v3_inter -extfile ../openssl.cnf 2>/dev/null
  "$OSSL" x509 -req -in end_responder.req -out end_responder.cert -CA inter.cert -CAkey inter.key -sha384 -days 3650 -set_serial 3 -extensions v3_end -extfile ../openssl.cnf 2>/dev/null
  for c in ca inter end_responder; do "$OSSL" x509 -in $c.cert -outform DER -out $c.cert.der; done
  cat ca.cert.der inter.cert.der end_responder.cert.der > bundle_responder.certchain.der
  for slot in 1 4; do cp bundle_responder.certchain.der bundle_responder.certchain$slot.der; done   # the responder opens every certificate slot
  cp bundle_responder.certchain.der bundle_responder.certchain_alias.der; cp bundle_responder.certchain.der bundle_responder.certchain_alias_cert_partial_set.der
  "$OSSL" ec -inform PEM -outform DER -in end_responder.key -out end_responder.key.der 2>/dev/null
  "$OSSL" pkcs8 -in end_responder.key.der -inform DER -topk8 -nocrypt -outform DER > end_responder.key.p8
  "$OSSL" pkey -in end_responder.key -pubout -outform DER -out end_responder.key.pub.der )
echo "identities in $OUT: $(ls "$OUT" | tr '\n' ' ')"
