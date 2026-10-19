# Sentinel Makefile — targets are added as phases create them.
.PHONY: help lint test console console-build bench-up bench-down smoke
VM ?= sentinel-vm
help:
	@echo "Targets: lint, bench-up, bench-down, smoke (need the VM running). image: see bench/build-image.sh."
lint:
	@bash -n scripts/*.sh .claude/hooks/*.sh bench/*.sh && echo "shell syntax OK"
bench-up:   ## on the VM: boot the emulated BMC (run `az vm start` first)
	scp -q bench/qemu.sh $(VM):/srv/sentinel/qemu.sh
	ssh $(VM) 'bash /srv/sentinel/qemu.sh up'
bench-down:
	ssh $(VM) 'bash /srv/sentinel/qemu.sh down'
smoke:
	scp -q bench/qemu.sh $(VM):/srv/sentinel/qemu.sh
	ssh $(VM) 'bash /srv/sentinel/qemu.sh smoke'
test:
	.venv/bin/pytest -q
console-build:
	cd console && npm install --no-audit --no-fund && npm run build
console:
	.venv/bin/sentinel serve
