# Sentinel Makefile — targets are added as phases create them.
.PHONY: help lint test verify cpp-build cpp-test cpp-sanitize console console-build bench-up-local bench-down-local smoke-local bench-up bench-down smoke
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
	LIBCPER_CONVERT=$$(ls bench/.cache/libcper-src/build/cper-convert 2>/dev/null) .venv/bin/pytest -q
console-build:
	cd console && npm install --no-audit --no-fund && npm run build
console:
	.venv/bin/sentinel serve
bench-up-local:
	bench/qemu-local.sh up
bench-down-local:
	bench/qemu-local.sh down
smoke-local:
	bench/qemu-local.sh smoke
verify:   ## make verify P=02 : unit tests + tshark cross-check of the captured lane traffic (needs tshark) 
	$(MAKE) test
	.venv/bin/python bench/crosscheck-pcaps.py evidence/P$(P)/final
cpp-sanitize: ## run the C++ decoder tests (incl. 30,000 corrupted inputs) under AddressSanitizer + UBSan
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH meson setup bench/.cache/amd-san daemons/sentinel-cper-amd -Dtests=enabled -Db_sanitize=address,undefined -Db_lundef=false >/dev/null 2>&1 || true
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH ninja -C bench/.cache/amd-san && bench/.cache/amd-san/unit-tests
cpp-build:   ## native build + unit tests of the coordinator/ledger core on this Mac
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH meson setup bench/.cache/coord-build-meson daemons/sentinel-coordinator --reconfigure -Dtests=enabled >/dev/null 2>&1 || PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH meson setup bench/.cache/coord-build-meson daemons/sentinel-coordinator -Dtests=enabled
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH ninja -C bench/.cache/coord-build-meson
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH meson setup bench/.cache/amd-build-meson daemons/sentinel-cper-amd -Dtests=enabled >/dev/null 2>&1 || true
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH ninja -C bench/.cache/amd-build-meson
	mkdir -p bench/.cache/coord-build && cp bench/.cache/coord-build-meson/sentinel-ledger-tool bench/.cache/coord-build/
cpp-test: cpp-build
	bench/.cache/coord-build-meson/unit-tests
