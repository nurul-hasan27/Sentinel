#!/usr/bin/env bash
# fetch-bmcweb-src.sh — get the bmcweb source of the exact version in the image and apply our patches, for the route table.
# Plain English: the prober reads the web server's own source to learn who may open which page.
# Usage: bench/fetch-bmcweb-src.sh [sha]   (default: the pin of the P05 image). Output: bench/.cache/p06/bmcweb-src
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; SHA="${1:-bb6b9ebcd3171dc9763b7c9e6fb0da6e2447aa3b}"
D="$ROOT/bench/.cache/p06"; mkdir -p "$D"; cd "$D"
[[ -d bmcweb-src/.git && "$(cat bmcweb-src/.sentinel-sha 2>/dev/null)" == "$SHA" ]] && { echo "already at $SHA"; exit 0; }
curl -sL "https://github.com/openbmc/bmcweb/archive/$SHA.tar.gz" -o bmcweb.tar.gz
rm -rf bmcweb-src; mkdir bmcweb-src; tar xzf bmcweb.tar.gz -C bmcweb-src --strip-components=1; cd bmcweb-src
git init -q .; git add -A >/dev/null 2>&1
for p in "$ROOT"/patches/bmcweb/0*.patch; do git apply "$p"; echo "applied $(basename "$p")"; done
echo "$SHA" > .sentinel-sha
