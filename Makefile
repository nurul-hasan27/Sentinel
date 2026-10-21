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
shield: ## CI gate of the auth-boundary prober: the mock BMC with one broken route must FAIL the sweep (see tests), a clean mock must pass
	.venv/bin/pytest -q orchestrator/tests/test_shield_prober.py orchestrator/tests/test_shield_routetable.py
cve-watch: ## daily recall check of the image parts list (state in bench/.cache/p06); prints new advisories
	.venv/bin/sentinel run stories/e19-cve-watch.yaml
fuzz-run: ## P06: fuzz the two firmware-package parsers (make fuzz-run SECS=1800); needs bench/fuzz/build-fuzz.sh first and an otherwise idle Mac
	bench/fuzz/run-fuzz.sh $(or $(SECS),1800)
cpp-sanitize: ## run the C++ tests (incl. 30,000 corrupted decoder inputs) under AddressSanitizer + UBSan
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH meson setup bench/.cache/daemons-san daemons -Dtests=enabled -Db_sanitize=address,undefined -Db_lundef=false >/dev/null 2>&1 || true
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH ninja -C bench/.cache/daemons-san && bench/.cache/daemons-san/sentinel-cper-amd/amd-decode-tests && bench/.cache/daemons-san/sentinel-coordinator/coordinator-tests
cpp-build:   ## native build + unit tests of the C++ daemons' core on this Mac
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH meson setup bench/.cache/daemons-build daemons -Dtests=enabled >/dev/null 2>&1 || true
	PATH=$$PWD/bench/.cache/bvenv/bin:$$PATH ninja -C bench/.cache/daemons-build
	mkdir -p bench/.cache/coord-build && cp bench/.cache/daemons-build/sentinel-coordinator/sentinel-ledger-tool bench/.cache/daemons-build/sentinel-coordinator/sentinel-refvals-tool bench/.cache/coord-build/
cpp-test: cpp-build
	bench/.cache/daemons-build/sentinel-cper-amd/amd-decode-tests
	bench/.cache/daemons-build/sentinel-coordinator/coordinator-tests
