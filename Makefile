# Sentinel Makefile — targets are added as phases create them.
.PHONY: help lint
help:
	@echo "Targets: lint (P00a). image, bench-up, bench-down, smoke arrive in P00b."
lint:
	@bash -n scripts/*.sh .claude/hooks/*.sh && echo "shell syntax OK"
