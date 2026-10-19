#!/usr/bin/env bash
# setup-host.sh — prepare a fresh Ubuntu 24.04 x86_64 VM to build and boot OpenBMC.
# Plain English: installs the build tools, adds swap so the build can't run out of
# memory, and creates cache folders so later builds are fast. Safe to re-run.
# See docs/phases/P00-bench/PLAN.md (task 6).
set -euo pipefail

SWAP_GB="${SWAP_GB:-8}"
BASE=/srv/sentinel

echo "== packages"
export DEBIAN_FRONTEND=noninteractive
sudo apt-get update -qq
sudo apt-get install -y -qq \
  git gcc g++ make file wget gawk diffstat bzip2 cpio chrpath zstd lz4 liblz4-tool \
  build-essential unzip texinfo xz-utils python3 python3-pip python3-pexpect \
  python3-git python3-jinja2 python3-subunit socat debianutils iputils-ping \
  libacl1 locales tmux jq curl qemu-system-arm

echo "== locale"
sudo locale-gen en_US.UTF-8 >/dev/null
sudo update-locale LANG=en_US.UTF-8

echo "== allow BitBake user namespaces (Ubuntu 24.04 AppArmor restriction)"
echo "kernel.apparmor_restrict_unprivileged_userns = 0" | sudo tee /etc/sysctl.d/60-yocto-userns.conf >/dev/null
sudo sysctl -q --system

echo "== swap (${SWAP_GB} GB)"
if ! swapon --show | grep -q /swapfile; then
  sudo fallocate -l "${SWAP_GB}G" /swapfile
  sudo chmod 600 /swapfile
  sudo mkswap /swapfile >/dev/null
  sudo swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

echo "== cache folders (kept across VM stop/start)"
sudo mkdir -p "$BASE/downloads" "$BASE/sstate-cache" "$BASE/build"
sudo chown -R "$USER":"$USER" "$BASE"

echo "== summary"
nproc; free -g | head -3; df -h "$BASE" | tail -1
qemu-system-arm --version | head -1
qemu-system-arm -M help | grep -i ast2600 || echo "WARNING: ast2600-evb missing from this QEMU"
echo "setup-host done"
