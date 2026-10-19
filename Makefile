# Sentinel Makefile — targets are added as phases create them.
.PHONY: help lint bench-up bench-down smoke
VM ?= sentinel-vm
help:
	@echo "Targets: lint (P00a). image, bench-up, bench-down, smoke arrive in P00b."
lint:
	@bash -n scripts/*.sh .claude/hooks/*.sh && echo "shell syntax OK"
bench-up:   ## on the VM: boot the emulated BMC (run `az vm start` first)
	ssh $(VM) 'bash /srv/sentinel/qemu.sh up'
bench-down:
	ssh $(VM) 'bash /srv/sentinel/qemu.sh down'
smoke:
	ssh $(VM) 'bash /srv/sentinel/qemu.sh smoke'
