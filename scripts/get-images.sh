#!/usr/bin/env bash
# get-images.sh — download the final p10 BMC images from the GitHub release and check their sha256.
# Plain English: puts the two flash images where the bench scripts look (bench/.cache) so you can boot the emulated BMC anywhere.
# Links: docs/RUN-ANYWHERE.md, https://github.com/nurul-hasan27/Sentinel/releases/tag/phase-10-done
# Usage: scripts/get-images.sh            (needs curl and shasum or sha256sum; no GitHub login needed)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; DIR="$ROOT/bench/.cache"; mkdir -p "$DIR"
URL=https://github.com/nurul-hasan27/Sentinel/releases/download/phase-10-done
for f in evb-ast2600-p10.static.mtd evb-ast2600-p10-hardened.static.mtd SHA256SUMS; do
  [ -f "$DIR/$f" ] && [ "$f" != SHA256SUMS ] && { echo "have $f"; continue; }
  echo "downloading $f"; curl -fL --retry 3 -o "$DIR/$f" "$URL/$f"
done
cd "$DIR"
if command -v sha256sum >/dev/null; then sha256sum -c SHA256SUMS; else shasum -a 256 -c SHA256SUMS; fi
ln -sfn evb-ast2600-p10.static.mtd current.mtd
echo "ok: bench/.cache/current.mtd -> evb-ast2600-p10.static.mtd (use IMG=bench/.cache/evb-ast2600-p10-hardened.static.mtd for the hardened one)"
