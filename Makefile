# Sentinel Makefile — targets are added as phases create them.
.PHONY: site help lint test verify metrics-validate cpp-build cpp-test cpp-sanitize console console-build demo-static demo-static-test demo-server-up demo-server-down demo-server-local bench-up-local bench-down-local smoke-local bench-up bench-down smoke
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
	$(MAKE) metrics-validate
metrics-validate: ## real /metrics pages from the exporter and saved ledgers must pass promtool, the OpenMetrics validator and prometheus_client (P09 dev. 14)
	$(MAKE) cpp-build >/dev/null
	@[ -x bench/.cache/openmetricsvalidator ] || bench/build-om-validator.sh
	bench/metrics-pages.sh bench/.cache/metrics-pages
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

demo-static: ## replay-only copy of the console in build/demo-static (static files; see docs/DEMO-TRY-IT.md)
	cd console && { [ -d node_modules ] || npm install --no-audit --no-fund; } && npx tsc --noEmit && VITE_STATIC=1 npx vite build --base ./ --outDir ../build/demo-static --emptyOutDir
	.venv/bin/python -W ignore scripts/build_demo_static.py build/demo-static/data
	cp demo/README.txt build/demo-static/README.txt
	cd build && rm -f sentinel-demo-static.zip && zip -qr sentinel-demo-static.zip demo-static && ls -lh sentinel-demo-static.zip
site: ## the public site folder `site/` (static replay + cloud-bench status), for Vercel. Usage: make site BENCH_URL=https://<name>.<region>.cloudapp.azure.com
	cd console && { [ -d node_modules ] || npm install --no-audit --no-fund; } && npx tsc --noEmit && VITE_STATIC=1 VITE_BENCH_URL=$(BENCH_URL) npx vite build --base ./ --outDir ../site --emptyOutDir
	.venv/bin/python -W ignore scripts/build_demo_static.py site/data
	cp demo/README.txt site/README.txt
	@echo "site/ built; bench address: $(if $(BENCH_URL),$(BENCH_URL),(none: the page will say no cloud bench is connected))"
demo-static-test: demo-static ## Playwright checks of the static build (no server needed besides a local file server)
	cd console && npx playwright test -c playwright.static.config.ts
demo-server-local: ## dry run of the hosted live demo's login on this Mac (localhost only, no cloud)
	scripts/demo-server/local-dry-run.sh
demo-server-up: ## hosted live demo: starts the paid VM. Needs DEMO_CONFIRM=yes; without it only prints (docs/DEMO-LIVE-SERVER.md)
	scripts/demo-server/vm.sh up
demo-server-down: ## hosted live demo: stops the service and DEALLOCATES the VM (billing stops). Needs DEMO_CONFIRM=yes
	scripts/demo-server/vm.sh down
