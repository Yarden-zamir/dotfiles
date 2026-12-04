STOW_DIR := $(abspath $(CURDIR)/..)
STOW_TARGET := $(HOME)
STOW_PACKAGE := $(notdir $(CURDIR))

.PHONY: stow-adopt stow-adopt-dry-run sync check

stow-adopt:
	stow --verbose --dir "$(STOW_DIR)" --target "$(STOW_TARGET)" "$(STOW_PACKAGE)" --adopt

stow-adopt-dry-run:
	stow --verbose --simulate --dir "$(STOW_DIR)" --target "$(STOW_TARGET)" "$(STOW_PACKAGE)" --adopt

sync:
	./bin/sync-secrets
	./bin/sync-agents

check: stow-adopt-dry-run
	./tests/agent-config.py
