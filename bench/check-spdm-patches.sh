#!/usr/bin/env bash
# check-spdm-patches.sh — do the carried SPDM patches apply, in the order meta-sentinel uses, for both variants?
# Plain English: a quick test on the Mac, before spending VM time, that the patch pile fits the pinned source.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; SRC="${1:-$ROOT/bench/.cache/spdm-fit}"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
bb="$ROOT/meta-sentinel/recipes-phosphor/spdm/spdm_%.bbappend"
list() { python3 - "$bb" "$1" <<'PY'
import re,sys
t=open(sys.argv[1]).read(); v=sys.argv[2]
def block(name): return re.findall(r'file://(\S+\.patch)', re.search(name+r' = " \\\n(.*?)"\n', t, re.S).group(1))
out=block('SENTINEL_SPDM_BASE')
if v=='fixed': out+=block('SENTINEL_SPDM_FIXES')
if v=='nobindfix': out+=[x for x in block('SENTINEL_SPDM_FIXES') if '0021-' not in x]
out+=re.findall(r'^SRC_URI:append = " (file://[^"]+)"', t, re.M)[-1].replace('file://','').split()
if v in ('fixed','nobindfix'): out+=re.findall(r'file://(\S+\.patch)', re.search(r'SENTINEL_SPDM_TAIL = "(.*?)"\n', t, re.S).group(1))
print('\n'.join(out))
PY
}
for v in fixed nobindfix unfixed; do
  git clone -q --shared "$SRC" "$W/$v"; git -C "$W/$v" checkout -q 25bb961; git -C "$W/$v" config user.email x@x; git -C "$W/$v" config user.name x
  n=0; for p in $(list $v); do git -C "$W/$v" apply --index "$ROOT/patches/spdm/$p" || { echo "FAIL ($v): $p"; exit 1; }; git -C "$W/$v" commit -qm "$p"; n=$((n+1)); done
  echo "$v: $n patches apply in order"
done
